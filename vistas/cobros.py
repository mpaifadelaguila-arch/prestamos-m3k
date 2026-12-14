"""Registrar cobro: ventana flotante que se abre desde Inicio. Eliges las cuotas a cobrar y el monto se calcula solo."""

import streamlit as st

import calculos as calc
import datos
import estilos as ui
import navegacion as nav
import operaciones as ops
from vistas import comun


def _clave(sel: str, n: int) -> str:
    return f"cq_{sel}_{n}"


def _marcar_hasta(sel: str, pendientes: list[dict], hasta: int) -> None:
    """Marca las cuotas pendientes hasta la número `hasta` (inclusive) y desmarca las siguientes."""
    for c in pendientes:
        st.session_state[_clave(sel, c["n"])] = c["n"] <= hasta


def _inicializar_seleccion(sel: str, pendientes: list[dict], hasta: int | None = None) -> None:
    """La primera vez que se abre un crédito se marca la cuota pedida (adelanto), las vencidas, o la próxima si está al día."""
    # Streamlit olvida las casillas de un crédito si se muestra otro; sin casillas guardadas se vuelve a proponer.
    if not pendientes or any(str(k).startswith(f"cq_{sel}_") for k in st.session_state):
        return
    if hasta is None:
        vencidas = [c["n"] for c in pendientes if c["estado"] == "vencida"]
        hasta = max(vencidas) if vencidas else pendientes[0]["n"]
    _marcar_hasta(sel, pendientes, hasta)


def _atajo(sel: str, pendientes: list[dict], cual: str) -> None:
    if cual == "vencidas":
        vencidas = [c["n"] for c in pendientes if c["estado"] == "vencida"]
        _marcar_hasta(sel, pendientes, max(vencidas) if vencidas else 0)
    elif cual == "proxima":
        _marcar_hasta(sel, pendientes, pendientes[0]["n"] if pendientes else 0)
    else:
        _marcar_hasta(sel, pendientes, pendientes[-1]["n"] if pendientes else 0)


def _al_marcar(sel: str, pendientes: list[dict], n: int) -> None:
    """Marcar una cuota marca las anteriores; desmarcarla desmarca las posteriores (se cobra de la más antigua a la más nueva)."""
    marcada = st.session_state.get(_clave(sel, n), False)
    _marcar_hasta(sel, pendientes, n if marcada else n - 1)


def _limpiar_seleccion(sel: str) -> None:
    for k in [k for k in st.session_state if str(k).startswith((f"cq_{sel}_", f"parcial_{sel}", f"nt_{sel}", f"fc_{sel}"))]:
        del st.session_state[k]


def reiniciar(prestamo_id: str) -> None:
    """Se llama al tocar Cobrar o Adelantar: cada apertura de la ventana empieza limpia."""
    _limpiar_seleccion(prestamo_id)


@st.dialog("Registrar cobro", width="large")
def ventana(prestamo_id: str) -> None:
    _cuerpo(prestamo_id, None)


@st.dialog("Adelantar pago", width="large")
def ventana_adelanto(prestamo_id: str, fecha_iso: str) -> None:
    _cuerpo(prestamo_id, fecha_iso)


def _cuerpo(prestamo_id: str, adelanto: str | None) -> None:
    """Ventana flotante de una sola columna: monto y botón arriba, cuotas en filas cortas y lo demás plegado."""
    db = datos.cargar()
    hoy = calc.hoy()
    evals = calc.evaluar_cartera(db, hoy)
    sel = prestamo_id
    prestamo = ops.buscar(db["prestamos"], sel)
    if prestamo is None or evals[sel]["estado"] not in ("vigente", "vencido"):
        st.info("Este crédito ya no tiene cuotas por cobrar.")
        return
    ev = evals[sel]
    cliente = ops.buscar(db["clientes"], prestamo["cliente_id"]) or {}
    st.caption(f"{cliente.get('nombre', '—')} · Préstamo {prestamo['numero']:04d} · debe {ui.soles(ev['saldo'])}")

    f_cobro = st.session_state.get(f"fc_{sel}", hoy)  # la casilla de fecha está más abajo, plegada
    pagos = [p for p in db["pagos"] if not p.get("anulado")]
    ev_f = calc.evaluar_prestamo(prestamo, pagos, f_cobro, float(db["config"].get("mora_diaria_pct", 0) or 0))
    pendientes = [c for c in ev_f["cuotas"] if c["saldo"] > 0.004]
    mora = ev_f["mora_pendiente"]
    hasta = None
    if adelanto:
        dia = calc.fecha(adelanto)
        hasta = max([c["n"] for c in pendientes if calc.fecha(c["vence"]) <= dia] or [pendientes[0]["n"] if pendientes else 0])
    _inicializar_seleccion(sel, pendientes, hasta)

    marcadas = [c for c in pendientes if st.session_state.get(_clave(sel, c["n"]))]
    suma_cuotas = round(sum(c["saldo"] for c in marcadas), 2)
    total_elegido = round(suma_cuotas + (mora if marcadas or not pendientes else 0.0), 2)
    deuda_total = round(ev_f["saldo"] + mora, 2)

    caja = st.container(key="cobro_resumen")  # «Vas a cobrar» y el botón van arriba, aunque se calculan al final

    vencidas = [c for c in pendientes if c["estado"] == "vencida"]
    if adelanto and (vencidas or mora):
        st.warning(f"Tiene {len(vencidas)} cuota(s) vencida(s) por {ui.soles(sum(c['saldo'] for c in vencidas) + mora)}. Se cobran primero.")
    elif mora:
        st.info(f"Incluye mora de {ui.soles(mora)}, que se cobra primero.")

    cab = st.columns([1, 1], vertical_alignment="center")
    cab[0].markdown('<div class="pc-lbl" style="margin:0">Cuotas</div>', unsafe_allow_html=True)
    cab[1].button("Marcar todas", key=f"todas_{sel}", on_click=_atajo, args=(sel, pendientes, "todas"), type="tertiary", use_container_width=True)

    for c in pendientes:
        vence = calc.fecha(c["vence"])
        dias = (vence - f_cobro).days
        if dias < 0:
            cuando, tono = f"venció hace {-dias} día(s)", ui.TONOS["malo"]
        elif dias == 0:
            cuando, tono = "vence hoy", ui.TONOS["aviso"]
        else:
            cuando, tono = f"en {dias} día(s)", ui.TEXTO_SUAVE
        if c["pagado"] > 0.004:
            cuando += f" · ya pagó {ui.soles(c['pagado'])}"
        with st.container(key=f"tarj_cuota_{c['n']}"):  # una fila compacta: casilla · fecha y estado · saldo
            fila = st.columns([0.7, 3.2, 1.5], vertical_alignment="center")
            fila[0].checkbox(f"Cuota {c['n']}", key=_clave(sel, c["n"]), on_change=_al_marcar, args=(sel, pendientes, c["n"]), label_visibility="collapsed")
            fila[1].markdown(f'<b>Cuota {c["n"]} · {ui.fecha_dia(c["vence"])}</b><br><small style="color:{tono};font-weight:600">{cuando}</small>', unsafe_allow_html=True)
            fila[2].markdown(f'<div class="num" style="text-align:right;font-size:1.1rem"><b>{ui.soles(c["saldo"])}</b></div>', unsafe_allow_html=True)

    st.markdown('<div style="font-size:.875rem;margin:.6rem 0 .3rem">Medio de pago</div>', unsafe_allow_html=True)
    metodo = nav.pestanas(list(calc.METODOS_COBRO), f"mp_{sel}", ancho_completo=True, iconos={"Efectivo": ":material/payments:"})

    with st.expander("Fecha, otro monto o nota"):
        st.date_input("Fecha del cobro", value=hoy, min_value=min(hoy, calc.fecha(prestamo["fecha_desembolso"])), max_value=hoy,
                      format="DD/MM/YYYY", key=f"fc_{sel}")
        parcial = st.toggle("Cobrar otro monto (abono parcial)", key=f"parcial_{sel}",
                            help="Úsalo si el cliente paga menos que las cuotas marcadas. El monto se aplica desde la cuota más antigua.")
        if parcial:
            monto = st.number_input("Monto cobrado (S/)", min_value=0.0, max_value=float(deuda_total), value=float(min(total_elegido, deuda_total)),
                                    step=10.0, format="%.2f", key=f"mc_{sel}_{total_elegido}")
        else:
            monto = total_elegido
        nota = st.text_input("Nota", key=f"nt_{sel}", placeholder="Pagó con Yape")

    a_mora = min(monto, mora)
    a_cuotas = round(monto - a_mora, 2)
    detalle = "abono parcial" if parcial else f"{len(marcadas)} cuota(s)"
    fecha_txt = f" · {f_cobro.strftime('%d/%m/%Y')}" if f_cobro != hoy else ""
    with caja:
        st.markdown(
            f'<div class="m3k-fila" style="--tono:{ui.TONOS["ok"] if monto > 0 else ui.TONOS["neutro"]}"><div>'
            f'<small>Vas a cobrar</small><b class="num" style="font-size:1.5rem">{ui.soles(monto)}</b>'
            f'<small>{"Mora " + ui.soles(a_mora) + " + " if a_mora else ""}{detalle}{fecha_txt}</small></div>'
            f'<div class="num"><small style="white-space:nowrap">Quedará pendiente</small><b style="display:block">{ui.soles(max(0.0, round(deuda_total - monto, 2)))}</b></div></div>',
            unsafe_allow_html=True,
        )
        if st.button("Registrar adelanto" if adelanto else "Registrar cobro", key="cobro_registrar", type="primary", disabled=monto <= 0,
                     icon=":material/check_circle:", use_container_width=True):
            try:
                pago = ops.registrar_pago(db, sel, f_cobro, monto, metodo, nota, hoy_=hoy)
            except ValueError as e:
                st.error(str(e))
            else:
                datos.guardar(db)
                _limpiar_seleccion(sel)
                st.session_state["ultimo_pago"] = {"id": pago["id"], "folio": pago["folio"], "total": round(pago["monto_cuota"] + pago["monto_mora"], 2)}
                ui.avisar("ok", f"Cobro {pago['folio']} registrado.")
                st.rerun()  # cierra la ventana; Inicio muestra el aviso con el botón «Ver recibo»
