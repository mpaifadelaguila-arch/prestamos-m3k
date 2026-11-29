"""Inicio: indicadores, avance del mes, cobranza y gráficos de la cartera."""

from datetime import timedelta

import streamlit as st
import streamlit.components.v1 as componentes

import calculos as calc
import compartir
import contabilidad as cont
import datos
import estilos as ui
import graficos as g
from vistas import comun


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

    ui.encabezado("Control de cartera", ui.hoy_txt(hoy))

    if not db["clientes"]:
        ui.vacio("Aún no hay clientes",
                 "Empieza registrando tu primer cliente.", "👥")
        c1, c2 = st.columns(2)
        if c1.button("Registrar el primer cliente", type="primary", icon=":material/person_add:"):
            comun.ir_a("clientes")
        if c2.button("Ir a Configuración", icon=":material/settings:"):
            comun.ir_a("config")
        return

    # accesos directos a lo más usado (en el celular el menú lateral queda escondido)
    a1, a2, a3, a4 = st.columns(4)
    if a1.button("Cobrar", key="qa_cobrar", icon=":material/payments:", use_container_width=True, type="primary"):
        comun.ir_a("cobros")
    if a2.button("Nuevo crédito", key="qa_credito", icon=":material/add_circle:", use_container_width=True):
        st.session_state["_vista_prestamos"] = "Nuevo crédito"
        comun.ir_a("prestamos")
    if a3.button("Nuevo cliente", key="qa_cliente", icon=":material/person_add:", use_container_width=True):
        st.session_state["_abrir_nuevo_cliente"] = True
        comun.ir_a("clientes")
    if a4.button("Recibos", key="qa_recibos", icon=":material/receipt_long:", use_container_width=True):
        comun.ir_a("recibos")

    # el dinero y los cobros del día en una sola tarjeta: lo primero que se necesita saber
    en_caja = float(caja["liquidez"])
    en_calle = float(ind["capital_en_calle"])
    total_cap = en_caja + en_calle
    pct_caja = round(100 * max(en_caja, 0) / total_cap) if total_cap > 0 and en_caja > 0 else 0
    vencido_cls = "malo" if ind["vencido"] > 0 else "ok"
    foto = ui.foto_src("inicio_figura.webp")  # figura decorativa a la derecha (solo en pantallas anchas)
    figura = f'<img class="fig" alt="" src="{foto}">' if foto else ""
    st.markdown(
        f'<div class="m3k-hero{" con-fig" if foto else ""}"><div class="izq">'
        f'<div class="e">Capital total</div><div class="v num">{ui.esc(ui.soles(total_cap))}</div>'
        f'<div class="barra"><i style="width:{pct_caja}%"></i></div>'
        f'<div class="leyenda"><span><b class="d1"></b>Para prestar <strong class="num">{ui.esc(ui.soles(en_caja))}</strong></span>'
        f'<span><b class="d2"></b>Prestado en la calle <strong class="num">{ui.esc(ui.soles(en_calle))}</strong></span></div>'
        f'<div class="nota">{ind["prestamos_activos"]} préstamo(s) activo(s) · te deben {ui.esc(ui.soles(ind["por_cobrar"]))} con interés</div></div>'
        f'<div class="der">'
        f'<div class="mini"><div class="e">Para cobrar hoy</div><div class="v2 num">{ui.esc(ui.soles(ind["cobros_hoy_monto"]))}</div>'
        f'<small>{ind["cobros_hoy_n"]} cuota(s) vencen hoy</small></div>'
        f'<div class="mini {vencido_cls}"><div class="e">Vencido</div><div class="v2 num">{ui.esc(ui.soles(ind["vencido"]))}</div>'
        f'<small>{"Cuotas atrasadas" if ind["vencido"] > 0 else "Nadie atrasado"}</small></div>'
        f'</div>{figura}</div>', unsafe_allow_html=True)
    componentes.html(_CIFRAS_JS, height=0)

    st.subheader("Cobranza", anchor=False)
    cola = calc.cola_cobranza(db, evals, hoy)
    if not cola:
        ui.vacio("Todo al día", "No hay cuotas vencidas ni cobros pendientes para hoy.", "✅")
    for i, fila in enumerate(cola[:10]):
        pr = fila["prestamo"]
        detalle = []
        if fila["vencido"] > 0:
            detalle.append(f"{ui.soles(fila['vencido'])} vencido · {fila['cuotas_vencidas']} cuota(s) · {fila['atraso']} días de atraso")
        if fila["hoy"] > 0:
            detalle.append(f"{ui.soles(fila['hoy'])} vence hoy")
        with st.container(key=f"tarj_cob_{i}"):
            c1, c2, c3 = st.columns([3.2, 4.8, 1.3], vertical_alignment="center")
            c1.markdown(
                f'<b>{ui.esc(fila["cliente"].get("nombre", "—"))}</b><br><small style="color:{ui.TEXTO_SUAVE}">Préstamo {pr["numero"]:04d} · '
                f'{ui.esc(comun.nombre_modalidad(pr["modalidad"]))} · {ui.esc(fila["cliente"].get("telefono") or "sin teléfono")}</small>',
                unsafe_allow_html=True)
            enlace = compartir.enlace_chat(
                compartir.telefono_wa(fila["cliente"].get("telefono")),
                compartir.recordatorio(fila["cliente"].get("nombre", ""), ui.soles(fila["vencido"] + fila["hoy"]), fila["vencido"] > 0, pr["numero"]))
            recordar = (f' <a class="m3k-recordar" href="{ui.esc(enlace)}" target="_blank" rel="noopener">Recordar por WhatsApp</a>' if enlace else "")
            c2.markdown(f'{ui.chip("Vencido" if fila["vencido"] > 0 else "Vence hoy", "malo" if fila["vencido"] > 0 else "info")} '
                        f'<span class="num">{ui.esc(" · ".join(detalle))}</span>{recordar}', unsafe_allow_html=True)
            if c3.button("Cobrar", key=f"cobrar_{i}_{pr['id']}", icon=":material/payments:", use_container_width=True):
                st.session_state["cobro_prestamo"] = pr["id"]
                comun.ir_a("cobros")
    if len(cola) > 10:
        st.caption(f"Mostrando 10 de {len(cola)}. El detalle completo está en «Préstamos».")
    st.markdown('<div style="height:.5rem"></div>', unsafe_allow_html=True)

    proximos = calc.proximos_cobros(db, evals, hoy + timedelta(days=1))  # lo de hoy ya está en «Cobranza»
    st.subheader("Próximos cobros", anchor=False)
    if any(d["monto"] for d in proximos):
        st.markdown(g.panel("Lo que vence desde mañana", g.proximos_dias(proximos, hoy), "Lo de hoy está arriba, en Cobranza. No se cuentan los domingos."), unsafe_allow_html=True)
    else:
        st.caption("No hay cuotas que venzan en los próximos días.")

    with st.expander("Ver gráficos y más detalle", icon=":material/insights:"):
        mes = calc.avance_mes(db, evals, hoy)
        if mes["esperado"]:
            nombre_mes = cont.nombre_mes(cont.periodo_de(hoy)).split()[0].lower()
            st.markdown(g.panel("Avance de la cobranza del mes", g.avance(mes["cobrado"], mes["esperado"], nombre_mes)), unsafe_allow_html=True)

        semanas = calc.cuotas_por_semana(db, evals, hoy)
        composicion = calc.composicion_cartera(db, evals)
        if any(sm["esperado"] for sm in semanas) or composicion:
            st.subheader("Cartera", anchor=False)
            izq, der = st.columns([3, 2])
            if any(sm["esperado"] for sm in semanas):
                primera = next(k for k, sm in enumerate(semanas) if sm["esperado"] or sm["actual"])
                semanas = semanas[min(primera, len(semanas) - 4):]
                izq.markdown(g.panel("Cobrado frente a lo que vencía, por semana", g.semanas(semanas), "Cada grupo es una semana de lunes a sábado (la fecha es su lunes): en gris, lo que vencía; en verde, lo que ya se cobró de eso."),
                             unsafe_allow_html=True)
            if composicion:
                total = sum(c["monto"] for c in composicion)
                if any(c["gravedad"] > 0 for c in composicion):
                    der.markdown(g.panel("Lo que te deben, por antigüedad", g.dona(composicion, f"S/ {total:,.0f}", "te deben"),
                                         "Cada color es un tramo de atraso, de verde (al día) a rojo (muy atrasado)."), unsafe_allow_html=True)
                else:
                    der.markdown(g.panel("Lo que te deben", g.todo_al_dia(total)), unsafe_allow_html=True)

        serie = cont.serie_caja(cont.asientos(db, hoy, hoy), hoy, 30)
        if len({v for _, v in serie}) > 1:
            st.subheader("Caja", anchor=False)
            st.markdown(g.panel("Dinero disponible, últimos 30 días", g.linea(serie)), unsafe_allow_html=True)
