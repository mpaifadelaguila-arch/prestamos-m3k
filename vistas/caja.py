"""Caja: cuánto tienes, cómo se formó, registrar entradas o salidas y los últimos movimientos."""

import streamlit as st

import calculos as calc
import datos
import estilos as ui
import navegacion as nav
import graficos as g
import operaciones as ops


TONO_TIPO = {"Cobro": "ok", "Aporte de capital": "ok", "Desembolso": "info", "Retiro": "aviso", "Gasto": "aviso", "Pago de servicio": "aviso"}
NOMBRE_TIPO = {"Desembolso": "Préstamo entregado"}
RECIENTES = 15


def _monto_coloreado(importe: float) -> ui.Raw:
    tono = ui.TONOS["ok"] if importe >= 0 else ui.TONOS["malo"]
    return ui.Raw(f'<span style="color:{tono};font-weight:600">{ui.esc(ui.soles(importe, signo=True))}</span>')


def mostrar() -> None:
    db = datos.cargar()
    hoy = calc.hoy()
    r = calc.resumen_caja(db)
    ui.encabezado("Caja", "Cuánto dinero tienes y por qué")

    # ---- cuánto tienes y cómo se formó, lado a lado ----
    por_tipo = {t: round(sum(m["monto"] for m in db["movimientos"] if not m.get("anulado") and m["tipo"] == t), 2) for t in ops.TIPOS_MOVIMIENTO}
    otros = por_tipo["retiro"] + por_tipo["gasto"] + por_tipo["servicio"]
    filas = [("Tu capital inicial", r["capital_base"], "mas"), ("Te pagaron los clientes", r["cobrado"], "mas")]
    filas += [("Pusiste más capital", por_tipo["aporte"], "mas")] if por_tipo["aporte"] else []
    filas += [("Prestaste", r["desembolsado"], "menos")]
    filas += [("Retiraste o gastaste", otros, "menos")] if otros else []
    filas += [("Tienes en caja", r["liquidez"], "total")]
    izq, der = st.columns([2, 3], vertical_alignment="center")
    with izq:
        ui.kpis([{"etiqueta": "Tienes en caja", "valor": ui.soles(r["liquidez"]), "heroe": True, "tono": "ok" if r["liquidez"] >= 0 else "malo",
                  "icono": "🏦", "nota": "Dinero disponible hoy para prestar"}])
    der.markdown(g.panel("¿De dónde sale ese dinero?", g.cascada(filas)), unsafe_allow_html=True)

    with st.expander("Registrar entrada o salida de dinero", expanded=not db["movimientos"] and not db["prestamos"], icon=":material/add_circle:"):
        with st.form("form_movimiento", clear_on_submit=True):
            tipo = st.radio("¿Qué pasó?", list(ops.TIPOS_MOVIMIENTO), format_func=lambda t: ops.TIPOS_MOVIMIENTO[t], horizontal=True)
            c1, c2 = st.columns(2)
            monto = c1.number_input("Monto (S/)", min_value=0.0, step=10.0, format="%.2f")
            fecha = c2.date_input("Fecha", value=hoy, format="DD/MM/YYYY")
            detalle = st.text_input("Detalle", placeholder="Ej.: aporte del socio, pasajes, internet")
            if st.form_submit_button("Guardar movimiento", type="primary"):
                try:
                    ops.registrar_movimiento(db, tipo, monto, fecha, detalle)
                except ValueError as e:
                    st.error(str(e))
                else:
                    datos.guardar(db)
                    ui.avisar("ok", "Movimiento registrado.")
                    st.rerun()

    st.subheader("Últimos movimientos", anchor=False)
    historial = list(reversed(calc.movimientos_con_saldo(db)))  # el saldo se calcula con todo el historial; se muestra lo más reciente primero
    filtro = nav.pestanas(["Todo", "Entradas", "Salidas"], "filtro_caja",
                          iconos={"Entradas": ":material/south_west:", "Salidas": ":material/north_east:"})
    if filtro == "Entradas":
        historial = [h for h in historial if h["monto"] > 0]
    elif filtro == "Salidas":
        historial = [h for h in historial if h["monto"] < 0]
    if not historial:
        ui.vacio("Sin movimientos", "Los préstamos, cobros y movimientos que registres aparecerán aquí.", "🏦")
    else:
        todos = st.session_state.get("caja_ver_todo", False)
        mostrados = historial if todos else historial[:RECIENTES]
        ui.tabla(["Fecha", "Qué pasó", "Detalle", "Monto", "Quedó en caja"],
                 [[ui.fecha_txt(h["fecha"]), ui.chip(NOMBRE_TIPO.get(h["tipo"], h["tipo"]), TONO_TIPO.get(h["tipo"], "neutro")), h["detalle"],
                   _monto_coloreado(h["monto"]), ui.soles(h["saldo"])] for h in mostrados],
                 numericas=(3, 4), sin_corte=(0,), etiqueta="Últimos movimientos", apilar=True)
        if len(historial) > RECIENTES:
            st.toggle(f"Ver los {len(historial)} movimientos", key="caja_ver_todo")

    manuales = [m for m in db["movimientos"] if not m.get("anulado")]
    with st.expander("Corregir un error", icon=":material/build:"):
        if manuales:
            st.markdown("**Anular una entrada o salida que registraste mal**")
            etiquetas = {m["id"]: f"{ui.fecha_txt(m['fecha'])} · {ops.TIPOS_MOVIMIENTO[m['tipo']].split(' (')[0]} · {ui.soles(m['monto'])} · {m.get('detalle', '')}" for m in manuales}
            elegido = st.selectbox("Movimiento", list(etiquetas), format_func=etiquetas.get)
            if st.button("Anular movimiento", key="anular_mov"):
                ops.anular_movimiento(db, elegido)
                datos.guardar(db)
                ui.avisar("ok", "Movimiento anulado.")
                st.rerun()
            st.divider()
        st.markdown("**Cambiar tu capital inicial**")
        st.caption("Solo si lo anotaste mal al empezar. Para meter o sacar dinero usa «Registrar entrada o salida». Pide un motivo y queda registrado.")
        nuevo = st.number_input("Nuevo capital inicial (S/)", min_value=0.0, value=float(r["capital_base"]), step=100.0, format="%.2f")
        motivo = st.text_input("Motivo", key="motivo_base")
        if st.button("Guardar capital inicial"):
            try:
                ops.cambiar_capital_base(db, nuevo, motivo)
            except ValueError as e:
                st.error(str(e))
            else:
                datos.guardar(db)
                ui.avisar("ok", "Capital inicial actualizado.")
                st.rerun()
