"""Inicio: una banda con el capital, el bloque «Por cobrar» (hoy y próximos días) y el tablero del negocio."""

from datetime import timedelta

import streamlit as st
import streamlit.components.v1 as componentes

import calculos as calc
import compartir
import datos
import estilos as ui
import graficos as g
from vistas import cobros, comun, recibos, resumen


_CIFRAS_JS = r"""<script>(function(){try{var w=window.parent,d=w.document;
if(w.matchMedia('(prefers-reduced-motion: reduce)').matches)return;
function una(el){var t=el.textContent.trim();
/* mientras sube, el texto es provisional: no tomarlo como cifra nueva (si no, se quedaba a medias) */
if(el.dataset.escrito===t)return;if(el.dataset.contado===t)return;el.dataset.contado=t;
var m=t.match(/^(S\/\s*)(-?[\d,]*\.?\d+)$/);if(!m)return;var fin=parseFloat(m[2].replace(/,/g,''));if(!isFinite(fin)||fin===0)return;
var t0=null,dur=650;function fija(){el.textContent=t;el.dataset.escrito='';}
setTimeout(function(){if(el.dataset.contado===t)fija();},dur+400); /* seguro: siempre termina en la cifra exacta */
function paso(ts){if(el.dataset.contado!==t)return; /* la pantalla se actualizó: manda la nueva cifra */
if(el.textContent.trim()!==t&&el.textContent.trim()!==el.dataset.escrito)return;
if(t0===null)t0=ts;var p=Math.min((ts-t0)/dur,1),e=1-Math.pow(1-p,4);
if(p<1){var s=m[1]+(fin*e).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});el.dataset.escrito=s;el.textContent=s;w.requestAnimationFrame(paso);}else fija();}
w.requestAnimationFrame(paso);}
function todas(){d.querySelectorAll('.m3k-hero .v,.m3k-hero .v2').forEach(una);}
todas();setTimeout(todas,150);setTimeout(todas,500);}catch(e){}})();</script>"""


def mostrar() -> None:
    db = datos.cargar()
    hoy = calc.hoy()
    evals = calc.evaluar_cartera(db, hoy)
    ind = calc.indicadores(db, evals, hoy)
    caja = calc.resumen_caja(db)

    if not db["clientes"]:
        ui.encabezado("Control de cartera", ui.hoy_txt(hoy))
        ui.vacio("Aún no hay clientes",
                 "Empieza registrando tu primer cliente.", "👥")
        c1, c2 = st.columns(2)
        if c1.button("Registrar el primer cliente", type="primary", icon=":material/person_add:"):
            comun.ir_a("clientes")
        if c2.button("Ir a Configuración", icon=":material/settings:"):
            comun.ir_a("config")
        return

    ultimo = st.session_state.get("ultimo_pago")  # aviso del último cobro registrado desde la ventana «Registrar cobro»
    if ultimo:
        u1, u2 = st.columns([3, 1], vertical_alignment="center")
        u1.success(f"Último cobro registrado: {ultimo['folio']} por {ui.soles(ultimo['total'])}.")
        if u2.button("Ver recibo", key="ver_ultimo_recibo", icon=":material/receipt_long:"):
            recibos.ventana(ultimo["id"])

    # el dinero y los cobros del día en una sola tarjeta: lo primero que se necesita saber
    en_caja = float(caja["liquidez"])
    en_calle = float(ind["capital_en_calle"])
    total_cap = en_caja + en_calle
    pct_caja = round(100 * max(en_caja, 0) / total_cap) if total_cap > 0 and en_caja > 0 else 0
    foto = ui.foto_src("inicio_figura.webp")  # figura decorativa a la derecha (solo en pantallas anchas)
    figura = f'<img class="fig" alt="" src="{foto}">' if foto else ""
    icono_cab, _ = ui.SECCIONES.get("Control de cartera", ("🏠", ui.ACENTO))
    st.markdown(
        f'<div class="m3k-hero una{" con-fig" if foto else ""}"><div class="bg"></div>'
        f'<div class="tit"><div class="ico">{ui.ico(icono_cab)}</div><div><div class="marca">M3K · Préstamos personales</div>'
        f'<h1>Control de cartera</h1><p>{ui.esc(ui.hoy_txt(hoy))}</p></div></div>'
        f'<div class="izq">'
        f'<div class="e">Capital total</div><div class="v num">{ui.esc(ui.soles(total_cap))}</div>'
        f'<div class="barra"><i style="width:{pct_caja}%"></i></div>'
        f'<div class="leyenda"><span><b class="d1"></b>Para prestar <strong class="num">{ui.esc(ui.soles(en_caja))}</strong></span>'
        f'<span><b class="d2"></b>Prestado en la calle <strong class="num">{ui.esc(ui.soles(en_calle))}</strong></span></div>'
        f'</div>{figura}</div>', unsafe_allow_html=True)
    componentes.html(_CIFRAS_JS, height=0)

    cola = calc.cola_cobranza(db, evals, hoy)
    proximos = [d for d in calc.proximos_cobros(db, evals, hoy + timedelta(days=1)) if d["cuotas"]]  # solo días con cobros; lo de hoy va a la izquierda
    esp = calc.cobros_esperados(db, evals, hoy, None)
    venc_total = round(sum(f["vencido"] for f in cola), 2)
    hoy_total = round(sum(f["hoy"] for f in cola), 2)
    n_venc = sum(1 for f in cola if f["vencido"] > 0)
    n_hoy = sum(1 for f in cola if f["hoy"] > 0)
    cobrado_hoy = round(sum(p["monto_cuota"] + p.get("monto_mora", 0) for p in db["pagos"]
                            if not p.get("anulado") and calc.fecha(p["fecha"]) == hoy), 2)
    meta_hoy = round(cobrado_hoy + venc_total + hoy_total, 2)
    avisos = calc.alertas(db, evals, hoy)
    # lo vencido y lo de hoy ya están en la tarjeta «Cobros del día»: arriba quedan solo los demás avisos
    otros = [a for a in avisos if not a["texto"].startswith(("Cuotas vencidas:", "Hoy vencen"))]
    if otros or not avisos:
        st.markdown(g.alertas(otros), unsafe_allow_html=True)
    with st.container(key="por_cobrar"):
        st.markdown('<div class="pc-cab"><b>Cobros del día</b><span>No se cuentan los domingos</span></div>', unsafe_allow_html=True)
        vencidas = [f for f in cola if f["vencido"] > 0]
        if vencidas:
            with st.container(key="alerta_venc"):
                n_cuotas = sum(f["cuotas_vencidas"] for f in vencidas)
                nombres = [f["cliente"].get("nombre", "—") for f in vencidas]
                atraso_max = max(f["atraso"] for f in vencidas)
                titulo = f'{n_cuotas} cuota{"s" if n_cuotas != 1 else ""} vencida{"s" if n_cuotas != 1 else ""} · {ui.soles(venc_total)}'
                quien = nombres[0] if len(nombres) == 1 else f'{nombres[0]} y {len(nombres) - 1} más'
                cola_txt = f'{atraso_max} día{"s" if atraso_max != 1 else ""} de atraso' if len(nombres) == 1 else f'hasta {atraso_max} días de atraso'
                st.markdown(f'<div class="av-t">⚠️ {ui.esc(titulo)}</div><div class="av-s">{ui.esc(quien)} · {cola_txt}</div>', unsafe_allow_html=True)
                if len(vencidas) == 1:
                    fila = vencidas[0]
                    pr = fila["prestamo"]
                    with st.container(key="cob_venc"):
                        c_cobrar, c_wa = st.columns(2, vertical_alignment="center")
                        if c_cobrar.button("Cobrar", key=f"cobrar_venc_{pr['id']}", use_container_width=True, type="primary"):
                            cobros.reiniciar(pr["id"])
                            cobros.ventana(pr["id"])
                        enlace = compartir.enlace_chat(
                            compartir.telefono_wa(fila["cliente"].get("telefono")),
                            compartir.recordatorio(fila["cliente"].get("nombre", ""), ui.soles(fila["vencido"] + fila["hoy"]), True, pr["numero"], fila["atraso"], fila["cuotas_vencidas"]))
                        if enlace:
                            c_wa.markdown(f'<a class="m3k-recordar" href="{ui.esc(enlace)}" target="_blank" rel="noopener">Recordar</a>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="m3k-pfres"><div><small>Vence hoy</small><b class="num">{ui.soles(hoy_total)}</b><span class="nota">{n_hoy} cliente(s)</span></div>'
            f'<div><small>Cobrado hoy</small><b class="num">{ui.soles(cobrado_hoy)}</b><span class="nota">de {ui.soles(meta_hoy)}</span>'
            f'{ui.barra(cobrado_hoy / meta_hoy if meta_hoy else 0)}</div></div>', unsafe_allow_html=True)
        c_hoy, c_prox = st.container(), st.container()
        with c_hoy:
            st.markdown(f'<div class="pc-lbl">Para cobrar hoy · {g.DIAS[hoy.weekday()]} {hoy.day} {g.MESES[hoy.month - 1]}</div>', unsafe_allow_html=True)
            if not cola:
                st.markdown('<div class="pc-vacio">✅ Nada vence hoy ni está vencido.</div>', unsafe_allow_html=True)
            for i, fila in enumerate(cola[:10]):
                pr = fila["prestamo"]
                vencido = fila["vencido"] > 0
                estado = ui.chip(f"Vencido {fila['atraso']} días", "malo") if vencido else ui.chip("Vence hoy", "info")
                with st.container(key=f"cob_{i}"):
                    c_info, c_monto, c_cobrar, c_wa = st.columns([3.4, 1.5, 1.2, 1.5], vertical_alignment="center")
                    c_info.markdown(
                        f'<b>{ui.esc(fila["cliente"].get("nombre", "—"))}</b><br>{estado} '
                        f'<small style="color:{ui.TEXTO_SUAVE}">Préstamo {pr["numero"]:04d} · {ui.esc(comun.nombre_modalidad(pr["modalidad"]))}</small>', unsafe_allow_html=True)
                    c_monto.markdown(f'<div class="num cob-monto">{ui.soles(fila["vencido"] + fila["hoy"])}</div>', unsafe_allow_html=True)
                    if c_cobrar.button("Cobrar", key=f"cobrar_{i}_{pr['id']}", use_container_width=True, type="primary"):
                        cobros.reiniciar(pr["id"])
                        cobros.ventana(pr["id"])
                    enlace = compartir.enlace_chat(
                        compartir.telefono_wa(fila["cliente"].get("telefono")),
                        compartir.recordatorio(fila["cliente"].get("nombre", ""), ui.soles(fila["vencido"] + fila["hoy"]), vencido, pr["numero"], fila["atraso"], fila["cuotas_vencidas"]))
                    if enlace:
                        c_wa.markdown(f'<a class="m3k-recordar" href="{ui.esc(enlace)}" target="_blank" rel="noopener">WhatsApp</a>', unsafe_allow_html=True)
            if len(cola) > 10:
                st.caption(f"Mostrando 10 de {len(cola)}. El detalle completo está en «Préstamos».")
        with c_prox:
            st.markdown('<div class="pc-lbl">Próximos días · solo días con cobros</div>', unsafe_allow_html=True)
            if not proximos:
                st.markdown('<div class="pc-vacio">No hay cuotas que venzan en los próximos días.</div>', unsafe_allow_html=True)
            for d in proximos:
                faltan = (d["fecha"] - hoy).days
                cuando = "mañana" if faltan == 1 else f"en {faltan} días"
                with st.container(key=f"dia_{d['fecha'].isoformat()}"):
                    st.markdown(f'<div class="dia-cab"><b>{g.DIAS[d["fecha"].weekday()].capitalize()} {d["fecha"].day} {g.MESES[d["fecha"].month - 1]}</b>'
                                f'<span>{cuando}</span>' + (f'<strong class="num">{ui.soles(d["monto"])}</strong>' if len(d["detalle"]) > 1 else '') + '</div>', unsafe_allow_html=True)
                    for x in d["detalle"]:
                        n_col, m_col, b_col = st.columns([3.6, 1.5, 1.9], vertical_alignment="center")
                        n_col.markdown(f'<span class="dia-cli">{ui.esc(x["cliente"])}</span>', unsafe_allow_html=True)
                        m_col.markdown(f'<b class="num">{ui.soles(x["monto"])}</b>', unsafe_allow_html=True)
                        if b_col.button("Adelantar", key=f"adel_{x['prestamo_id']}_{d['fecha'].isoformat()}", use_container_width=True,
                                        help=f"Cobrar por adelantado a {x['cliente']}"):
                            cobros.reiniciar(x["prestamo_id"])
                            cobros.ventana_adelanto(x["prestamo_id"], d["fecha"].isoformat())

    resumen.tablero(db, hoy)  # el tablero va al final: lo del día (cobranza y próximos cobros) queda justo bajo la banda
