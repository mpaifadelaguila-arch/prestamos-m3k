"""Préstamos: cartera con filtros y detalle por cuotas, y el simulador para crear un crédito nuevo."""

import streamlit as st

import calculos as calc
import datos
import estilos as ui
import navegacion as nav
import operaciones as ops
from vistas import comun, recibos

FILTROS = {"Todos": None, "Al día": "vigente", "Vencidos": "vencido", "Cancelados": "cancelado"}


ORDEN_ESTADO = {"vencido": 0, "vigente": 1, "cancelado": 2, "anulado": 3}


def _resumen(db: dict, evals: dict) -> None:
    """Dos cifras para decidir de un vistazo: lo que falta cobrar y, aparte, lo que ya está atrasado."""
    activos = [evals[p["id"]] for p in db["prestamos"] if evals[p["id"]]["estado"] in ("vigente", "vencido")]
    por_cobrar = round(sum(ev["saldo"] for ev in activos), 2)
    vencido = round(sum(ev["vencido"] for ev in activos), 2)
    n_venc = sum(1 for ev in activos if ev["estado"] == "vencido")
    nota_venc = f"{n_venc} crédito(s) con cuotas atrasadas" if vencido else "Nada atrasado"
    st.markdown(
        f'<div class="m3k-pfres"><div><small>Por cobrar</small><b>{ui.soles(por_cobrar)}</b><span class="nota">{len(activos)} crédito(s) activo(s)</span></div>'
        f'<div class="{"malo" if vencido else ""}"><small>Vencido</small><b>{ui.soles(vencido)}</b><span class="nota">{nota_venc}</span></div></div>',
        unsafe_allow_html=True)


def _tabla_cuotas(cuotas: list[dict]) -> str:
    filas = []
    for c in cuotas:
        extra = ""
        if c["estado"] == "vencida" and c["atraso"]:
            extra = f' · {c["atraso"]} d'
        elif c["estado"] == "parcial":
            extra = f' · pagó {ui.soles(c["pagado"])}'
        filas.append(f'<tr class="{c["estado"]}"><td>{c["n"]}</td><td>{ui.esc(ui.fecha_dia(c["vence"]))}</td>'
                     f'<td class="n">{ui.soles(c["monto"])}</td><td>{ui.chip_cuota(c["estado"])}{ui.esc(extra)}</td></tr>')
    return f'<table><thead><tr><th>N.º</th><th>Vence</th><th class="n">Cuota</th><th>Estado</th></tr></thead><tbody>{"".join(filas)}</tbody></table>'


def _fila(db: dict, p: dict, ev: dict, abierta: bool) -> str:
    """Un crédito en una fila compacta: cuántas cuotas van, cuánto falta, cuándo toca y si hay atraso. Se abre para ver cada cuota."""
    estado, cuotas = ev["estado"], ev["cuotas"]
    total = len(cuotas)
    pagadas = sum(1 for c in cuotas if c["estado"] == "pagada")
    color = ui.TONOS[ui.ESTADOS_PRESTAMO[estado][1]]
    if estado == "anulado":
        progreso = '<span>Crédito anulado</span>'
        prox = "Sin cobros pendientes"
    else:
        progreso = f'<span><b>{pagadas} de {total}</b> pagadas</span>{ui.barra(ev["avance"])}'
        prox = "Todo cobrado" if estado == "cancelado" else (
            f'Faltan {total - pagadas} · próxima: {ui.fecha_dia(ev["proxima"]["vence"])} · {ui.soles(ev["proxima"]["saldo"])}' if ev["proxima"] else "—")
    atraso = ""
    if ev["vencido"]:
        venc = [c for c in cuotas if c["estado"] == "vencida"]
        atraso = (f'<div class="atraso">{len(venc)} vencida(s) · hasta {max(c["atraso"] for c in venc)} días · '
                  f'{ui.soles(ev["vencido"])}</div>')
    info = (f'Entregado el {ui.fecha_txt(p["fecha_desembolso"])} en {p["entrega"]} · folio {p["folio_desembolso"]} · '
            f'interés {comun.texto_interes(p)} · prestado {ui.soles(p["monto"])}')
    return (f'<details class="m3k-pf"{" open" if abierta else ""} style="--c:{color}"><summary>'
            f'<div class="quien"><b>{ui.esc(comun.nombre_cliente(db, p["cliente_id"]))}</b><small>N.º {p["numero"]:04d} · {ui.esc(comun.descripcion_credito(p))}</small></div>'
            f'{ui.chip_prestamo(estado)}'
            f'<div class="cuotas">{progreso}</div>'
            f'<div class="saldo">Saldo <b class="num">{ui.soles(ev["saldo"])}</b></div>'
            f'<div class="prox">{ui.esc(prox)}</div>{atraso}</summary>'
            f'<div class="det"><div class="info">{ui.esc(info)}</div>{_tabla_cuotas(cuotas)}</div></details>')


def _cartera(db: dict, evals: dict) -> None:
    if not db["prestamos"]:
        ui.vacio("Aún no hay créditos", "Crea el primero con el botón «Nuevo préstamo».", "💰")
        return
    _resumen(db, evals)
    # filtros con su conteo: sirven también de resumen de la cartera
    # los créditos anulados no se muestran en esta pantalla (siguen guardados en el registro)
    conteo = {k: sum(1 for p in db["prestamos"]
                     if (evals[p["id"]]["estado"] != "anulado" if v is None else evals[p["id"]]["estado"] == v)) for k, v in FILTROS.items()}
    visibles = [k for k in FILTROS if k == "Todos" or conteo[k]]
    if st.session_state.get("filtro_prestamo") not in visibles:
        st.session_state["filtro_prestamo"] = "Todos"
    filtro = nav.pestanas(visibles, "filtro_prestamo", etiquetas={k: f"{k} ({conteo[k]})" for k in visibles})
    buscar = st.text_input("Buscar cliente", placeholder="Buscar por nombre del cliente", key="buscar_prestamo", label_visibility="collapsed").strip().lower()

    lista = []
    for p in db["prestamos"]:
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

    # lo más urgente arriba: vencidos, luego los que vencen antes, después cancelados y anulados
    def urgencia(p: dict):
        ev = evals[p["id"]]
        prox = ev["proxima"]["vence"] if ev["proxima"] and ev["estado"] in ("vigente", "vencido") else None
        return (ORDEN_ESTADO.get(ev["estado"], 9), prox is None, prox or "", p["numero"])
    lista.sort(key=urgencia)

    sel_actual = st.session_state.get("prestamo_sel")
    st.markdown(f'<div class="m3k-pfs">{"".join(_fila(db, p, evals[p["id"]], p["id"] == sel_actual) for p in lista)}</div>', unsafe_allow_html=True)
    st.caption("Toca un crédito para ver sus cuotas.")

    st.subheader("Acciones del crédito", anchor=False)
    ids = [p["id"] for p in lista]
    if st.session_state.get("prestamo_sel") not in ids:
        st.session_state.pop("prestamo_sel", None)
    sel = st.selectbox("Crédito", ids, format_func=lambda i: comun.etiqueta_prestamo(db, ops.buscar(db["prestamos"], i)), key="prestamo_sel", label_visibility="collapsed")
    ev = evals[sel]

    if st.button("Ver recibo del desembolso", icon=":material/receipt_long:"):
        recibos.ventana(sel)
    with st.expander("Eliminar este crédito"):
        st.caption("Se borra por completo y no deja registro; la numeración se ajusta sola. Solo se puede si no tiene cobros vigentes.")
        if st.button("Eliminar crédito", key=f"elim_{sel}"):
            try:
                ops.eliminar_prestamo(db, sel)
            except ValueError as e:
                st.error(str(e))
            else:
                st.session_state.pop("prestamo_sel", None)
                datos.guardar(db)
                ui.avisar("ok", "Crédito eliminado.")
                st.rerun()


MONTOS_RAPIDOS = (100, 200, 300, 400, 500, 600, 700, 800, 900, 1000)
MONTO_MAXIMO = 3000.0  # los botones rápidos llegan a S/ 1,000; «Otro monto» permite hasta aquí
CLAVES_NUEVO = ("nc_monto", "nc_modalidad", "nc_meses", "nc_cuando", "nc_fecha", "nc_entrega", "nc_forzar")


def _poner_monto(valor: float) -> None:
    st.session_state["nc_monto"] = float(valor)


def _paso(n: int, titulo: str) -> None:
    st.markdown(f'<div class="m3k-paso"><span>{n}</span><b>{titulo}</b></div>', unsafe_allow_html=True)


FOTOS_MODALIDAD = {"diario": "orbita_diario.webp", "semanal": "orbita_semanal.webp", "mensual": "orbita_mensual.webp"}
ICONOS_MODALIDAD = {"diario": ":material/today:", "semanal": ":material/date_range:", "mensual": ":material/calendar_month:"}


def _tarjeta_modalidad(clave: str, monto: float, tasa: float) -> str:
    """Detalle de la modalidad elegida, con un ejemplo calculado sobre el monto escrito."""
    datos = {
        "diario": ("📅", "Lunes a sábado", ["24 cuotas, una por día", f"{tasa:g} % en total", "Los domingos no se cuentan"]),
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


def _modalidades(monto: float, tasa: float) -> str:
    """Semanal y mensual primero (las que se usan); Diario queda al final, más discreto. Debajo, la imagen animada y el detalle de la elegida."""
    ofrecidas = calc.modalidades_ofrecidas()
    opciones = [k for k in ("semanal", "mensual", "diario") if k in ofrecidas]
    elegida = nav.pestanas(opciones, "nc_modalidad", etiquetas={k: calc.MODALIDADES[k]["nombre"] for k in opciones},
                           iconos=ICONOS_MODALIDAD, ancho_completo=True)
    foto = ui.foto_src(FOTOS_MODALIDAD.get(elegida, ""))
    centro = (f'<img class="centro" alt="{ui.esc(calc.MODALIDADES[elegida]["nombre"])}" src="{foto}">' if foto
              else '<div class="centro vacio"></div>')
    st.markdown(f'<div class="m3k-modvista"><div class="m3k-giro o-{elegida}" aria-hidden="true"><div class="anillo"></div>'
                f'<div class="puntos"><i></i><i></i><i></i></div>{centro}</div>{_tarjeta_modalidad(elegida, monto, tasa)}</div>',
                unsafe_allow_html=True)
    return elegida


def _tabla_cronograma(plan: list[dict], mensual: bool) -> str:
    """Cuándo se cobra, en tabla (el mismo formato que las cuotas de Mis préstamos)."""
    filas = []
    for q in plan:
        nota = ""
        if mensual and len(plan) > 1:
            nota = f'<br><small>{"interés y capital" if q.get("capital") else "solo interés"}</small>'
        filas.append(f'<tr><td>{q["n"]}</td><td>{ui.esc(ui.fecha_dia(q["vence"]))}</td><td class="n">{ui.soles(q["monto"])}{nota}</td></tr>')
    return (f'<div class="m3k-tcuo"><table><thead><tr><th>N.º</th><th>Vence</th><th class="n">Cuota</th></tr></thead>'
            f'<tbody>{"".join(filas)}</tbody></table></div>')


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
    st.session_state.setdefault("nc_monto", 0.0)
    tasa = float(db["config"].get("tasa_default", 20.0))  # el interés es el mismo para todos; se cambia en Configuración

    # a la izquierda los pasos 1 a 3; a la derecha el resumen con las fechas de cobro (en celular se apilan en ese orden)
    col_pasos, col_res = st.columns([1.7, 1], gap="medium")

    with col_pasos:
        with st.container(key="tarj_cliente"):
            _paso(1, "Cliente y monto")
            nombres = {c["id"]: f"{c['nombre']} · DNI {c['dni']}" for c in activos}
            cliente_id = st.selectbox("Cliente", ids, format_func=nombres.get, key="nc_cliente")
            actual = float(st.session_state.get("nc_monto", 0.0))
            st.markdown(f'<div class="m3k-fijo">Interés fijo: <b>{tasa:g} %</b></div>', unsafe_allow_html=True)
            with st.container(key="montos"):
                for ini in range(0, len(MONTOS_RAPIDOS), 5):  # dos filas parejas de cinco
                    fila = st.columns(5)
                    for col, v in zip(fila, MONTOS_RAPIDOS[ini:ini + 5]):
                        col.button(f"S/{v}", key=f"nc_rapido_{v}", on_click=_poner_monto, args=(v,), use_container_width=True,
                                   type="primary" if actual == v else "secondary")
            with st.expander("Otro monto", expanded=actual > MONTOS_RAPIDOS[-1]):
                monto = st.number_input(f"Monto (S/) · hasta S/ {MONTO_MAXIMO:,.0f}", min_value=0.0, step=50.0, format="%.2f", key="nc_monto")
                if monto > MONTO_MAXIMO:  # aviso claro debajo del campo, en vez del iconito del navegador
                    st.error(f"El máximo es S/ {MONTO_MAXIMO:,.0f}.")
                    monto = 0.0
            vigentes = [p for p in db["prestamos"] if p["cliente_id"] == cliente_id and evals[p["id"]]["estado"] in ("vigente", "vencido")]
            if any(evals[p["id"]]["estado"] == "vencido" for p in vigentes):  # solo se avisa si el cliente ya está atrasado
                st.warning("Este cliente tiene cuotas vencidas en otro crédito.")

        with st.container(key="tarj_pago"):
            _paso(2, "¿Cómo se paga?")
            modalidad = _modalidades(monto if monto > 0 else 500.0, tasa)
            meses, fin_de_mes = None, False
            if modalidad == "mensual":
                st.markdown("**¿Cuántos meses?**")
                meses = int(nav.pestanas(list(calc.MESES_MENSUAL), "nc_meses", etiquetas={m: f"{m} {'mes' if m == 1 else 'meses'}" for m in calc.MESES_MENSUAL},
                                         ancho_completo=True))
                st.markdown("**¿Cuándo se cobra cada mes?**")
                fin_de_mes = nav.pestanas(["mismo_dia", "fin_de_mes"], "nc_cuando", ancho_completo=True,
                                          etiquetas={"mismo_dia": "Mismo día", "fin_de_mes": "Fin de mes"},
                                          iconos={"mismo_dia": ":material/event_repeat:", "fin_de_mes": ":material/event:"}) == "fin_de_mes"

        with st.container(key="tarj_entrega"):
            _paso(3, "Desembolso")
            f0 = st.date_input("Fecha de desembolso", value=hoy, max_value=hoy, format="DD/MM/YYYY", key="nc_fecha")
            with st.expander(f"Entrega: {st.session_state.get('nc_entrega', 'Efectivo')} · cambiar"):
                entrega = nav.pestanas(list(calc.ENTREGAS), "nc_entrega", iconos={"Efectivo": ":material/payments:"}, ancho_completo=True)

    with col_res:
        with st.container(key="tarj_resumen"):
            _paso(4, "Resumen del crédito")
            if monto <= 0:
                st.markdown('<div class="m3k-recibo sim"><div class="gran"><span>Cuota</span><b class="num">S/ —</b><small>Elige un monto</small></div>'
                            '<div class="fila"><div><span>Total a pagar</span></div><b class="num">S/ —</b></div>'
                            '<div class="fila"><div><span>Interés</span></div><b class="num">S/ —</b></div></div>', unsafe_allow_html=True)
                st.caption("Elige un monto arriba y aquí verás la cuota, el total y las fechas de cobro.")
                return

            plan = calc.generar_cronograma(monto, tasa, modalidad, f0, None, meses, fin_de_mes)
            total = calc.de_centimos(sum(calc.a_centimos(q["monto"]) for q in plan))
            if modalidad == "mensual":
                nota_cuota = (f"{len(plan)} cuota(s): solo interés, y en la última el capital" if len(plan) > 1 else "1 cuota: interés y capital")
                nota_interes = f"{tasa:g} % por mes" + (f" × {meses} meses" if meses > 1 else "") + (", primer tramo prorrateado" if plan[0].get("dias") else "")
                pie = ("Cada cuota vence el último día del mes; si cae domingo, se cobra el sábado anterior." if fin_de_mes
                       else "Cada cuota vence el mismo día de cada mes; si cae domingo, pasa al lunes.")
            else:
                iguales = len({q["monto"] for q in plan[:-1]}) <= 1
                nota_cuota = f"{len(plan)} cuota(s)" + ("" if iguales else " · la última ajusta céntimos")
                nota_interes = f"{tasa:g} % sobre el capital"
                pie = "Los domingos no se cuentan: el plazo son 24 días de trabajo (lunes a sábado)." if modalidad == "diario" else "Una cuota cada 7 días."
            etiqueta_cuota = "Cuota" if modalidad != "mensual" or len(plan) == 1 else "Cuota mensual"
            st.markdown(
                f'<div class="m3k-recibo sim"><div class="gran"><span>{etiqueta_cuota}</span><b class="num">{ui.esc(ui.soles(plan[0]["monto"]))}</b>'
                f'<small>{ui.esc(nota_cuota)}</small></div>'
                f'<div class="fila"><div><span>Total a pagar</span><small>Hasta el {ui.esc(ui.fecha_txt(plan[-1]["vence"]))}</small></div><b class="num">{ui.esc(ui.soles(total))}</b></div>'
                f'<div class="fila"><div><span>Interés</span><small>{ui.esc(nota_interes)}</small></div><b class="num ok">{ui.esc(ui.soles(total - monto))}</b></div></div>',
                unsafe_allow_html=True)
            if plan[0].get("dias"):
                tramo = plan[0]
                st.info(f"**Primera cuota ({ui.fecha_dia(tramo['vence'])}): solo {tramo['dias']} días de interés.** "
                        f"{tramo['dias']} días × {tasa / calc.DIAS_BASE_MES:.3f} % por día = {tasa * tramo['dias'] / calc.DIAS_BASE_MES:.2f} % del capital = {ui.soles(tramo['monto'])}.")
            st.markdown("**Cuándo se cobra**")
            tabla = _tabla_cronograma(plan, modalidad == "mensual")
            if len(plan) > 8:  # 24 filas seguidas cansan: se resumen y se pueden desplegar
                st.markdown(f"**{len(plan)} cuotas de {ui.soles(plan[0]['monto'])}**, de lunes a sábado: del {ui.fecha_dia(plan[0]['vence'])} al {ui.fecha_dia(plan[-1]['vence'])}.")
                with st.expander("Ver todas las fechas de cobro"):
                    st.markdown(tabla, unsafe_allow_html=True)
            else:
                st.markdown(tabla, unsafe_allow_html=True)
            st.caption(pie)

            liquidez = calc.resumen_caja(db)["liquidez"]
            quedara = round(liquidez - monto, 2)
            forzar = True
            if quedara < 0:
                st.warning(f"La caja tiene {ui.soles(liquidez)}, menos que el monto a entregar. Revisa la caja o registra un aporte de capital.")
                forzar = st.checkbox("Entregar de todos modos", key="nc_forzar")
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
    if ops.eliminar_anulados(db):  # limpieza de los créditos que ya estaban anulados
        datos.guardar(db)
    hoy = calc.hoy()
    evals = calc.evaluar_cartera(db, hoy)
    ui.encabezado("Préstamos", f"{sum(1 for p in db['prestamos'] if evals[p['id']]['estado'] != 'anulado')} crédito(s) registrado(s)")

    destino = st.session_state.pop("_vista_prestamos", None)
    if destino:
        st.session_state["vista_prestamos"] = destino
    # primero el nuevo préstamo (lo que más se hace); después la lista y el detalle de los préstamos
    vista = nav.pestanas(["Nuevo crédito", "Cartera"], "vista_prestamos",
                         etiquetas={"Nuevo crédito": "Nuevo préstamo", "Cartera": f"Mis préstamos ({sum(1 for p in db['prestamos'] if evals[p['id']]['estado'] != 'anulado')})"},
                         iconos={"Nuevo crédito": ":material/add_circle:", "Cartera": ":material/list_alt:"})
    st.divider()
    if vista == "Cartera":
        _cartera(db, evals)
    else:
        _nuevo(db, hoy, evals)
