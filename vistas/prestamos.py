"""Préstamos: cartera con filtros y detalle por cuotas, y el simulador para crear un crédito nuevo."""

import streamlit as st

import calculos as calc
import datos
import estilos as ui
import navegacion as nav
import graficos as g
import operaciones as ops
from vistas import comun, recibos

FILTROS = {"Todos": None, "Al día": "vigente", "Vencidos": "vencido", "Cancelados": "cancelado", "Anulados": "anulado"}


def _proxima(ev: dict) -> str:
    prox = ev["proxima"]
    return f"{ui.soles(prox['saldo'])} · {ui.fecha_dia(prox['vence'])}" if prox else "—"


def _cartera(db: dict, evals: dict) -> None:
    if not db["prestamos"]:
        ui.vacio("Aún no hay créditos", "Crea el primero con el botón «Nuevo préstamo».", "💰")
        return
    # filtros con su conteo: sirven también de resumen de la cartera
    # «Todos» no incluye los anulados: quedan aparte, en su propia pestaña «Anulados»
    conteo = {k: sum(1 for p in db["prestamos"]
                     if (evals[p["id"]]["estado"] != "anulado" if v is None else evals[p["id"]]["estado"] == v)) for k, v in FILTROS.items()}
    visibles = [k for k in FILTROS if k == "Todos" or conteo[k]]
    if st.session_state.get("filtro_prestamo") not in visibles:
        st.session_state["filtro_prestamo"] = "Todos"
    filtro = nav.pestanas(visibles, "filtro_prestamo", etiquetas={k: f"{k} ({conteo[k]})" for k in visibles})
    buscar = st.text_input("Buscar cliente", placeholder="Buscar por nombre del cliente", key="buscar_prestamo", label_visibility="collapsed").strip().lower()

    lista = []
    for p in sorted(db["prestamos"], key=lambda x: x["numero"]):
        if FILTROS[filtro] and evals[p["id"]]["estado"] != FILTROS[filtro]:
            continue
        if not FILTROS[filtro] and evals[p["id"]]["estado"] == "anulado":
            continue
        if buscar and buscar not in comun.nombre_cliente(db, p["cliente_id"]).lower():
            continue
        lista.append(p)
    if not lista:
        ui.vacio("Sin créditos con ese filtro", "Cambia el estado o borra la búsqueda para ver más.", "🔍")
        return

    sel_actual = st.session_state.get("prestamo_sel")
    tarjetas = []
    for p in lista:
        ev = evals[p["id"]]
        pend = "—" if not ev["proxima"] else f"{ui.soles(ev['proxima']['saldo'])} · {ui.fecha_dia(ev['proxima']['vence'])}"
        tarjetas.append(
            f'<div class="m3k-cred{" sel" if p["id"] == sel_actual else ""}">'
            f'<div class="cab"><b>{ui.esc(comun.nombre_cliente(db, p["cliente_id"]))}</b>{ui.chip_prestamo(ev["estado"])}</div>'
            f'<div class="sub">Préstamo {p["numero"]:04d} · {ui.esc(comun.descripcion_credito(p))}</div>'
            f'<div class="saldo"><small>Saldo</small><span class="num">{ui.soles(ev["saldo"])}</span></div>'
            f'{ui.barra(ev["avance"])}'
            f'<div class="pie"><span>Próxima cuota</span><b class="num">{ui.esc(pend)}</b></div>'
            f'<div class="pie"><span>Prestado {ui.soles(p["monto"])}</span><span>{ui.fecha_txt(p["fecha_desembolso"])}</span></div>'
            f'</div>')
    st.markdown(f'<div class="m3k-creds">{"".join(tarjetas)}</div>', unsafe_allow_html=True)
    with st.expander("Ver tabla completa", icon=":material/table_rows:"):
        ui.tabla(
            ["N.º", "Cliente", "Modalidad", "Desembolso", "Capital", "Próxima cuota", "Cobrado", "Saldo", "Estado"],
            [[f"{p['numero']:04d}", comun.nombre_cliente(db, p["cliente_id"]),
              comun.descripcion_credito(p), ui.fecha_txt(p["fecha_desembolso"]),
              ui.soles(p["monto"]), _proxima(evals[p["id"]]), ui.barra(evals[p["id"]]["avance"]), ui.soles(evals[p["id"]]["saldo"]),
              ui.chip_prestamo(evals[p["id"]]["estado"])] for p in lista],
            numericas=(4, 7), sin_corte=(0, 1, 3, 5), etiqueta="Cartera de créditos", apilar=True,
        )


    st.subheader("Detalle del crédito", anchor=False)
    ids = [p["id"] for p in lista]
    if st.session_state.get("prestamo_sel") not in ids:
        st.session_state.pop("prestamo_sel", None)
    sel = st.selectbox("Crédito", ids, format_func=lambda i: comun.etiqueta_prestamo(db, ops.buscar(db["prestamos"], i)), key="prestamo_sel", label_visibility="collapsed")
    p, ev = ops.buscar(db["prestamos"], sel), evals[sel]

    # lo que ya está en la tabla (capital, total, cobrado, saldo) no se repite: aquí va lo que la tabla no dice
    st.markdown(g.panel(f"Préstamo {p['numero']:04d} · {comun.nombre_cliente(db, p['cliente_id'])}",
                        g.avance(ev["pagado"], p["total"], detalle="del total a pagar" + (f" · {ui.soles(ev['vencido'])} vencido" if ev["vencido"] else "")),
                        f"Entregado el {ui.fecha_txt(p['fecha_desembolso'])} en {p['entrega']} · folio {p['folio_desembolso']} · "
                        + f"interés {comun.texto_interes(p)}"), unsafe_allow_html=True)
    st.markdown(g.cuotas(ev["cuotas"]), unsafe_allow_html=True)
    st.markdown('<div style="height:.6rem"></div>', unsafe_allow_html=True)

    if st.button("Ver recibo del desembolso", icon=":material/receipt_long:"):
        recibos.ventana(sel)
    if ev["estado"] != "anulado":
        with st.expander("Anular este crédito"):
            st.caption("Solo se puede anular si no tiene cobros vigentes. El dinero vuelve a la caja y el folio queda registrado.")
            motivo = st.text_input("Motivo de la anulación", key=f"mot_anul_{sel}")
            if st.button("Anular crédito", key=f"anul_{sel}"):
                try:
                    ops.anular_prestamo(db, sel, motivo)
                except ValueError as e:
                    st.error(str(e))
                else:
                    datos.guardar(db)
                    ui.avisar("ok", "Crédito anulado.")
                    st.rerun()


MONTOS_RAPIDOS = (100, 200, 300, 500, 1000)
CLAVES_NUEVO = ("nc_monto", "nc_tasa", "nc_modalidad", "nc_meses", "nc_cuando", "nc_fecha", "nc_entrega", "nc_forzar")


def _poner_monto(valor: float) -> None:
    st.session_state["nc_monto"] = float(valor)


def _paso(n: int, titulo: str) -> None:
    st.markdown(f'<div class="m3k-paso"><span>{n}</span><b>{titulo}</b></div>', unsafe_allow_html=True)


FOTOS_MODALIDAD = {"diario": "orbita_diario.webp", "semanal": "orbita_semanal.webp", "mensual": "orbita_mensual.webp"}
ICONOS_MODALIDAD = {"diario": ":material/today:", "semanal": ":material/date_range:", "mensual": ":material/calendar_month:"}


def _tarjeta_modalidad(clave: str, monto: float, tasa: float) -> str:
    """Detalle de la modalidad elegida, con un ejemplo calculado sobre el monto escrito."""
    datos = {
        "diario": ("📅", "Lunes a sábado", ["24 cuotas, una por día de trabajo", f"{tasa:g} % en total", "Los domingos no se cuentan"]),
        "semanal": ("🗓️", "Cada 7 días", ["4 cuotas semanales", f"{tasa:g} % en total", "Cuotas iguales"]),
        "mensual": ("🌙", "De 1 a 3 meses", [f"{tasa:g} % por mes", "Solo interés; el capital va en la última cuota", "Se elige al entregar"]),
    }
    icono, sub, puntos = datos[clave]
    if clave == "mensual":
        cuota = ui.soles(monto * tasa / 100)  # interés de un mes
    else:
        cuota = ui.soles(calc.generar_cronograma(monto, tasa, clave, calc.hoy())[0]["monto"])
    ejemplo = f"{ui.soles(monto)} → <strong>{cuota}</strong> " + ("al mes" if clave == "mensual" else "por cuota")
    lista = "".join(f"<li>{ui.esc(x)}</li>" for x in puntos)
    return (f'<div class="m3k-modo sel"><div class="ico">{ui.ico(icono)}</div><b>{ui.esc(calc.MODALIDADES[clave]["nombre"])}</b>'
            f'<div class="sub">{ui.esc(sub)}</div><ul>{lista}</ul><div class="ej">{ejemplo}</div></div>')


def _elegir_modalidad(clave: str) -> None:
    st.session_state["nc_modalidad"] = clave


def _modalidades(monto: float, tasa: float) -> str:
    """Una imagen central que cambia según la modalidad, con las tres opciones alrededor (en órbita) y el detalle al lado."""
    opciones = calc.modalidades_ofrecidas()
    if st.session_state.get("nc_modalidad") not in opciones:
        st.session_state["nc_modalidad"] = opciones[0]
    elegida = st.session_state["nc_modalidad"]
    c_orb, c_det = st.columns([11, 9], gap="medium", vertical_alignment="center")
    with c_orb, st.container(key="orbita"):
        foto = ui.foto_src(FOTOS_MODALIDAD.get(elegida, ""))
        centro = (f'<img class="centro" alt="{ui.esc(calc.MODALIDADES[elegida]["nombre"])}" src="{foto}">' if foto
                  else '<div class="centro vacio"></div>')
        st.markdown(f'<div class="m3k-orbita o-{elegida}"><div class="anillo"></div><div class="puntos"><i></i><i></i><i></i></div>'
                    f'{centro}</div>', unsafe_allow_html=True)
        for clave in opciones:
            st.button(calc.MODALIDADES[clave]["nombre"], key=f"modo_btn_{clave}", icon=ICONOS_MODALIDAD.get(clave),
                      type="primary" if clave == elegida else "secondary", on_click=_elegir_modalidad, args=(clave,))
    with c_det:
        st.markdown(_tarjeta_modalidad(elegida, monto, tasa), unsafe_allow_html=True)
    return elegida


def _nuevo(db: dict, hoy, evals: dict) -> None:
    activos = [c for c in db["clientes"] if c["activo"]]
    if not activos:
        ui.vacio("Primero registra un cliente", "Un crédito necesita un cliente activo.", "👥")
        if st.button("Ir a Clientes", icon=":material/group:"):
            comun.ir_a("clientes")
        return

    ids = [c["id"] for c in activos]
    previo = st.session_state.pop("nuevo_credito_cliente", None)
    if previo in ids:
        st.session_state["nc_cliente"] = previo
    if st.session_state.get("nc_cliente") not in ids:
        st.session_state.pop("nc_cliente", None)
    # valores iniciales en el estado de la sesión (así los atajos de monto pueden cambiarlos)
    st.session_state.setdefault("nc_monto", 0.0)
    st.session_state.setdefault("nc_tasa", float(db["config"].get("tasa_default", 20.0)))

    # tres columnas, todo a la vista: 1 cliente y monto · 2 cómo se paga · 3 entrega y 4 resumen (en celular se apilan en ese orden)
    col_ab, col_c = st.columns([2.75, 1.25], gap="medium")
    with col_ab:
        col_a, col_b = st.columns([1.05, 1.6], gap="medium")
        hueco = st.container()  # debajo de los pasos 1 y 2: la simulación o el calendario de cobros, para no dejar el espacio vacío

    with col_a:
        with st.container(key="tarj_cliente"):
            _paso(1, "Cliente y monto")
            nombres = {c["id"]: f"{c['nombre']} · DNI {c['dni']}" for c in activos}
            cliente_id = st.selectbox("Cliente", ids, format_func=nombres.get, key="nc_cliente")
            c_monto, c_tasa = st.columns([3, 2])
            monto = c_monto.number_input("Monto (S/)", min_value=0.0, step=50.0, format="%.2f", key="nc_monto")
            tasa = c_tasa.number_input("Interés %", min_value=0.0, max_value=100.0, step=1.0, key="nc_tasa",
                                       help="Total del periodo, o por mes si es mensual")
            for ini in range(0, len(MONTOS_RAPIDOS), 3):  # atajos de 3 en 3 para que quepan en la columna angosta
                fila = st.columns(3)
                for col, v in zip(fila, MONTOS_RAPIDOS[ini:ini + 3]):
                    col.button(f"S/ {v:,}", key=f"nc_rapido_{v}", on_click=_poner_monto, args=(v,), use_container_width=True)
            vigentes = [p for p in db["prestamos"] if p["cliente_id"] == cliente_id and evals[p["id"]]["estado"] in ("vigente", "vencido")]
            if vigentes:
                deuda = sum(evals[p["id"]]["saldo"] for p in vigentes)
                atraso = any(evals[p["id"]]["estado"] == "vencido" for p in vigentes)
                (st.warning if atraso else st.info)(
                    f"Este cliente ya tiene {len(vigentes)} crédito(s) vigente(s) y debe {ui.soles(deuda)}" + (", con cuotas vencidas." if atraso else "."))

    with col_b:
        with st.container(key="tarj_pago"):
            _paso(2, "¿Cómo se paga?")
            modalidad = _modalidades(monto if monto > 0 else 1000.0, tasa)
            meses, fin_de_mes = None, False
            if modalidad == "mensual":
                st.markdown("**¿Cuántos meses?**")
                meses = int(nav.pestanas(list(calc.MESES_MENSUAL), "nc_meses", etiquetas={m: f"{m} {'mes' if m == 1 else 'meses'}" for m in calc.MESES_MENSUAL},
                                         ancho_completo=True))
                st.markdown("**¿Cuándo se cobra cada mes?**")
                fin_de_mes = nav.pestanas(["mismo_dia", "fin_de_mes"], "nc_cuando", ancho_completo=True,
                                          etiquetas={"mismo_dia": "Mismo día", "fin_de_mes": "Fin de mes"},
                                          iconos={"mismo_dia": ":material/event_repeat:", "fin_de_mes": ":material/event:"}) == "fin_de_mes"

    # ---------------- columna derecha: entrega del dinero y resumen en vivo con la confirmación ----------------
    with col_c:
        with st.container(key="tarj_entrega"):
            _paso(3, "Entrega del dinero")
            f0 = st.date_input("Fecha de desembolso", value=hoy, format="DD/MM/YYYY", key="nc_fecha")
            st.markdown("**¿Cómo se entrega?**")
            entrega = nav.pestanas(list(calc.ENTREGAS), "nc_entrega",
                                   iconos={"Efectivo": ":material/payments:"}, ancho_completo=True)

        if monto <= 0:
            with hueco:
                st.markdown(ui.con_iconos('<div class="m3k-simula"><div class="gran">🧮</div><b>Aquí verás la simulación</b>'
                            '<p>Escribe el monto, o elige uno de los atajos, y verás al instante:</p>'
                            '<ul><li>💵 cuánto paga el cliente en cada cuota</li><li>🧾 el total a pagar y el interés</li>'
                            '<li>📅 las fechas de cobro, antes de confirmar</li></ul></div>'), unsafe_allow_html=True)
            return
        _paso(4, "Resumen del crédito")

        plan = calc.generar_cronograma(monto, tasa, modalidad, f0, None, meses, fin_de_mes)
        total = calc.de_centimos(sum(calc.a_centimos(q["monto"]) for q in plan))
        if modalidad == "mensual":
            nota_cuota = (f"{len(plan)} cuota(s): solo interés, y en la última el capital" if len(plan) > 1 else "1 cuota: interés y capital")
            nota_interes = f"{tasa:g} % por mes" + (f" × {meses} meses" if meses > 1 else "") + (", primer tramo prorrateado" if fin_de_mes else "")
            pie = ("Cada cuota vence el último día del mes; si cae domingo, pasa al lunes." if fin_de_mes
                   else "Cada cuota vence el mismo día de cada mes; si cae domingo, pasa al lunes.")
        else:
            iguales = len({q["monto"] for q in plan[:-1]}) <= 1
            nota_cuota = f"{len(plan)} cuota(s)" + ("" if iguales else " · la última ajusta céntimos")
            nota_interes = f"{tasa:g} % sobre el capital"
            pie = "Los domingos no se cuentan: el plazo son 24 días de trabajo (lunes a sábado)."
        etiqueta_cuota = "Cuota" if modalidad != "mensual" or len(plan) == 1 else "Cuota mensual"
        st.markdown(
            f'<div class="m3k-recibo"><div class="gran"><span>{etiqueta_cuota}</span><b class="num">{ui.esc(ui.soles(plan[0]["monto"]))}</b>'
            f'<small>{ui.esc(nota_cuota)}</small></div>'
            f'<div class="fila"><div><span>Total a pagar</span><small>Hasta el {ui.esc(ui.fecha_txt(plan[-1]["vence"]))}</small></div><b class="num">{ui.esc(ui.soles(total))}</b></div>'
            f'<div class="fila"><div><span>Interés</span><small>{ui.esc(nota_interes)}</small></div><b class="num ok">{ui.esc(ui.soles(total - monto))}</b></div></div>',
            unsafe_allow_html=True)
        tarjetas = g.panel("Cuándo se cobra", g.cuotas([{**q, "pagado": 0.0, "estado": "pendiente", "atraso": 0} for q in plan]), pie)
        with hueco:
            if plan[0].get("dias"):
                tramo = plan[0]
                st.info(f"**Primera cuota ({ui.fecha_dia(tramo['vence'])}): solo {tramo['dias']} días de interés.** "
                        f"{tramo['dias']} días × {tasa / calc.DIAS_BASE_MES:.3f} % por día = {tasa * tramo['dias'] / calc.DIAS_BASE_MES:.2f} % del capital = {ui.soles(tramo['monto'])}.")
            if len(plan) > 8:  # 24 tarjetas seguidas cansan: se resumen y se pueden desplegar
                st.markdown(f"**{len(plan)} cuotas de {ui.soles(plan[0]['monto'])}**, de lunes a sábado: del {ui.fecha_dia(plan[0]['vence'])} al {ui.fecha_dia(plan[-1]['vence'])}.")
                with st.expander("Ver todas las fechas de cobro"):
                    st.markdown(tarjetas, unsafe_allow_html=True)
            else:
                st.markdown(tarjetas, unsafe_allow_html=True)

        liquidez = calc.resumen_caja(db)["liquidez"]
        quedara = round(liquidez - monto, 2)
        forzar = True
        if quedara < 0:
            st.warning(f"La caja tiene {ui.soles(liquidez)}, menos que el monto a entregar. Revisa la caja o registra un aporte de capital.")
            forzar = st.checkbox("Entregar de todos modos", key="nc_forzar")
        else:
            st.caption(f"Caja ahora {ui.soles(liquidez)}. Después de entregar quedará {ui.soles(quedara)}.")
        if st.button(f"Confirmar y entregar {ui.soles(monto)}", key="np_confirmar", type="primary", disabled=not forzar, icon=":material/check_circle:", use_container_width=True):
            try:
                p = ops.crear_prestamo(db, cliente_id, monto, tasa, modalidad, f0, entrega, meses=meses, fin_de_mes=fin_de_mes)
            except ValueError as e:
                st.error(str(e))
            else:
                datos.guardar(db)
                for k in CLAVES_NUEVO:  # el próximo crédito empieza con el formulario limpio
                    st.session_state.pop(k, None)
                st.session_state["_vista_prestamos"] = "Cartera"
                st.session_state["prestamo_sel"] = p["id"]
                ui.avisar("ok", f"Crédito {p['numero']:04d} registrado ({p['folio_desembolso']}).")
                st.rerun()


def mostrar() -> None:
    db = datos.cargar()
    hoy = calc.hoy()
    evals = calc.evaluar_cartera(db, hoy)
    ui.encabezado("Préstamos", f"{len(db['prestamos'])} crédito(s) registrado(s)")

    destino = st.session_state.pop("_vista_prestamos", None)
    if destino:
        st.session_state["vista_prestamos"] = destino
    # primero el nuevo préstamo (lo que más se hace); después la lista y el detalle de los préstamos
    vista = nav.pestanas(["Nuevo crédito", "Cartera"], "vista_prestamos",
                         etiquetas={"Nuevo crédito": "Nuevo préstamo", "Cartera": f"Mis préstamos ({len(db['prestamos'])})"},
                         iconos={"Nuevo crédito": ":material/add_circle:", "Cartera": ":material/list_alt:"})
    st.divider()
    if vista == "Cartera":
        _cartera(db, evals)
    else:
        _nuevo(db, hoy, evals)
