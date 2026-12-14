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
    with st.container(key="por_cobrar"):
        st.markdown('<div class="pc-cab"><b>Por cobrar</b><span>No se cuentan los domingos</span></div>', unsafe_allow_html=True)
        c_hoy, c_prox = st.columns([1, 1.9], gap="medium")
        with c_hoy:
            st.markdown(f'<div class="pc-lbl">Hoy · {g.DIAS[hoy.weekday()]} {hoy.day} {g.MESES[hoy.month - 1]}</div>', unsafe_allow_html=True)
            if not cola:
                st.markdown('<div class="pc-vacio">✅ Nada vence hoy ni está vencido.</div>', unsafe_allow_html=True)
            for i, fila in enumerate(cola[:6]):
                pr = fila["prestamo"]
                detalle = []
                if fila["vencido"] > 0:
                    detalle.append(f"{ui.soles(fila['vencido'])} vencido · {fila['cuotas_vencidas']} cuota(s) · {fila['atraso']} días de atraso")
                if fila["hoy"] > 0:
                    detalle.append(f"{ui.soles(fila['hoy'])} vence hoy")
                with st.container(key=f"tarj_cob_{i}"):
                    st.markdown(
                        f'<b>{ui.esc(fila["cliente"].get("nombre", "—"))}</b><br><small style="color:{ui.TEXTO_SUAVE}">Préstamo {pr["numero"]:04d} · '
                        f'{ui.esc(comun.nombre_modalidad(pr["modalidad"]))} · {ui.esc(fila["cliente"].get("telefono") or "sin teléfono")}</small><br>'
                        f'{ui.chip("Vencido" if fila["vencido"] > 0 else "Vence hoy", "malo" if fila["vencido"] > 0 else "info")} '
                        f'<span class="num">{ui.esc(" · ".join(detalle))}</span>', unsafe_allow_html=True)
                    enlace = compartir.enlace_chat(
                        compartir.telefono_wa(fila["cliente"].get("telefono")),
                        compartir.recordatorio(fila["cliente"].get("nombre", ""), ui.soles(fila["vencido"] + fila["hoy"]), fila["vencido"] > 0, pr["numero"]))
                    b_cobrar, b_wa = st.columns([1, 1.6], gap="small", vertical_alignment="center")
                    with b_cobrar:
                        if st.button("Cobrar", key=f"cobrar_{i}_{pr['id']}", icon=":material/payments:", use_container_width=True):
                            cobros.ventana(pr["id"])
                    if enlace:
                        b_wa.markdown(f'<a class="m3k-recordar" href="{ui.esc(enlace)}" target="_blank" rel="noopener noreferrer">Recordar por WhatsApp</a>', unsafe_allow_html=True)
            if len(cola) > 6:
                st.caption(f"Mostrando 6 de {len(cola)}. El detalle completo está en «Préstamos».")
        with c_prox:
            st.markdown('<div class="pc-lbl">Lo que viene · solo días con cobros</div>', unsafe_allow_html=True)
            if not proximos:
                st.markdown('<div class="pc-vacio">No hay cuotas que venzan en los próximos días.</div>', unsafe_allow_html=True)
            for d in proximos:
                faltan = (d["fecha"] - hoy).days
                cuando = "mañana" if faltan == 1 else f"en {faltan} días"
                with st.container(key=f"dia_{d['fecha'].isoformat()}"):
                    st.markdown(f'<div class="dia-cab"><b>{g.DIAS[d["fecha"].weekday()].capitalize()} {d["fecha"].day} {g.MESES[d["fecha"].month - 1]}</b>'
                                f'<span>{cuando}</span></div>', unsafe_allow_html=True)
                    for x in d["detalle"]:
                        n_col, m_col, b_col = st.columns([4.2, 1.6, 1.3], vertical_alignment="center")
                        n_col.markdown(f'<span class="dia-cli">{ui.esc(x["cliente"])}</span>', unsafe_allow_html=True)
                        m_col.markdown(f'<b class="num">{ui.soles(x["monto"])}</b>', unsafe_allow_html=True)
                        if b_col.button("Cobrar", key=f"adel_{x['prestamo_id']}_{d['fecha'].isoformat()}", icon=":material/payments:", use_container_width=True,
                                        help=f"Cobrar por adelantado a {x['cliente']}"):
                            cobros.ventana(x["prestamo_id"])
        if any(d["monto"] for d in proximos):
            st.markdown(f'<div class="pc-pie">En 28 días entrarían <b class="num">{ui.soles(esp["entra_28"])}</b>: '
                        f'tu caja pasaría de {ui.soles(esp["caja_hoy"])} a {ui.soles(esp["caja_28"])}.</div>', unsafe_allow_html=True)

    resumen.tablero(db, hoy)  # el tablero va al final: lo del día (cobranza y próximos cobros) queda justo bajo la banda
