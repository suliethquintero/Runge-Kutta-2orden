from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, validator
import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
)

# ════════════════════════════════════════════════════════════════════════════
#  APP
# ════════════════════════════════════════════════════════════════════════════
app = FastAPI(
    title="API Runge-Kutta 2do Orden",
    description="Resuelve EDOs del tipo y' = f(x,y) con el método de Heun (RK2).",
    version="2.0.0",
)

# ── CORS: permite que el frontend (puerto 8080) llame al backend (8000) ──────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # en producción pon solo el origen del frontend
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)


# ════════════════════════════════════════════════════════════════════════════
#  MODELOS  (entrada / salida)
# ════════════════════════════════════════════════════════════════════════════
class RK2Request(BaseModel):
    ecuacion: str
    x0: float
    y0: float
    h: float
    n: int

    # ── Validaciones ────────────────────────────────────────────────────────
    @validator("ecuacion")
    def ecuacion_no_vacia(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("La ecuación no puede estar vacía.")
        return v.strip()

    @validator("h")
    def paso_positivo(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("El tamaño de paso h debe ser mayor que 0.")
        return v

    @validator("n")
    def iteraciones_positivas(cls, v: int) -> int:
        if v < 1:
            raise ValueError("El número de iteraciones n debe ser al menos 1.")
        if v > 10_000:
            raise ValueError("El número máximo de iteraciones permitido es 10 000.")
        return v


class FilaResultado(BaseModel):
    """
    Estructura de cada fila devuelta al frontend.
    k1 / k2 son Union[float, str] porque la fila 0 (condición inicial)
    no tiene pendientes, así que se devuelve '-' en esos campos.
    """
    iteracion: int
    x: float
    y: float
    k1: object   # float | "-"
    k2: object   # float | "-"


class RK2Response(BaseModel):
    ecuacion: str
    x0: float
    y0: float
    h: float
    n: int
    datos: list[dict]


# ════════════════════════════════════════════════════════════════════════════
#  UTILIDAD: parsear ecuación con sympy
# ════════════════════════════════════════════════════════════════════════════
_TRANSFORMACIONES = standard_transformations + (implicit_multiplication_application,)
_SIMBOLOS = {"x": sp.Symbol("x"), "y": sp.Symbol("y")}


def _parsear_funcion(ecuacion: str) -> sp.Expr:
    """
    Parsea la cadena de texto y devuelve una expresión SymPy.
    Admite:  2xy  ·  x^2+y  ·  sin(x)*y  ·  2*x*y  ·  x**2 - y/3
    """
    limpia = ecuacion.replace("^", "**")
    try:
        expr = parse_expr(
            limpia,
            local_dict=_SIMBOLOS,
            transformations=_TRANSFORMACIONES,
        )
    except Exception:
        raise HTTPException(
            status_code=400,
            detail=(
                "Ecuación no válida. "
                "Verifica que use variables 'x' e 'y', "
                "y operadores matemáticos correctos. "
                "Ejemplos: '2*x*y', 'x**2 + y', 'sin(x) - y/2'."
            ),
        )
    return expr


# ════════════════════════════════════════════════════════════════════════════
#  ENDPOINT PRINCIPAL
# ════════════════════════════════════════════════════════════════════════════
@app.post("/api/rk2", response_model=RK2Response, summary="Ejecutar RK2")
def resolver_rk2(req: RK2Request):
    """
    Aplica el método de Runge-Kutta de 2do orden (Heun) a la EDO:

        y' = f(x, y),   y(x₀) = y₀

    ### Fórmulas
    - k₁ = f(xᵢ, yᵢ)
    - k₂ = f(xᵢ + h, yᵢ + h·k₁)
    - yᵢ₊₁ = yᵢ + (h/2)·(k₁ + k₂)
    - xᵢ₊₁ = xᵢ + h

    ### Respuesta
    Lista de `n+1` filas (incluye la condición inicial i=0).
    La fila i=0 devuelve `k1` y `k2` como `"-"` porque no se calculan pendientes.
    """
    # 1. Parsear ecuación
    f_expr = _parsear_funcion(req.ecuacion)
    x_sym, y_sym = _SIMBOLOS["x"], _SIMBOLOS["y"]

    # 2. Verificar que la expresión sólo use x e y (sin variables desconocidas)
    variables_usadas = f_expr.free_symbols - {x_sym, y_sym}
    if variables_usadas:
        nombres = ", ".join(str(v) for v in variables_usadas)
        raise HTTPException(
            status_code=400,
            detail=f"La ecuación contiene variables no reconocidas: {nombres}. Solo se permiten 'x' e 'y'.",
        )

    # 3. Convertir a función numérica rápida (lambdify)
    try:
        f_num = sp.lambdify((x_sym, y_sym), f_expr, modules="math")
        # Prueba rápida con los valores iniciales
        _prueba = f_num(req.x0, req.y0)
        float(_prueba)   # lanza error si devuelve algo raro
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="La ecuación no pudo evaluarse con los valores iniciales dados. Revisa que sea matemáticamente válida.",
        )

    # 4. Iterar RK2
    resultados: list[dict] = []
    xi, yi = req.x0, req.y0

    for i in range(req.n + 1):
        if i == 0:
            # Condición inicial — no hay pendientes todavía
            resultados.append({
    "iteracion": 0,
    "x": round(xi, 6),
    "y": round(yi, 8),
    "k1": "N/A",
    "k2": "N/A",
})
            continue

        try:
            k1 = float(f_num(xi, yi))
            k2 = float(f_num(xi + req.h, yi + req.h * k1))
        except ZeroDivisionError:
            raise HTTPException(
                status_code=422,
                detail=f"División por cero en la iteración {i} (x={round(xi,6)}, y={round(yi,8)}). Revisa la ecuación o el tamaño de paso.",
            )
        except OverflowError:
            raise HTTPException(
                status_code=422,
                detail=f"Desbordamiento numérico en la iteración {i}: la solución diverge. Reduce h o n.",
            )
        except Exception as exc:
            raise HTTPException(
                status_code=500,
                detail=f"Error matemático en la iteración {i}: {exc}",
            )

        # Aplicar fórmula Heun
        yi_nuevo = yi + (req.h / 2.0) * (k1 + k2)
        xi_nuevo = xi + req.h

        resultados.append({
            "iteracion": i,
            "x":  round(xi_nuevo, 6),
            "y":  round(yi_nuevo, 8),
            "k1": round(k1, 8),
            "k2": round(k2, 8),
        })

        xi, yi = xi_nuevo, yi_nuevo

    # 5. Devolver respuesta completa (eco de parámetros + datos)
    return {
        "ecuacion": req.ecuacion,
        "x0": req.x0,
        "y0": req.y0,
        "h":  req.h,
        "n":  req.n,
        "datos": resultados,
    }


# ════════════════════════════════════════════════════════════════════════════
#  HEALTH CHECK
# ════════════════════════════════════════════════════════════════════════════
@app.get("/", summary="Estado del servidor")
def raiz():
    return {"estado": "activo", "api": "Runge-Kutta 2do Orden", "version": "2.0.0"}


@app.get("/health", summary="Health check")
def health():
    return {"ok": True}
