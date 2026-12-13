"""M3K Préstamos Personales: punto de entrada (acceso con clave y menú de navegación).

Ejecutar:  streamlit run app.py
Clave:     secreto `app_password` (en local, .streamlit/secrets.toml). Solo para pruebas
           locales se puede entrar sin clave con la variable PRESTAMOS_SIN_CLAVE=1.
"""

import hmac
import os
import time
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as componentes

def _icono():
    """Logo M3K como icono de la pestaña y del acceso directo (si falta el archivo, un icono genérico)."""
    try:
        from PIL import Image
        return Image.open(Path(__file__).parent / "docs" / "iconos" / "icono-512.png")
    except Exception:
        return ":material/payments:"


st.set_page_config(page_title="Préstamos M3K", page_icon=_icono(), layout="wide", initial_sidebar_state="auto",
                   menu_items={"Get help": None, "Report a bug": None, "About": "M3K Préstamos: control de préstamos, cobros y caja."})

import calculos as calc  # noqa: E402
import datos  # noqa: E402
import drive_json  # noqa: E402
import estilos  # noqa: E402
from vistas import (caja, clientes, configuracion, inicio,  # noqa: E402
                    prestamos, recibos)  # noqa: E402

if "paleta" in st.query_params:  # enlaces viejos con ?paleta=…: se ignora y se limpia la dirección
    del st.query_params["paleta"]
estilos.aplicar()

# La página puente (icono instalado) muestra la app en un marco más alto que la ventana para esconder la franja de Streamlit Cloud
# («Built with Streamlit» / «Fullscreen»). Con marco=1 se deja ese mismo espacio libre abajo para que ningún botón quede tapado.
if st.query_params.get("marco") == "1":
    st.session_state["_marco"] = True
if st.session_state.get("_marco"):
    st.markdown("""<style>
[data-testid="stMain"] .block-container, [data-testid="stMainBlockContainer"] { padding-bottom: 96px !important; }
[data-testid="stSidebarContent"] { padding-bottom: 96px !important; }
html body .stApp [class*="st-key-barra_movil"] { bottom: 34px !important; }
</style>""", unsafe_allow_html=True)

_BOTON_JS = r"""<script>(function(){try{var w=window.parent,d=w.document;if(w.__m3kBtn)return;w.__m3kBtn=1;
var SEL='.st-key-cobro_registrar button,.st-key-np_confirmar button,[data-testid="stFormSubmitButton"] button',act=null,tim=null;
function marca(){var e=d.querySelector('.m3k-ok');if(!e)return{n:'',t:''};var x=e.textContent,i=x.indexOf('|');return{n:x.slice(0,i),t:x.slice(i+1)};}
function limpia(b){b.classList.remove('m3k-carga','m3k-exito');}
function flota(txt){var o=d.createElement('div');o.className='m3k-ok-flota';var c=d.createElement('b');c.textContent='\u2713';var s=d.createElement('span');s.textContent=txt||'Listo';
o.appendChild(c);o.appendChild(s);d.body.appendChild(o);setTimeout(function(){o.remove();},2700);}
function espera(ms){clearTimeout(tim);tim=setTimeout(revisa,ms||250);}
function revisa(){if(!act)return;var falta=700-(Date.now()-act.t);if(falta>0){espera(falta);return;}
if(d.querySelector('[data-testid="stStatusWidget"]')&&Date.now()-act.t<20000){espera(200);return;}
var a=act;act=null;var m=marca();
if(m.n&&m.n!==a.n0){if(a.b.isConnected){a.b.classList.remove('m3k-carga');a.b.classList.add('m3k-exito');setTimeout(function(){limpia(a.b);},1700);}else{flota(m.t);}}
else{limpia(a.b);}}
d.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest(SEL);if(!b||b.disabled)return;
if(act&&act.b!==b)limpia(act.b);act={b:b,t:Date.now(),n0:marca().n};b.classList.add('m3k-carga');espera(900);},true);
new w.MutationObserver(function(){if(act)espera(250);}).observe(d.body,{childList:true,subtree:true});}catch(x){}})();</script>"""

_BARRA_JS = r"""<script>(function(){try{var w=window.parent,d=w.document;if(w.__m3kBarra)return;w.__m3kBarra=1;
function seg(u){var p=new URL(u,w.location.href).pathname.replace(/\/+$/,'');p=p.substring(p.lastIndexOf('/')+1);return p||'inicio';}
function f(){var b=d.querySelector('[class*="st-key-barra_movil"]');if(!b)return;var ya=seg(w.location.href),as=b.querySelectorAll('a[data-testid="stPageLink-NavLink"]'),idx=as.length;
as.forEach(function(a,i){var on=seg(a.href)===ya;a.setAttribute('data-activo',on?'1':'0');if(on)idx=i;});b.style.setProperty('--i',idx);}
setInterval(f,400);f();}catch(x){}})();</script>"""


_CONTEO_JS = r"""<script>(function(){try{var w=window.parent,d=w.document;if(w.__m3kConteo)return;w.__m3kConteo=1;
if(w.matchMedia('(prefers-reduced-motion: reduce)').matches)return;
var RE=/^S\/\s?([\d,]+)(\.\d+)?$/,pend=null;
function anima(el){if(el.dataset.m3kc)return;var tx=el.textContent.trim(),m=RE.exec(tx);if(!m)return;
var dec=m[2]?m[2].length-1:0,fin=parseFloat(m[1].replace(/,/g,'')+(m[2]||''));el.dataset.m3kc='1';if(!(fin>0))return;
var t0=performance.now();(function f(n){var p=Math.min((n-t0)/900,1),v=fin*(1-Math.pow(1-p,3));
el.textContent='S/ '+v.toLocaleString('en-US',{minimumFractionDigits:dec,maximumFractionDigits:dec});if(p<1)w.requestAnimationFrame(f);else el.textContent=tx;})(t0);}
function barre(){pend=null;d.querySelectorAll('.m3k-kpi .v').forEach(anima);}
new w.MutationObserver(function(){if(!pend)pend=w.requestAnimationFrame(barre);}).observe(d.body,{childList:true,subtree:true});barre();}catch(x){}})();</script>"""

_LUZ_JS = r"""<script>(function(){try{var w=window.parent,d=w.document;
if(w.__m3kLuz||!w.matchMedia('(hover: hover)').matches||w.matchMedia('(prefers-reduced-motion: reduce)').matches)return;w.__m3kLuz=1;
d.addEventListener('pointermove',function(e){d.documentElement.style.setProperty('--gx',e.clientX+'px');d.documentElement.style.setProperty('--gy',e.clientY+'px');},{passive:true});
var sel='.m3k-hero,[class*="st-key-tarj_"],.m3k-kpi,.m3k-panel',pend=null;
d.addEventListener('pointermove',function(e){if(pend)return;pend=w.requestAnimationFrame(function(){pend=null;
var el=e.target&&e.target.closest?e.target.closest(sel):null;if(!el)return;var r=el.getBoundingClientRect();
el.style.setProperty('--mx',(e.clientX-r.left)+'px');el.style.setProperty('--my',(e.clientY-r.top)+'px');});},{passive:true});}catch(x){}})();</script>"""


# Streamlit declara la página en inglés (lang="en") y el navegador ofrece «¿Traducir página de inglés?». Se corrige en la página
# que contiene la app y, si existe, en la que la envuelve (Streamlit Cloud).
_IDIOMA_JS = r"""<script>(function(){function es(w){try{var h=w.document.documentElement;if(h.lang!=='es'){h.lang='es';}
if(!w.document.querySelector('meta[http-equiv="content-language"]')){var m=w.document.createElement('meta');m.httpEquiv='content-language';m.content='es';w.document.head.appendChild(m);}}catch(e){}}
es(window);es(window.parent);try{es(window.top);}catch(e){}
// Color de la barra de título de la ventana instalada: oscuro, igual que la app (Chrome/Edge usan el de la página abierta)
function tema(w){try{var d=w.document,m=d.querySelector('meta[name="theme-color"]');if(!m){m=d.createElement('meta');m.name='theme-color';d.head.appendChild(m);}m.content='#0B0B0C';}catch(e){}}
function iconos(w){try{var d=w.document,B='https://mpaifadelaguila-arch.github.io/prestamos-m3k/iconos/';
[['icon','icono-192.png','192x192'],['icon','icono-512.png','512x512'],['apple-touch-icon','apple-touch-icon.png','180x180']].forEach(function(x){
var l=d.querySelector('link[data-m3k="'+x[0]+x[2]+'"]');if(l)return;l=d.createElement('link');l.rel=x[0];l.href=B+x[1];l.sizes=x[2];l.setAttribute('data-m3k',x[0]+x[2]);d.head.appendChild(l);});}catch(e){}}
function metas(w){try{var d=w.document;[['apple-mobile-web-app-capable','yes'],['mobile-web-app-capable','yes'],['apple-mobile-web-app-title','Préstamos M3K'],['apple-mobile-web-app-status-bar-style','black']].forEach(function(x){
var m=d.querySelector('meta[name="'+x[0]+'"]');if(!m){m=d.createElement('meta');m.name=x[0];d.head.appendChild(m);}m.content=x[1];});}catch(e){}}
metas(window.parent);
iconos(window.parent);
tema(window.parent);try{tema(window.top);}catch(e){}
// Textos fijos de Streamlit que no se pueden traducir con la configuración (cuadro para subir un respaldo)
// Franja de Streamlit Cloud (avatar y botón rojo «Manage app», abajo a la derecha): viene de la página que envuelve la app. Se intenta ocultar; si el navegador no lo permite, no pasa nada.
try{var top_=window.top.document;if(!top_.getElementById('m3k-sin-nube')){var st=top_.createElement('style');st.id='m3k-sin-nube';
st.textContent='[class*="viewerBadge"],[class*="_profileContainer_"],[class*="_profilePreview_"],[class*="_terminalButton_"],[data-testid="manage-app-button"]{display:none !important;}';top_.head.appendChild(st);}}catch(e){}
var T={'Upload':'Subir archivo','Browse files':'Buscar archivos','Drag and drop file here':'Arrastra el archivo aquí','Drag and drop files here':'Arrastra los archivos aquí'};
function trad(){try{var d=window.parent.document;d.querySelectorAll('[data-testid="stFileUploaderDropzone"] *').forEach(function(e){
 e.childNodes.forEach(function(n){if(n.nodeType===3){var t=n.nodeValue.trim();if(T[t])n.nodeValue=T[t];else{var m=/^(\d+)\s*(MB|GB|KB) per file(.*)$/.exec(t);if(m)n.nodeValue='Máximo '+m[1]+' '+m[2]+' por archivo'+m[3];}}});});}catch(e){}}
try{var w=window.parent;if(!w.__m3kTrad){w.__m3kTrad=1;new w.MutationObserver(function(){trad();}).observe(w.document.body,{childList:true,subtree:true});}}catch(e){}trad();})();</script>"""


def _clave_configurada() -> str | None:
    try:
        return st.secrets.get("app_password")
    except Exception:
        return None


def acceso() -> bool:
    """Puerta de entrada: esta app guarda DNI, teléfonos y deudas, no debe quedar abierta."""
    if st.session_state.get("_acceso"):
        return True
    clave = _clave_configurada()
    if not clave and os.environ.get("PRESTAMOS_SIN_CLAVE") == "1":
        return True
    estilos.ocultar_barra_lateral()
    if not clave:
        estilos.encabezado("Acceso protegido", "Falta configurar la clave de la aplicación.")
        st.error(
            "No hay clave configurada. Agrega `app_password = \"tu clave\"` en los secretos de la app "
            "(Streamlit Cloud: Settings → Secrets; en local: `.streamlit/secrets.toml`)."
        )
        return False
    estilos.acceso_cabecera()
    with st.container(key="acceso_form"):
        with st.form("acceso"):
            ingresada = st.text_input("Clave", type="password", autocomplete="current-password")
            enviar = st.form_submit_button("Entrar", type="primary", use_container_width=True)
    if enviar:
        if hmac.compare_digest(ingresada.encode(), str(clave).encode()):
            st.session_state["_acceso"] = True
            st.rerun()
        time.sleep(1)  # frena los intentos repetidos
        st.error("La clave no es correcta. Inténtalo de nuevo.")
    return False


def _avisar_listo() -> None:
    """Le avisa a la página puente (el icono instalado) que la pantalla ya está dibujada, para que quite su pantalla de carga."""
    componentes.html("<script>try{window.top.postMessage('m3k-listo','*')}catch(e){}</script>" + _BARRA_JS + _CONTEO_JS + _IDIOMA_JS, height=0)


if not acceso():
    _avisar_listo()
    st.stop()

paginas = {
    "inicio": st.Page(inicio.mostrar, title="Inicio", icon=":material/home:", url_path="inicio", default=True),
    "prestamos": st.Page(prestamos.mostrar, title="Préstamos", icon=":material/request_quote:", url_path="prestamos"),
    "clientes": st.Page(clientes.mostrar, title="Clientes", icon=":material/group:", url_path="clientes"),
    "caja": st.Page(caja.mostrar, title="Caja", icon=":material/account_balance_wallet:", url_path="caja"),
    "recibos": st.Page(recibos.mostrar, title="Recibos", icon=":material/receipt_long:", url_path="recibos"),
    "config": st.Page(configuracion.mostrar, title="Configuración", icon=":material/settings:", url_path="configuracion"),
}
st.session_state["_paginas"] = paginas  # las vistas lo usan para saltar de una a otra

_logo = Path(__file__).parent / "assets" / "logo_m3k.png"
if _logo.exists() and hasattr(st, "logo"):
    st.logo(str(_logo), size="large")

navegacion = st.navigation({
    "Operación": [paginas[k] for k in ("inicio", "prestamos", "clientes")],
    "Control": [paginas[k] for k in ("caja", "recibos")],
    "Aplicación": [paginas["config"]],
})

db = datos.cargar()
with st.sidebar:
    estilos.tarjeta_caja(calc.resumen_caja(db)["liquidez"], drive_json.configurado())
    if st.button("Cerrar sesión", icon=":material/logout:"):
        st.session_state.clear()
        st.rerun()
    componentes.html(_LUZ_JS + _BOTON_JS, height=0)

estilos.barra_movil(paginas)
estilos.mensaje_pendiente()
if st.session_state.get("_error_respaldo"):
    st.warning("El último cambio se guardó aquí pero no se pudo respaldar en Google Drive. "
               f"Detalle: {st.session_state['_error_respaldo']}")
navegacion.run()
_avisar_listo()
