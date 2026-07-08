from nicegui import ui
import httpx
import json
import plotly.graph_objects as go

# Configuración de URL del backend
BACKEND_URL = "http://backend:8000/api/rk2"

# Datos globales para el gráfico
datos_grafico = []

async def calcular_rk2():
    global datos_grafico
    payload = {
        "ecuacion": ecuacion_input.value,
        "x0": x0_input.value,
        "y0": y0_input.value,
        "h": h_input.value,
        "n": int(n_input.value)
    }

    try:
        async with httpx.AsyncClient() as client:
            respuesta = await client.post(BACKEND_URL, json=payload)

        if respuesta.status_code == 200:
            datos = respuesta.json()["datos"]
            tabla.rows = datos
            tabla.update()
            datos_grafico = datos
            actualizar_grafico(datos)
            ui.notify('✅ Cálculo realizado con éxito', type='positive')
        else:
            error_msg = respuesta.json().get("detail", "Error desconocido")
            ui.notify(f'❌ Error del servidor: {error_msg}', type='negative')

    except httpx.RequestError:
        ui.notify('⚠️ No se pudo conectar con el backend.', type='negative')


def actualizar_grafico(datos):

    if not datos:
        return

    xs = [fila["x"] for fila in datos]
    ys = [fila["y"] for fila in datos]

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=xs,
            y=ys,
            mode="lines+markers",
            name="RK2",
            line=dict(width=3),
            marker=dict(size=8),
        )
    )

    fig.update_layout(
        title="Solución Numérica mediante Runge-Kutta de Segundo Orden",
        template="plotly_dark",
        xaxis_title="x",
        yaxis_title="y(x)",
        height=380,
        margin=dict(
            l=40,
            r=40,
            t=50,
            b=40,
        ),
    )

    chart.figure = fig
    chart.update()


# ──────────────────────────────────────────────
#  ESTILOS GLOBALES
# ──────────────────────────────────────────────
ui.add_head_html("""
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
<style>
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

  body {
    font-family: 'Inter', sans-serif;
    background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    min-height: 100vh;
  }

  /* ── HERO HEADER ── */
  .hero-header {
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    border-bottom: 2px solid rgba(99,102,241,0.4);
    padding: 32px 24px 28px;
    text-align: center;
    position: relative;
    overflow: hidden;
  }
  .hero-header::before {
    content: '';
    position: absolute;
    top: -60px; left: -60px;
    width: 200px; height: 200px;
    background: radial-gradient(circle, rgba(99,102,241,0.25) 0%, transparent 70%);
    border-radius: 50%;
  }
  .hero-header::after {
    content: '';
    position: absolute;
    bottom: -40px; right: -40px;
    width: 160px; height: 160px;
    background: radial-gradient(circle, rgba(245,158,11,0.2) 0%, transparent 70%);
    border-radius: 50%;
  }
  .hero-badge {
    display: inline-block;
    background: rgba(99,102,241,0.2);
    border: 1px solid rgba(99,102,241,0.5);
    color: #a5b4fc;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 2px;
    text-transform: uppercase;
    padding: 4px 14px;
    border-radius: 20px;
    margin-bottom: 14px;
  }
  .hero-title {
    font-size: clamp(26px, 5vw, 42px);
    font-weight: 800;
    background: linear-gradient(90deg, #818cf8 0%, #c084fc 50%, #f472b6 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1.15;
    margin-bottom: 10px;
  }
  .hero-subtitle {
    color: #94a3b8;
    font-size: 15px;
    font-weight: 400;
    max-width: 540px;
    margin: 0 auto;
  }

  /* ── LAYOUT ── */
  .app-body {
    max-width: 1100px;
    margin: 0 auto;
    padding: 32px 20px 60px;
    display: flex;
    flex-direction: column;
    gap: 28px;
  }

  /* ── CARDS ── */
  .card {
    background: rgba(255,255,255,0.04);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 20px;
    padding: 28px 32px;
    box-shadow: 0 8px 40px rgba(0,0,0,0.3);
  }
  .card-title {
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: #818cf8;
    margin-bottom: 22px;
    display: flex;
    align-items: center;
    gap: 8px;
  }
  .card-title::after {
    content: '';
    flex: 1;
    height: 1px;
    background: linear-gradient(90deg, rgba(129,140,248,0.4) 0%, transparent 100%);
  }

  /* ── INPUTS ── */
  .q-field--outlined .q-field__control {
    background: rgba(255,255,255,0.05) !important;
    border-radius: 12px !important;
    color: #e2e8f0 !important;
  }
  .q-field--outlined .q-field__control:hover:before {
    border-color: #6366f1 !important;
  }
  .q-field--outlined.q-field--focused .q-field__control:before {
    border-color: #818cf8 !important;
    border-width: 2px !important;
  }
  .q-field__label { color: #94a3b8 !important; font-size: 13px !important; }
  .q-field__native { color: #f1f5f9 !important; font-family: 'JetBrains Mono', monospace !important; }

  /* ── BUTTON ── */
  .calc-btn {
    width: 100%;
    margin-top: 24px;
    padding: 0 !important;
  }
  .calc-btn .q-btn__content {
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #a855f7 100%) !important;
    border-radius: 14px !important;
    padding: 16px 32px !important;
    font-size: 15px !important;
    font-weight: 700 !important;
    letter-spacing: 1.5px !important;
    text-transform: uppercase !important;
    box-shadow: 0 4px 20px rgba(99,102,241,0.5) !important;
    transition: all 0.25s ease !important;
  }
  .calc-btn:hover .q-btn__content {
    box-shadow: 0 6px 28px rgba(99,102,241,0.7) !important;
    transform: translateY(-1px) !important;
  }

  /* ── HINT ── */
  .input-hint {
    font-size: 12px;
    color: #64748b;
    margin-top: 6px;
    font-family: 'JetBrains Mono', monospace;
  }
  .input-hint span {
    background: rgba(99,102,241,0.15);
    border: 1px solid rgba(99,102,241,0.25);
    padding: 1px 6px;
    border-radius: 4px;
    color: #a5b4fc;
    margin-right: 4px;
  }

  /* ── TABLE ── */
  .q-table { background: transparent !important; color: #e2e8f0 !important; }
  .q-table thead tr th {
    background: rgba(99,102,241,0.15) !important;
    color: #818cf8 !important;
    font-size: 12px !important;
    font-weight: 700 !important;
    letter-spacing: 1px !important;
    text-transform: uppercase !important;
    border-bottom: 1px solid rgba(99,102,241,0.3) !important;
    padding: 14px 16px !important;
  }
  .q-table tbody tr td {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 13px !important;
    color: #cbd5e1 !important;
    border-bottom: 1px solid rgba(255,255,255,0.05) !important;
    padding: 12px 16px !important;
  }
  .q-table tbody tr:nth-child(odd) td { background: rgba(255,255,255,0.02) !important; }
  .q-table tbody tr:hover td { background: rgba(99,102,241,0.08) !important; }

  /* ── CHART container ── */
  .chart-wrap { border-radius: 16px; overflow: hidden; }

  /* ── TEAM SECTION ── */
  .team-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 16px;
    margin-top: 4px;
  }
  .team-card {
    background: rgba(99,102,241,0.08);
    border: 1px solid rgba(99,102,241,0.2);
    border-radius: 14px;
    padding: 18px 16px;
    text-align: center;
    transition: all 0.25s ease;
  }
  .team-card:hover {
    background: rgba(99,102,241,0.15);
    border-color: rgba(99,102,241,0.5);
    transform: translateY(-3px);
    box-shadow: 0 8px 24px rgba(99,102,241,0.2);
  }
  .team-avatar {
    width: 48px; height: 48px;
    background: linear-gradient(135deg, #6366f1, #a855f7);
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    margin: 0 auto 12px;
    font-size: 18px;
    font-weight: 800;
    color: white;
  }
  .team-name {
    font-size: 14px;
    font-weight: 600;
    color: #e2e8f0;
    line-height: 1.3;
  }
  .team-role {
    font-size: 11px;
    color: #818cf8;
    margin-top: 4px;
    font-weight: 500;
    letter-spacing: 0.5px;
  }

  /* ── FOOTER ── */
  .footer {
    text-align: center;
    padding: 20px;
    color: #475569;
    font-size: 12px;
  }

  /* ── EMPTY STATE ── */
  .empty-state {
    text-align: center;
    padding: 48px 24px;
    color: #475569;
  }
  .empty-state .icon { font-size: 40px; margin-bottom: 12px; }
  .empty-state p { font-size: 14px; }
</style>
""")

ui.colors(primary='#6366f1', secondary='#8b5cf6', accent='#f59e0b')

# ──────────────────────────────────────────────
#  HERO HEADER
# ──────────────────────────────────────────────
ui.html("""
<div class="hero-header">
  <div class="hero-badge">Métodos Numéricos</div>
  <div class="hero-title">Método de Runge-Kutta<br>de 2do Orden</div>
  <div class="hero-subtitle">Resolución numérica de ecuaciones diferenciales ordinarias mediante el método RK2 (Heun / Punto Medio)</div>
</div>
""")

with ui.element('div').classes('app-body'):

    # ── PARÁMETROS ──────────────────────────────
    with ui.element('div').classes('card'):
        ui.html('<div class="card-title">⚙️ Parámetros de entrada</div>')

        ecuacion_input = ui.input(
            label='Ecuación  f(x, y)',
            value='2*x*y'
        ).classes('w-full').props('outlined')

        ui.html("""
          <div class="input-hint">
            Ejemplos válidos:&nbsp;
            <span>2*x*y</span>
            <span>x**2 + y</span>
            <span>3*x - y/2</span>
            <span>sin(x) + y</span>
          </div>
        """)

        with ui.grid(columns=4).classes('w-full gap-4 mt-6'):
            x0_input = ui.number('x₀  (valor inicial x)', value=0, format='%.4f').props('outlined')
            y0_input = ui.number('y₀  (valor inicial y)', value=2, format='%.4f').props('outlined')
            h_input  = ui.number('h  (tamaño de paso)',   value=0.1, format='%.4f').props('outlined')
            n_input  = ui.number('n  (iteraciones)',       value=5,   format='%.0f').props('outlined')

        ui.button(
            '🚀  CALCULAR',
            on_click=calcular_rk2
        ).classes('calc-btn').props('flat no-caps')

    # ── RESULTADOS ──────────────────────────────
    with ui.element('div').classes('card'):
        ui.html('<div class="card-title">📋 Tabla de resultados</div>')

        columnas = [
            {'name': 'iteracion', 'label': 'Iteración (i)', 'field': 'iteracion', 'align': 'center'},
            {'name': 'x',  'label': 'xᵢ',  'field': 'x',  'align': 'right'},
            {'name': 'y',  'label': 'yᵢ',  'field': 'y',  'align': 'right'},
            {'name': 'k1', 'label': 'k₁',  'field': 'k1', 'align': 'right'},
            {'name': 'k2', 'label': 'k₂',  'field': 'k2', 'align': 'right'},
        ]
        tabla = ui.table(
    columns=columnas,
    rows=[],
    row_key='iteracion'
).classes('w-full')

tabla.props('dark bordered flat')

    # ── GRÁFICA ──────────────────────────────────
with ui.element('div').classes('card w-full'):
    ui.html('<div class="card-title">📈 Gráfica de la solución y(x)</div>')

    fig = go.Figure()

    fig.update_layout(
        title='Solución numérica - Runge-Kutta de 2do Orden',
        template='plotly_dark',
        xaxis_title='x',
        yaxis_title='y(x)',
        autosize=True,
        height=450,
        margin=dict(
            l=40,
            r=40,
            t=50,
            b=40,
        ),
    )

    chart = ui.plotly(fig).classes('w-full')
    # ── INTEGRANTES ──────────────────────────────
    integrantes = [
        ('Jeremy Gonzalez',    'JG', 'Desarrollador'),
        ('Anayansi Quiroz',    'AQ', 'Desarrolladora'),
        ('Sulieth Quinteroz',  'SQ', 'Desarrolladora'),
        ('Jose Urrunaga',      'JU', 'Desarrollador'),
        ('Jonathan Nuñez',     'JN', 'Desarrollador'),
        ('Giovanni Coronado',   'GC', 'Desarrollador'),
    ]

    with ui.element('div').classes('card'):
        ui.html('<div class="card-title">👥 Integrantes del grupo</div>')
        ui.html(
            '<div class="team-grid">' +
            ''.join(
                f'''<div class="team-card">
                      <div class="team-avatar">{ini}</div>
                      <div class="team-name">{nombre}</div>
                      <div class="team-role">{rol}</div>
                    </div>'''
                for nombre, ini, rol in integrantes
            ) +
            '</div>'
        )

ui.html('<div class="footer">Proyecto Académico · Métodos Numéricos · 2025</div>')

ui.run(host='0.0.0.0', port=8080)
