"""Resultados: un tablero horizontal, filtrable por modalidad y por mes, con cifras, comparaciones, proyección, clientes y calendario."""

import streamlit as st

import calculos as calc
import estilos as ui
import graficos as g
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


def _delta(actual: float, previo: float, previo_txt: str, prefijo: str = "") -> tuple[str, str] | None:
    """Flecha de comparación con el mes anterior: ('▲ 12 % vs noviembre', 'sube'); None si ambos son cero."""
    if not previo and not actual:
        return None
    if not previo:
        return (f"{prefijo}▲ nuevo vs {previo_txt}", "sube")
    pct = (actual - previo) / previo * 100
    if abs(pct) < 0.5:
        return (f"{prefijo}= igual que {previo_txt}", "igual")
    return (f"{prefijo}{'▲' if pct > 0 else '▼'} {abs(pct):.0f} % vs {previo_txt}", "sube" if pct > 0 else "baja")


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
    c_mod, c_mes = st.columns([3, 1.6], vertical_alignment="bottom")
    with c_mod:
        st.caption("Filtrar por modalidad")
        eleccion = nav.pestanas(opciones, "filtro_resultados", etiquetas=etiquetas)
    meses = calc.meses_con_movimiento(db, hoy)
    nombres = {m: _nombre_mes(*m) for m in meses}
    mes_sel = c_mes.selectbox("Filtrar por mes", [None] + meses, format_func=lambda m: TODOS if m is None else nombres[m],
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

    # comparación con el mes anterior (solo flujo: lo que pasa en un mes)
    actual = t if mes else calc.tablero(db, evals, hoy, modalidad=modalidad, mes=periodo_mes, capitales=cap)
    previo_m = _anterior(periodo_mes)
    previo = calc.tablero(db, evals, hoy, modalidad=modalidad, mes=previo_m, capitales=cap)
    prev_txt = MESES_LARGO[previo_m[1] - 1]
    pref = "" if mes else "Este mes "

    def delta(clave: str):
        return _delta(actual[clave], previo[clave], prev_txt, pref)

    alertas = calc.alertas(db, evals, hoy)
    st.markdown(g.alertas(alertas), unsafe_allow_html=True)

    with st.container(key="tablero_kpis"):
        ui.kpis([
            {"etiqueta": "Capital invertido", "valor": ui.soles(t["invertido"]), "tono": "info", "icono": "📤", "delta": delta("invertido"),
             "nota": f"{t['creditos_nuevos']} crédito(s) entregado(s) {cuando}"},
            {"etiqueta": "Capital recuperado", "valor": ui.soles(t["recuperado"]), "tono": "ok", "icono": "🔁", "delta": delta("recuperado"),
             "nota": (f"{t['recuperado_total'] / t['invertido_total'] * 100:.0f} % de lo prestado en total" if not mes and t["invertido_total"]
                      else f"Capital que volvió {cuando}")},
            {"etiqueta": "Cobros", "valor": ui.soles(t["cobrado"]), "tono": "ok", "icono": "📥", "delta": delta("cobrado"),
             "nota": f"{t['cobros']} cobro(s) {cuando}"},
            {"etiqueta": "Ganancia real", "valor": ui.soles(t["ganancia_real"]), "heroe": True, "tono": "ok", "icono": "📈", "delta": delta("ganancia_real"),
             "nota": f"Intereses y mora cobrados {cuando}, sin descontar gastos"},
            {"etiqueta": "Ganancia proyectada", "valor": ui.soles(t["ganancia_proyectada"]), "tono": "info", "icono": "🎯", "delta": delta("ganancia_proyectada"),
             "nota": (f"Interés de las cuotas que vencen {cuando} · cobrado {t['avance_ganancia'] * 100:.0f} %" if t["ganancia_proyectada"] > 0
                      else f"Sin cuotas que venzan {cuando}")},
            {"etiqueta": "Morosidad", "valor": f"{t['morosidad'] * 100:.1f} %", "tono": "malo" if t["vencido"] > 0 else "ok", "icono": "⚠️",
             "nota": (f"{ui.soles(t['vencido'])} vencido · {t['cuotas_vencidas']} cuota(s), hoy" if t["vencido"] > 0 else "Nadie atrasado hoy")},
        ])
    st.caption(f"Cifras {de_que}. Capital invertido, cobros y ganancias son de {cuando}; la morosidad, lo que te deben y los clientes son del estado de hoy. "
               + ("Las flechas comparan este mes con el anterior." if not mes else "Las flechas comparan el mes elegido con el anterior."))

    # ── fila 1: cobros por mes · curva de ganancia · flujo del dinero · cobros esperados ──
    meses_graf = [(f"{g.MESES[s['mes'] - 1]} {str(s['anio'])[2:]}", s["cobrado"], (s["anio"], s["mes"]) == periodo_mes) for s in t["serie_mensual"]]
    p_cobros = _panel("Cobros por mes", g.columnas(meses_graf),
                       "Lo cobrado cada mes (capital más ganancia)" + (f", {de_que}." if modalidad else "."))

    serie = calc.serie_ganancia(db, evals, hoy, modalidad, periodo_mes, n=8, capitales=cap)
    p_curva = _panel("Ganancia acumulada: real y proyectada",
                      g.lineas([f"{g.MESES[x['mes'] - 1]} {str(x['anio'])[2:]}" for x in serie], [x["real"] for x in serie], [x["proyectada"] for x in serie]),
                      "Suma mes a mes. Si la línea llena va pegada a la punteada, cobras al ritmo previsto.")

    en_calle = min(t_all["capital_en_calle"], t_all["invertido_total"])
    flujo = [("Prestaste en total", t_all["invertido_total"], "total"), ("Capital que ya volvió", t_all["recuperado_total"], "mas"),
             ("Ganancia ya cobrada", t_all["ganancia_total"], "mas"), ("Capital aún en la calle", en_calle, "menos"),
             ("Interés por cobrar", max(0.0, round(t_all["por_cobrar"] - t_all["capital_en_calle"], 2)), "menos")]
    p_flujo = _panel("Flujo del dinero", g.cascada(flujo) if t_all["invertido_total"] else '<div class="m3k-aldia"><span>Aún no hay créditos.</span></div>',
                      "Prestado = capital que volvió + capital en la calle. Cobrado = capital + ganancia. Total desde que empezaste, a la fecha.")

    esp = calc.cobros_esperados(db, evals, hoy, modalidad)
    p_esp = _panel("Cobros esperados",
                    g.columnas([(f["etiqueta"].replace(" días", " d"), f["monto"], f["etiqueta"] in ("Atrasado", "Hoy")) for f in esp["filas"]]),
                    f"Entrarían {ui.soles(esp['entra_28'])} en 28 días: tu caja pasaría de {ui.soles(esp['caja_hoy'])} a {ui.soles(esp['caja_28'])} "
                    f"(sin nuevos préstamos). Lo atrasado ({ui.soles(esp['atrasado'])}) no se cuenta.")

    # ── fila 2: ranking de clientes · cumplimiento · rentabilidad · medios de pago ──
    p_rank = _panel("Clientes que más te deben", g.ranking(calc.ranking_clientes(db, evals, modalidad)),
                     "Verde: al día · Amarillo: una cuota vencida · Rojo: 2 o más cuotas vencidas o más de 7 días de atraso.")

    cum = calc.cumplimiento(db, evals, hoy, modalidad, mes)
    pct_cum = (cum["cobrado"] / cum["esperado"] * 100) if cum["esperado"] else 100.0
    cuerpo_cum = g.anillo(pct_cum, ui.TONOS["ok"], f"{pct_cum:.0f} %", "cobrado", 150)
    cuerpo_cum += (f'<div class="m3k-centro"><b class="num">{ui.soles(cum["cobrado"])}</b> de <span class="num">{ui.soles(cum["esperado"])}</span> '
                   + ("que vencen " + cuando if mes else "que ya venció hasta hoy") + '</div>')
    cuerpo_cum += (f'<div class="m3k-centro"><b class="num">{cum["cuotas_pagadas"]}</b> de <b class="num">{cum["cuotas"]}</b> cuotas pagadas completas · '
                   f'falta cobrar <b class="num">{ui.soles(cum["falta"])}</b></div>') if cum["cuotas"] else ""
    p_cum = _panel("Cumplimiento de cobranza", cuerpo_cum, "Qué parte de lo que debía entrar ya entró.")

    p_rent = _panel("Rentabilidad por modalidad",
                     g.rentabilidad([c for c in t_all["comparacion"] if not modalidad or c["modalidad"] == modalidad]),
                     "Intereses y mora ya cobrados, comparados con lo prestado en esa modalidad, desde que empezaste. El anillo es la parte del capital que ya volvió. Mientras los créditos siguen en curso, el % sube.")

    medios = ""
    for titulo_m, datos_m in (("Cobros", t["medios_cobro"]), ("Entregas de préstamos", t["medios_entrega"])):
        if datos_m:
            tot_m = sum(datos_m.values())
            medios += f'<div class="sub">{titulo_m} {cuando}</div>' + g.pastel(
                [(k, v, COLOR_MEDIO.get(k, ui.TONOS["neutro"])) for k, v in sorted(datos_m.items(), key=lambda kv: -kv[1])], ui.soles(tot_m).replace("S/ ", "S/"), "total")
    p_medios = _panel("Efectivo, Yape y Plin", medios or '<div class="m3k-aldia"><span>Sin movimientos en este periodo.</span></div>',
                       "Por qué medio entra y sale tu dinero.")

    # ── fila 3: ganancia real y proyectada · morosidad · calendario ──
    filas = [(c["nombre"], c["ganancia_real"], c["ganancia_proyectada"]) for c in t["comparacion"] if not modalidad or c["modalidad"] == modalidad]
    pct_g = (t["ganancia_real"] / t["ganancia_proyectada"] * 100) if t["ganancia_proyectada"] else 0.0
    cuerpo_g = g.anillo(pct_g, ui.TONOS["info"], f"{pct_g:.0f} %", "de lo proyectado", 150)
    cuerpo_g += (f'<div class="m3k-centro"><b class="num">{ui.soles(t["ganancia_real"])}</b> cobrados de <span class="num">{ui.soles(t["ganancia_proyectada"])}</span> '
                 f'de ganancia proyectada (cuotas que vencen {cuando})</div>')
    if len(filas) > 1 or (filas and not modalidad):
        cuerpo_g += g.comparar(filas)
    p_ganancia = _panel("Ganancia real y proyectada", cuerpo_g,
                         "Proyectada = interés de las cuotas que vencen en el periodo. Cada barra: lo ya ganado de ese interés.")

    seg = calc.composicion_cartera({"prestamos": t["prestamos_filtrados"]}, evals)
    if t["vencido"] > 0 and seg:
        cuerpo_m = g.dona(seg, f"{t['morosidad'] * 100:.0f} %", "atrasado")
    elif t["por_cobrar"] > 0:
        cuerpo_m = g.todo_al_dia(t["por_cobrar"])
    else:
        cuerpo_m = '<div class="m3k-aldia"><span>No hay dinero por cobrar en este momento.</span></div>'
    p_mora = _panel("Morosidad: lo que te deben, por antigüedad", cuerpo_m,
                     f"Estado de hoy {de_que}. Morosidad = lo vencido ÷ lo que te deben.")

    p_cal = _panel(f"Calendario de cobros · {_nombre_mes(*periodo_mes)}",
                    g.calendario(periodo_mes[0], periodo_mes[1], calc.calendario_mes(db, evals, hoy, modalidad, *periodo_mes), hoy),
                    "Cada cuota aparece en su día de vencimiento. Pasa el mouse por un día para ver el detalle.")

    st.markdown(f'<div class="m3k-panelera">{p_cobros}{p_curva}{p_flujo}{p_esp}</div>'
                f'<div class="m3k-panelera">{p_rank}{p_cum}{p_rent}{p_medios}</div>'
                f'<div class="m3k-panelera">{p_ganancia}{p_mora}<div class="ancho2">{p_cal}</div></div>', unsafe_allow_html=True)

    # ── PDF del tablero ──
    cifras = [("Capital invertido", ui.soles(t["invertido"]), f"{t['creditos_nuevos']} crédito(s)"), ("Capital recuperado", ui.soles(t["recuperado"]), cuando),
              ("Cobros", ui.soles(t["cobrado"]), f"{t['cobros']} cobro(s)"), ("Ganancia real", ui.soles(t["ganancia_real"]), cuando),
              ("Ganancia proyectada", ui.soles(t["ganancia_proyectada"]), f"cobrado {t['avance_ganancia'] * 100:.0f} %"),
              ("Morosidad", f"{t['morosidad'] * 100:.1f} %", f"{ui.soles(t['vencido'])} vencido")]
    tablas = [
        ("Por modalidad", ["Modalidad", "Invertido (periodo)", "Ganancia real", "Ganancia proyectada", "Ganancia por S/ 100"],
         [[c["nombre"], ui.soles(c["invertido"]), ui.soles(c["ganancia_real"]), ui.soles(c["ganancia_proyectada"]), ui.soles(c["por_cada_100"])] for c in t_all["comparacion"]]),
        ("Cobros esperados", ["Tramo", "Monto"], [[f["etiqueta"], ui.soles(f["monto"])] for f in esp["filas"]]),
        ("Clientes que más te deben", ["Cliente", "Debe", "Vencido", "Estado"],
         [[f["cliente"], ui.soles(f["debe"]), ui.soles(f["vencido"]), f["semaforo"].capitalize()] for f in calc.ranking_clientes(db, evals, modalidad, 10)]),
        ("Medios de pago", ["Medio", "Cobros", "Entregas"],
         [[k, ui.soles(t["medios_cobro"].get(k, 0)), ui.soles(t["medios_entrega"].get(k, 0))] for k in sorted(set(t["medios_cobro"]) | set(t["medios_entrega"]))]),
    ]
    pdf = tablero_pdf.generar("Resultados del negocio", f"{de_que.capitalize()} · {cuando} · al {ui.fecha_txt(hoy)}", cifras, tablas, [a["texto"] for a in alertas])
    st.download_button("Descargar tablero (PDF)", pdf, file_name=f"resultados_{hoy.isoformat()}.pdf", mime="application/pdf",
                       icon=":material/picture_as_pdf:", key="descargar_tablero")
