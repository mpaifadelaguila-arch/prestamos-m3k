"""Resultados: un tablero en una sola pantalla, filtrable por modalidad y por mes, con el detalle contable y el cierre del mes debajo."""

import streamlit as st

import calculos as calc
import datos
import estilos as ui
import graficos as g
import navegacion as nav
from vistas import cierre, reportes

MESES_LARGO = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "setiembre", "octubre", "noviembre", "diciembre"]
TODAS, TODOS = "Todas", "Todos los meses"


def _nombre_mes(anio: int, mes: int) -> str:
    return f"{MESES_LARGO[mes - 1].capitalize()} {anio}"


def _filtros(db: dict, hoy) -> tuple[str | None, tuple[int, int] | None]:
    """Modalidad y mes elegidos arriba del tablero (None = sin filtrar)."""
    en_uso = {p["modalidad"] for p in db["prestamos"] if not p.get("anulado")}
    claves = [k for k in calc.MODALIDADES if k in en_uso]
    etiquetas = {TODAS: f"{TODAS} ({sum(1 for p in db['prestamos'] if not p.get('anulado'))})"}
    for k in claves:
        etiquetas[k] = f"{calc.MODALIDADES[k]['nombre']} ({sum(1 for p in db['prestamos'] if not p.get('anulado') and p['modalidad'] == k)})"
    opciones = [TODAS] + claves
    if st.session_state.get("filtro_resultados") not in opciones:
        st.session_state["filtro_resultados"] = TODAS
    c_mod, c_mes = st.columns([3, 1.6], vertical_alignment="center")
    with c_mod:
        eleccion = nav.pestanas(opciones, "filtro_resultados", etiquetas=etiquetas)
    meses = calc.meses_con_movimiento(db, hoy)
    nombres = {m: _nombre_mes(*m) for m in meses}
    mes_sel = c_mes.selectbox("Mes", [None] + meses, format_func=lambda m: TODOS if m is None else nombres[m],
                              key="mes_resultados", label_visibility="collapsed")
    return (None if eleccion == TODAS else eleccion), mes_sel


def mostrar() -> None:
    db = datos.cargar()
    hoy = calc.hoy()
    ui.encabezado("Resultados", "El estado de tu negocio de un vistazo: filtra por modalidad y por mes")
    if not (db["prestamos"] or db["movimientos"] or db["config"]["capital_base"]):
        ui.vacio("Aún no hay información", "Registra un crédito, un cobro o un aporte de capital.", "📊")
        return

    modalidad, mes = _filtros(db, hoy)
    evals = calc.evaluar_cartera(db, hoy)
    t = calc.tablero(db, evals, hoy, modalidad=modalidad, mes=mes)
    cuando = f"en {_nombre_mes(*mes).lower()}" if mes else "desde que empezaste"
    de_que = f"de {calc.MODALIDADES[modalidad]['nombre'].lower()}" if modalidad else "de todas las modalidades"

    with st.container(key="tablero_kpis"):
        ui.kpis([
            {"etiqueta": "Capital invertido", "valor": ui.soles(t["invertido"]), "tono": "info", "icono": "📤",
             "nota": f"{t['creditos_nuevos']} crédito(s) entregado(s) {cuando}"},
            {"etiqueta": "Capital recuperado", "valor": ui.soles(t["recuperado"]), "tono": "ok", "icono": "🔁",
             "nota": (f"{t['recuperado_total'] / t['invertido_total'] * 100:.0f} % de lo prestado en total" if not mes and t["invertido_total"]
                      else f"Capital que volvió {cuando}")},
            {"etiqueta": "Cobros", "valor": ui.soles(t["cobrado"]), "tono": "ok", "icono": "📥",
             "nota": f"{t['cobros']} cobro(s) {cuando}"},
            {"etiqueta": "Ganancia real", "valor": ui.soles(t["ganancia_real"]), "heroe": True, "tono": "ok", "icono": "📈",
             "nota": f"Intereses y mora cobrados {cuando}, sin descontar gastos"},
            {"etiqueta": "Ganancia proyectada", "valor": ui.soles(t["ganancia_proyectada"]), "tono": "info", "icono": "🎯",
             "nota": (f"Interés de las cuotas que vencen {cuando} · cobrado {t['avance_ganancia'] * 100:.0f} %" if t["ganancia_proyectada"] > 0
                      else f"Sin cuotas que venzan {cuando}")},
            {"etiqueta": "Morosidad", "valor": f"{t['morosidad'] * 100:.1f} %", "tono": "malo" if t["vencido"] > 0 else "ok", "icono": "⚠️",
             "nota": (f"{ui.soles(t['vencido'])} vencido · {t['cuotas_vencidas']} cuota(s), hoy" if t["vencido"] > 0 else "Nadie atrasado hoy")},
        ])
    st.caption(f"Cifras {de_que}. Capital invertido, cobros y ganancias son de {cuando}; la morosidad y lo que te deben son del estado de hoy.")

    # los 4 gráficos en una fila ancha (se reacomodan solos en pantallas angostas)
    meses_graf = [(f"{g.MESES[s['mes'] - 1]} {str(s['anio'])[2:]}", s["cobrado"],
                   (s["anio"], s["mes"]) == (mes or (hoy.year, hoy.month))) for s in t["serie_mensual"]]
    p_cobros = g.panel("Cobros por mes", g.columnas(meses_graf),
                       "Lo cobrado cada mes (capital más ganancia)" + (f", {de_que}." if modalidad else "."))

    if t["invertido_total"]:
        p_capital = g.panel("Capital: cuánto volvió y cuánto sigue afuera", g.reparto([
            ("Capital recuperado", t["recuperado_total"], ui.TONOS["ok"]),
            ("Todavía en la calle", min(t["capital_en_calle"], t["invertido_total"]), ui.TONOS["aviso"])]),
            f"De {ui.soles(t['invertido_total'])} prestados desde que empezaste, a la fecha.")
    else:
        p_capital = g.panel("Capital: cuánto volvió y cuánto sigue afuera",
                            '<div class="m3k-aldia"><span>Aún no hay créditos en esta modalidad.</span></div>')

    filas = [(c["nombre"], c["ganancia_real"], c["ganancia_proyectada"]) for c in t["comparacion"] if not modalidad or c["modalidad"] == modalidad]
    cuerpo = g.avance(t["ganancia_real"], t["ganancia_proyectada"], detalle=f"de la ganancia proyectada (cuotas que vencen {cuando})")
    if len(filas) > 1 or (filas and not modalidad):
        cuerpo += g.comparar(filas)
    p_ganancia = g.panel("Ganancia real y proyectada", cuerpo,
                         "Proyectada = interés de las cuotas que vencen en el periodo. Cada barra: lo ya ganado de ese interés.")

    seg = calc.composicion_cartera({"prestamos": t["prestamos_filtrados"]}, evals)
    if t["vencido"] > 0 and seg:
        cuerpo_m = g.dona(seg, f"{t['morosidad'] * 100:.0f} %", "atrasado")
    elif t["por_cobrar"] > 0:
        cuerpo_m = g.todo_al_dia(t["por_cobrar"])
    else:
        cuerpo_m = '<div class="m3k-aldia"><span>No hay dinero por cobrar en este momento.</span></div>'
    p_mora = g.panel("Morosidad: lo que te deben, por antigüedad", cuerpo_m,
                     f"Estado de hoy {de_que}. Morosidad = lo vencido ÷ lo que te deben.")
    st.markdown(f'<div class="m3k-panelera">{p_cobros}{p_ganancia}{p_capital}{p_mora}</div>', unsafe_allow_html=True)

    with st.expander("Detalle contable y por cliente", icon=":material/table_chart:"):
        reportes.de_un_vistazo(db, hoy)
        st.subheader("Por periodo", anchor=False)
        reportes.cuerpo(db, hoy)
    with st.expander("Cierre del mes", icon=":material/lock:"):
        cierre.seccion(db, hoy)
