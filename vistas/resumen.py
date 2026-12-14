"""Resultados: un tablero horizontal, filtrable por modalidad y por mes, con cifras, comparaciones, proyección, clientes y calendario."""

import streamlit as st
import streamlit.components.v1 as componentes

import calculos as calc
import estilos as ui
import graficos as g
import graficos_vivos as gv
import navegacion as nav
import tablero_pdf

MESES_LARGO = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "setiembre", "octubre", "noviembre", "diciembre"]
TODAS, TODOS = "Todas", "Todos los meses"
COLOR_MEDIO = {"Efectivo": "#7EDC6A", "Yape": "#9B7BFF", "Plin": "#35C3E8"}


# color de acento de cada panel: verde = dinero que entra, azul = lo prestado/planeado, violeta = proyectado, amarillo = atención, rojo = riesgo
TONO_PANEL = {"Cobros por mes": "ok", "Ganancia acumulada": "proy", "Flujo del dinero": "info", "Cobros esperados": "info",
              "Clientes que más": "aviso", "Cumplimiento": "ok", "Rentabilidad": "ok", "Efectivo, Yape": "proy",
              "Ganancia real y": "proy", "Morosidad": "malo", "Calendario": "info"}


def _panel(titulo: str, cuerpo: str, pie: str = "") -> str:
    tono = next((v for k, v in TONO_PANEL.items() if titulo.startswith(k)), "")
    return g.panel(titulo, cuerpo, pie, tono=tono)


def _nombre_mes(anio: int, mes: int) -> str:
    return f"{MESES_LARGO[mes - 1].capitalize()} {anio}"


def _anterior(m: tuple[int, int]) -> tuple[int, int]:
    return (m[0], m[1] - 1) if m[1] > 1 else (m[0] - 1, 12)


def _filtros(db: dict, hoy) -> tuple[str | None, tuple[int, int] | None]:
    """Modalidad y mes elegidos arriba del tablero (None = sin filtrar)."""
    en_uso = {p["modalidad"] for p in db["prestamos"] if not p.get("anulado")}
    # se ofrecen todas las vigentes aunque aún no tengan créditos; las antiguas (ocultas, como «Pago único») solo si hay créditos con ellas
    claves = [k for k, m in calc.MODALIDADES.items() if not m.get("oculta") or k in en_uso]
    etiquetas = {TODAS: f"{TODAS} ({sum(1 for p in db['prestamos'] if not p.get('anulado'))})"}
    for k in claves:
        etiquetas[k] = f"{calc.MODALIDADES[k]['nombre']} ({sum(1 for p in db['prestamos'] if not p.get('anulado') and p['modalidad'] == k)})"
    opciones = [TODAS] + claves
    if st.session_state.get("filtro_resultados") not in opciones:
        st.session_state["filtro_resultados"] = TODAS
    with st.container(key="tab_filtros"):
        c_mod, c_mes = st.columns(2, vertical_alignment="bottom")
    eleccion = c_mod.selectbox("Modalidad", opciones, format_func=lambda k: "Todas las modalidades" if k == TODAS else etiquetas[k],
                               key="filtro_resultados")
    meses = calc.meses_con_movimiento(db, hoy)
    nombres = {m: _nombre_mes(*m) for m in meses}
    mes_sel = c_mes.selectbox("Periodo", [None] + meses, format_func=lambda m: "Todo el tiempo" if m is None else nombres[m],
                              key="mes_resultados")
    return (None if eleccion == TODAS else eleccion), mes_sel


def tablero(db: dict, hoy) -> None:
    """Tablero del negocio (se dibuja dentro de Inicio): filtros, cifras, gráficos, calendario y descarga en PDF."""
    if not (db["prestamos"] or db["movimientos"] or db["config"]["capital_base"]):
        return
    st.subheader("Resultados del negocio", anchor=False)

    modalidad, mes = _filtros(db, hoy)
    evals = calc.evaluar_cartera(db, hoy)
    cap = calc.capital_por_pago(db)
    t = calc.tablero(db, evals, hoy, modalidad=modalidad, mes=mes, capitales=cap)
    t_all = t if mes is None else calc.tablero(db, evals, hoy, modalidad=modalidad, mes=None, capitales=cap)
    cuando = f"en {_nombre_mes(*mes).lower()}" if mes else "desde que empezaste"
    de_que = f"de {calc.MODALIDADES[modalidad]['nombre'].lower()}" if modalidad else "de todas las modalidades"
    periodo_mes = mes or (hoy.year, hoy.month)  # mes que se compara con el anterior

    alertas = calc.alertas(db, evals, hoy)

    prestado = calc.prestado_por_mes(db, modalidad)
    meses_graf = []
    for s_ in t["serie_mensual"]:
        clave = (s_["anio"], s_["mes"])
        if s_["cobrado"] or prestado.get(clave) or clave == periodo_mes:  # solo meses con movimiento: sin huecos vacíos
            meses_graf.append((f"{MESES_LARGO[s_['mes'] - 1][:3]} {str(s_['anio'])[2:]}", prestado.get(clave, 0.0), s_["cobrado"]))

    prev_total = t["ganancia_proyectada"]
    with st.container(key="tablero_kpis"):
        ui.kpis([
            {"etiqueta": "Capital invertido", "valor": ui.soles(t["invertido"]), "tono": "info", "icono": "📤",
             "nota": f"{t['creditos_nuevos']} crédito(s) entregado(s) {cuando}"},
            {"etiqueta": "Capital recuperado", "valor": ui.soles(t["recuperado"]), "tono": "ok", "icono": "🔁",
             "anillo": (t["recuperado_total"] / t["invertido_total"] * 100 if not mes and t["invertido_total"] else None),
             "nota": (f"{t['recuperado_total'] / t['invertido_total'] * 100:.0f} % de lo prestado en total" if not mes and t["invertido_total"]
                      else f"Capital que volvió {cuando}")},
            {"etiqueta": "Cobros", "valor": ui.soles(t["cobrado"]), "tono": "ok", "icono": "📥",
             "nota": f"{t['cobros']} cobro(s) {cuando}"},
            {"etiqueta": "Ganancia real", "valor": ui.soles(t["ganancia_real"]), "heroe": True, "tono": "ok", "icono": "📈",
             "anillo": (t["avance_ganancia"] * 100 if prev_total > 0 else None),
             "nota": (f"de {ui.soles(prev_total)} previstos {cuando}" if prev_total > 0 else f"Intereses y mora cobrados {cuando}")},
            {"etiqueta": "Te deben", "valor": ui.soles(t["por_cobrar"]), "tono": "malo" if t["vencido"] > 0 else "aviso", "icono": "⚠️",
             "delta": ((f"{ui.soles(t['vencido'])} vencidos · {t['morosidad'] * 100:.0f} %", "baja") if t["vencido"] > 0 else ("Nadie atrasado", "sube")),
             "nota": "Estado de hoy"},
        ])

    # ── gráficos interactivos (se mueven, tienen botones y muestran el monto al pasar el mouse) ──
    serie = calc.serie_ganancia(db, evals, hoy, modalidad, periodo_mes, n=8, capitales=cap)
    medios_html = gv.medios(t["medios_cobro"], t["medios_entrega"], COLOR_MEDIO, cuando)

    p_rank = _panel("Clientes que más te deben", g.ranking(calc.ranking_clientes(db, evals, modalidad, 5)),
                     "Verde: al día · Amarillo: 1 cuota vencida · Rojo: 2 o más, o más de 7 días de atraso.")
    p_cal = _panel(f"Calendario de cobros · {_nombre_mes(*periodo_mes)}",
                    g.calendario(periodo_mes[0], periodo_mes[1], calc.calendario_mes(db, evals, hoy, modalidad, *periodo_mes), hoy),
                    "")

    # En celular un selector muestra una sección a la vez; en computadora se ve todo en una sola pantalla (la regla está en estilos.py)
    secciones = {"gan": "Ganancia", "cal": "Calendario", "cli": "Clientes", "med": "Medios"}
    with st.container(key="tab_sec"):
        sec = nav.pestanas(list(secciones), "tab_seccion", etiquetas=secciones, ancho_completo=True)
    with st.container(key=f"tablero_sec_{sec}"):
        with st.container(key="tab_cols"):
            col_cal, col_g1, col_g2 = st.columns([1.4, 1, 1.15], gap="small")
            with col_cal:
                with st.container(key="tab_cal"):
                    st.markdown(p_cal, unsafe_allow_html=True)
            with col_g1:
                with st.container(key="sec_gan"):
                    componentes.html(gv.curva([f"{g.MESES[x['mes'] - 1]} {str(x['anio'])[2:]}" for x in serie], [x["real"] for x in serie],
                                              [x["proyectada"] for x in serie], "Ganado y previsto"), height=gv.ALTO_CURVA)
                    componentes.html(gv.barras([m[0] for m in meses_graf], [m[1] for m in meses_graf], [m[2] for m in meses_graf]), height=gv.ALTO_BARRAS)
            with col_g2:
                with st.container(key="sec_med"):
                    if medios_html:
                        componentes.html(medios_html, height=gv.ALTO_MEDIOS)
                    else:
                        st.markdown(_panel("Efectivo, Yape y Plin", '<div class="m3k-aldia"><span>Sin movimientos en este periodo.</span></div>'), unsafe_allow_html=True)
                with st.container(key="tab_rank"):
                    st.markdown(p_rank, unsafe_allow_html=True)

    # ── PDF del tablero ──
    cifras = [("Capital invertido", ui.soles(t["invertido"]), f"{t['creditos_nuevos']} crédito(s)"), ("Capital recuperado", ui.soles(t["recuperado"]), cuando),
              ("Cobros", ui.soles(t["cobrado"]), f"{t['cobros']} cobro(s)"), ("Ganancia real", ui.soles(t["ganancia_real"]), cuando),
              ("Ganancia proyectada", ui.soles(t["ganancia_proyectada"]), f"cobrado {t['avance_ganancia'] * 100:.0f} %"),
              ("Morosidad", f"{t['morosidad'] * 100:.1f} %", f"{ui.soles(t['vencido'])} vencido")]
    tablas = [
        ("Por modalidad", ["Modalidad", "Invertido (periodo)", "Ganancia real", "Ganancia proyectada", "Ganancia por S/ 100"],
         [[c["nombre"], ui.soles(c["invertido"]), ui.soles(c["ganancia_real"]), ui.soles(c["ganancia_proyectada"]), ui.soles(c["por_cada_100"])] for c in t_all["comparacion"]]),
        ("Cobros esperados", ["Tramo", "Monto"], [[f["etiqueta"], ui.soles(f["monto"])] for f in calc.cobros_esperados(db, evals, hoy, modalidad)["filas"]]),
        ("Clientes que más te deben", ["Cliente", "Debe", "Vencido", "Estado"],
         [[f["cliente"], ui.soles(f["debe"]), ui.soles(f["vencido"]), f["semaforo"].capitalize()] for f in calc.ranking_clientes(db, evals, modalidad, 10)]),
        ("Medios de pago", ["Medio", "Cobros", "Entregas"],
         [[k, ui.soles(t["medios_cobro"].get(k, 0)), ui.soles(t["medios_entrega"].get(k, 0))] for k in sorted(set(t["medios_cobro"]) | set(t["medios_entrega"]))]),
    ]
    pdf = tablero_pdf.generar("Resultados del negocio", f"{de_que.capitalize()} · {cuando} · al {ui.fecha_txt(hoy)}", cifras, tablas, [a["texto"] for a in alertas])
    st.download_button("Descargar tablero (PDF)", pdf, file_name=f"resultados_{hoy.isoformat()}.pdf", mime="application/pdf",
                       icon=":material/picture_as_pdf:", key="descargar_tablero")
