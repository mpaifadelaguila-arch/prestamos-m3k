"""Estilos y piezas de interfaz: aspecto de software contable (fondo negro verdoso con acento lima, tablas densas tipo libro).

Criterios aplicados, tomados de las Web Interface Guidelines de Vercel:
- foco visible en todo lo que se puede pulsar y áreas táctiles de al menos 44 px;
- números tabulares alineados a la derecha para que las columnas de importes se lean en vertical;
- el estado nunca va solo en color: siempre lleva texto (pastillas «Vencido», «Cuadra»);
- estados vacíos con una salida (qué hacer a continuación) y sin callejones sin salida;
- importes y fechas con formato local (S/ 1,234.50 · 15/11/2026);
- respeto a prefers-reduced-motion y sin bloquear el zoom.
"""

from __future__ import annotations

import html
from datetime import date, datetime

import streamlit as st

import calculos as calc

# Paleta oscura: negro verdoso con lima como acento; los estados usan tonos claros que se leen sobre fondo oscuro.
PAGINA, FONDO, PAPEL, BORDE = "#0B0B0C", "#161617", "#1A1A1C", "#2A2A2D"
TEXTO, TEXTO_SUAVE, ACENTO, CABECERA_TABLA = "#F4F4F2", "#9A9AA0", "#B8F53A", "#1A1A1C"
SOBRE_ACENTO = "#0A1A05"  # texto sobre fondos lima
TONOS = {"ok": "#7EDC6A", "aviso": "#F2B84B", "malo": "#FF7A6B", "info": "#6CC4E8", "neutro": "#9A9AA0"}


class Raw(str):
    """Texto que ya es HTML seguro (el resto se escapa)."""


def esc(valor) -> str:
    return valor if isinstance(valor, Raw) else html.escape(str(valor))


def soles(importe: float, signo: bool = False) -> str:
    texto = f"S/ {abs(importe):,.2f}"
    if importe < 0:
        return f"−{texto}"
    return f"+{texto}" if signo and importe > 0 else texto


def monto(importe: float) -> str:
    """Importe sin símbolo para columnas contables; el cero se muestra como guion."""
    return "–" if abs(importe) < 0.005 else (f"({abs(importe):,.2f})" if importe < 0 else f"{importe:,.2f}")


def fecha_txt(valor) -> str:
    return calc.fecha(valor).strftime("%d/%m/%Y")


DIAS_CORTOS = ("Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom")


def fecha_dia(valor) -> str:
    """Fecha con el día de la semana: «Sáb 21/11/2026»."""
    d = calc.fecha(valor)
    return f"{DIAS_CORTOS[d.weekday()]} {d.strftime('%d/%m/%Y')}"


def pct(valor: float, decimales: int = 1) -> str:
    return f"{valor * 100:,.{decimales}f} %"


def _banner_uri(nombre: str = "banner_billetes.jpg") -> str:
    """Foto del encabezado ya difuminada; si falta el archivo, el encabezado queda sin imagen."""
    import base64
    from pathlib import Path
    try:
        datos = base64.b64encode((Path(__file__).parent / "assets" / nombre).read_bytes()).decode()
    except OSError:
        return "none"
    return f"url(data:image/jpeg;base64,{datos})"


_BANNER = _banner_uri()
_BANNER_CONT = _banner_uri("banner_contabilidad.jpg")
_BANNER_CTRL = _banner_uri("banner_control.jpg")
_BANNER_APP = _banner_uri("banner_aplicacion.jpg")
def _logo_uri(nombre: str) -> str:
    """Logo (PNG pequeño) incrustado como imagen de fondo CSS; si falta el archivo no se muestra nada."""
    import base64
    from pathlib import Path
    try:
        datos = base64.b64encode((Path(__file__).parent / "assets" / "logos" / f"{nombre}.png").read_bytes()).decode()
    except OSError:
        return "none"
    return f"url(data:image/png;base64,{datos})"


_FOTOS: dict[str, str] = {}


def foto_src(nombre: str) -> str:
    """Foto de assets/fotos lista para <img src> (incrustada); cadena vacía si falta el archivo."""
    if nombre not in _FOTOS:
        import base64
        from pathlib import Path
        tipo = "jpeg" if nombre.endswith(".jpg") else "webp"
        try:
            datos = base64.b64encode((Path(__file__).parent / "assets" / "fotos" / nombre).read_bytes()).decode()
            _FOTOS[nombre] = f"data:image/{tipo};base64,{datos}"
        except OSError:
            _FOTOS[nombre] = ""
    return _FOTOS[nombre]


_LOGO_YAPE, _LOGO_PLIN, _LOGO_WA =_logo_uri("yape"), _logo_uri("plin"), _logo_uri("whatsapp")
SECCIONES_CONTABILIDAD = {"Resultados"}
SECCIONES_CONTROL = {"Caja", "Recibos"}
SECCIONES_APLICACION = {"Configuración"}


CSS = f"""
<style>
:root {{ --fondo:{FONDO}; --papel:{PAPEL}; --borde:{BORDE}; --texto:{TEXTO}; --suave:{TEXTO_SUAVE}; --acento:{ACENTO};
  --ok:{TONOS['ok']}; --aviso:{TONOS['aviso']}; --malo:{TONOS['malo']}; --info:{TONOS['info']}; }}
.block-container {{ padding-top: 3.6rem; padding-left: 2.2rem; padding-right: 2.2rem; max-width: 1760px; }}
html {{ scroll-behavior: smooth; }}
.num {{ font-variant-numeric: tabular-nums; }}

/* Cabecera de página */
.m3k-cab {{ border-bottom: 2px solid var(--acento); padding-bottom:.55rem; margin: 0 0 1rem; display:flex;
  justify-content:space-between; align-items:flex-end; gap:1rem; flex-wrap:wrap; }}
.m3k-cab .marca {{ font-size:.72rem; letter-spacing:.12em; text-transform:uppercase; color:var(--acento); font-weight:700; }}
.m3k-cab h1 {{ font-size:1.5rem; line-height:1.25; margin:0; padding:0; text-wrap:balance; }}
.m3k-cab p {{ margin:.15rem 0 0; color:var(--suave); font-size:.9rem; }}

/* Indicadores: tarjetas planas con filete de color */
.m3k-kpis {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:.7rem; margin:.3rem 0 1.1rem; }}
.m3k-kpi {{ background:var(--fondo); border:1px solid var(--borde); border-left:4px solid var(--tono, var(--borde));
  border-radius:6px; padding:.7rem .9rem; }}
.m3k-kpi .e {{ color:var(--suave); font-size:.76rem; letter-spacing:.03em; text-transform:uppercase; }}
.m3k-kpi .v {{ font-size:1.5rem; font-weight:700; margin:.1rem 0; font-variant-numeric:tabular-nums; overflow-wrap:anywhere; }}
.m3k-kpi .nota {{ color:var(--suave); font-size:.78rem; }}
.m3k-kpi.heroe {{ box-shadow:0 0 28px rgba(184,245,58,.10); background:var(--papel); }}

/* Pastillas de estado (siempre con texto) */
.m3k-chip {{ display:inline-block; padding:.08rem .55rem; border-radius:4px; font-size:.74rem; font-weight:600; white-space:nowrap;
  color:var(--c); background:color-mix(in srgb, var(--c) 16%, #161617); border:1px solid color-mix(in srgb, var(--c) 40%, #161617); }}

/* Tablas tipo libro */
.m3k-scroll {{ overflow-x:auto; border:1px solid var(--borde); border-radius:6px; margin:.3rem 0 1rem; max-height:70vh; }}
.m3k-tabla {{ width:100%; border-collapse:collapse; font-size:.84rem; }}
.m3k-tabla th {{ text-align:left; background:{CABECERA_TABLA}; color:var(--suave); font-weight:600; font-size:.72rem;
  letter-spacing:.04em; text-transform:uppercase; padding:.45rem .65rem; white-space:nowrap; position:sticky; top:0; z-index:1;
  border-bottom:1px solid var(--borde); }}
.m3k-tabla td {{ padding:.38rem .65rem; border-top:1px solid #2A2A2D; vertical-align:middle; }}
.m3k-tabla tbody tr:nth-child(even) td {{ background:#121213; }}
.m3k-tabla td.n, .m3k-tabla th.n {{ text-align:right; font-variant-numeric:tabular-nums; white-space:nowrap; }}
.m3k-tabla tr.cab td {{ background:var(--papel) !important; font-weight:600; border-top:1px solid var(--borde); }}
.m3k-tabla tr.sub td {{ font-weight:600; background:var(--papel) !important; }}
.m3k-tabla td.sangria {{ padding-left:1.6rem; color:var(--texto); }}
.m3k-tabla td.nw, .m3k-tabla th.nw {{ white-space:nowrap; }}
.m3k-tabla tr.cab td {{ border-top:2px solid var(--borde); }}
.m3k-tabla tfoot td {{ font-weight:700; background:{CABECERA_TABLA}; border-top:2px solid var(--borde); padding:.45rem .65rem;
  font-variant-numeric:tabular-nums; }}
.m3k-tabla tfoot td.n {{ text-align:right; }}
.m3k-tabla tbody tr:hover td {{ background:#242426; }}
.m3k-barra {{ height:6px; background:#2A2A2D; border-radius:99px; min-width:70px; overflow:hidden; }}
.m3k-barra i {{ display:block; height:100%; background:var(--ok); border-radius:99px; }}

/* Fila de cobranza y estados vacíos */
.m3k-fila {{ background:var(--fondo); border:1px solid var(--borde); border-left:4px solid var(--tono, var(--borde));
  border-radius:6px; padding:.6rem .85rem; display:flex; justify-content:space-between; gap:1rem; align-items:center; }}
.m3k-fila b {{ display:block; }} .m3k-fila small {{ color:var(--suave); }}
.m3k-vacio {{ border:1px dashed var(--borde); border-radius:8px; padding:1.3rem; text-align:center; color:var(--suave); background:var(--papel); }}
.m3k-vacio b {{ color:var(--texto); display:block; margin-bottom:.25rem; }}
.m3k-verif {{ display:flex; justify-content:space-between; gap:1rem; padding:.45rem .1rem; border-bottom:1px solid #2A2A2D; font-size:.9rem; }}

/* Recibo imprimible */
.m3k-recibo {{ background:#F4F4F2; color:#0A1A05; border:1px solid #B8F53A; border-radius:8px; padding:1.3rem 1.5rem; max-width:520px;
  margin:.5rem 0 1rem; font-variant-numeric:tabular-nums; }}
.m3k-recibo h3 {{ margin:0 0 .2rem; color:#0A1A05; }} .m3k-recibo hr {{ border:0; border-top:1px dashed #9A9AA0; margin:.8rem 0; }}
.m3k-recibo .f {{ display:flex; justify-content:space-between; gap:1rem; padding:.18rem 0; }}
.m3k-recibo .t {{ font-size:1.2rem; font-weight:700; }} .m3k-recibo .anul {{ color:#B3261E; font-weight:700; }}

/* Controles: objetivos táctiles de 44 px, foco visible y sin retraso de doble toque */
.stButton button, .stDownloadButton button, .stFormSubmitButton button {{ min-height:44px; touch-action:manipulation; font-weight:600; }}
.stTextInput input, .stNumberInput input, .stDateInput input, .stTextArea textarea {{ min-height:44px; }}
div[data-baseweb="select"] > div {{ min-height:44px; }}
button:focus-visible, input:focus-visible, textarea:focus-visible, [role="tab"]:focus-visible, a:focus-visible,
[role="region"]:focus-visible, [data-baseweb="select"]:focus-within {{ outline:2px solid var(--acento) !important; outline-offset:2px; }}
[role="tab"] {{ min-height:44px; }}
@media (max-width: 640px) {{
  .block-container {{ padding-left:.9rem; padding-right:.9rem; }}
  .m3k-cab h1 {{ font-size:1.25rem; }} .m3k-kpi .v {{ font-size:1.3rem; }}
  .m3k-fila {{ flex-direction:column; align-items:flex-start; }}
}}
.m3k-login::after {{ content:''; position:absolute; left:50%; top:-10px; width:190px; height:190px; border-radius:50%; pointer-events:none; z-index:3;
  background:conic-gradient(from 0deg, transparent 0 55%, rgba(255,214,90,.0) 58%, rgba(255,214,90,.95) 100%);
  -webkit-mask:radial-gradient(circle closest-side, transparent 91%, #000 92%, #000 98%, transparent 100%);
  mask:radial-gradient(circle closest-side, transparent 91%, #000 92%, #000 98%, transparent 100%);
  animation:m3k-orbita 5s linear 1.2s infinite both; }}
@keyframes m3k-fundido {{ from {{ opacity:0; }} }}
@media (prefers-reduced-motion: reduce) {{ * {{ animation:none !important; transition:none !important; scroll-behavior:auto !important; }}
  .block-container, .m3k-kpi, .m3k-hero, .m3k-cred, .m3k-panel, .m3k-fila {{ animation:m3k-fundido .2s ease both !important; }} }}

/* Gráficos del inicio y animaciones (se apagan con «reducir movimiento», más abajo) */
@keyframes m3k-subir {{ from {{ opacity:0; transform:translateY(10px); }} to {{ opacity:1; transform:none; }} }}
@keyframes m3k-alto {{ from {{ transform:scaleY(0); }} to {{ transform:scaleY(1); }} }}
@keyframes m3k-ancho {{ from {{ transform:scaleX(0); }} to {{ transform:scaleX(1); }} }}
@keyframes m3k-aro {{ from {{ stroke-dasharray:0 var(--c); }} }}
@keyframes m3k-revela {{ from {{ clip-path:inset(0 100% 0 0); }} to {{ clip-path:inset(0 0 0 0); }} }}
.m3k-kpi {{ animation:m3k-subir .2s cubic-bezier(.23,1,.32,1) both; transition:transform .2s ease, box-shadow .2s ease; }}
.m3k-kpi:nth-child(2) {{ animation-delay:.07s; }} .m3k-kpi:nth-child(3) {{ animation-delay:.14s; }} .m3k-kpi:nth-child(4) {{ animation-delay:.21s; }}
.m3k-kpi:hover {{ transform:translateY(-2px); box-shadow:0 6px 16px rgba(0,0,0,.45); }}
.m3k-fila {{ animation:m3k-subir .2s cubic-bezier(.23,1,.32,1) both; transition:box-shadow .2s ease; }} .m3k-fila:hover {{ box-shadow:0 3px 10px rgba(0,0,0,.4); }}
.m3k-panel {{ background:var(--fondo); border:1px solid var(--borde); border-radius:8px; padding:.85rem 1rem; margin:.2rem 0 1rem;
  animation:m3k-subir .2s cubic-bezier(.23,1,.32,1) both; }}
.m3k-panel .t {{ font-size:.78rem; letter-spacing:.04em; text-transform:uppercase; color:var(--suave); font-weight:600; margin-bottom:.7rem; }}
.m3k-panel .pie {{ color:var(--suave); font-size:.78rem; margin-top:.55rem; }}
.m3k-avance .cab {{ display:flex; justify-content:space-between; align-items:baseline; gap:1rem; margin-bottom:.45rem; flex-wrap:wrap; }}
.m3k-avance strong {{ font-size:1.4rem; color:var(--ok); }}
.m3k-avance .pista {{ height:12px; background:#2A2A2D; border-radius:99px; overflow:hidden; }}
.m3k-avance .pista i {{ display:block; height:100%; background:linear-gradient(90deg,#4FA84A,var(--ok)); border-radius:99px; transform-origin:left;
  animation:m3k-ancho .45s cubic-bezier(.23,1,.32,1) both; }}
.m3k-dias {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(125px,1fr)); gap:.6rem; }}
.m3k-dia {{ border:1px solid var(--borde); border-radius:8px; padding:.6rem .75rem; background:var(--fondo); animation:m3k-subir .2s cubic-bezier(.23,1,.32,1) both;
  transition:transform .2s ease, box-shadow .2s ease; }}
.m3k-dia:hover {{ transform:translateY(-2px); box-shadow:0 5px 14px rgba(0,0,0,.4); }}
.m3k-dia.hoy {{ border-color:var(--acento); background:#1F1F21; }} .m3k-dia.vacio {{ opacity:.6; }}
.m3k-dia .d {{ font-size:.74rem; text-transform:uppercase; letter-spacing:.03em; color:var(--suave); }}
.m3k-dia .m {{ font-size:1.12rem; font-weight:700; margin:.1rem 0; }} .m3k-dia .n {{ font-size:.76rem; color:var(--suave); }}
.m3k-dia .qs {{ margin-top:.35rem; border-top:1px dashed var(--borde); padding-top:.3rem; }}
.m3k-dia .q {{ display:flex; justify-content:space-between; gap:.4rem; font-size:.76rem; color:#D4D4D8; line-height:1.5; }}
.m3k-dia .q span {{ overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }} .m3k-dia .q b {{ color:var(--texto); font-weight:600; white-space:nowrap; flex:none; }}
.m3k-dia .nivel {{ height:4px; background:#2A2A2D; border-radius:99px; margin-top:.5rem; overflow:hidden; }}
.m3k-dia .nivel i {{ display:block; height:100%; background:var(--info); border-radius:99px; transform-origin:left; animation:m3k-ancho .4s cubic-bezier(.23,1,.32,1) both; }}
.m3k-sem {{ display:grid; grid-template-columns:repeat(6,1fr); gap:.5rem; align-items:start; }}
.m3k-sem .c {{ display:flex; flex-direction:column; align-items:center; gap:.25rem; min-width:0; }}
.m3k-sem .barras {{ height:120px; width:100%; display:flex; align-items:flex-end; justify-content:center; gap:3px; border-bottom:1px solid var(--borde); }}
.m3k-sem .barras i {{ display:block; width:36%; max-width:34px; border-radius:3px 3px 0 0; transform-origin:bottom; animation:m3k-alto .4s cubic-bezier(.23,1,.32,1) both;
  transition:filter .2s ease; }}
.m3k-sem .c:hover .barras i {{ filter:brightness(.92); }}
.m3k-sem i.esp, .leyenda i.esp {{ background:#4A4A4F; }} .m3k-sem i.cob, .leyenda i.cob {{ background:var(--ok); }}
.m3k-sem .rot {{ font-size:.72rem; color:var(--suave); white-space:nowrap; }} .m3k-sem .act .rot {{ color:var(--texto); font-weight:700; }}
.m3k-sem .val {{ font-size:.7rem; color:var(--suave); white-space:nowrap; }}
.leyenda {{ display:flex; gap:1rem; margin-top:.6rem; font-size:.76rem; color:var(--suave); }}
.leyenda i {{ display:inline-block; width:10px; height:10px; border-radius:2px; margin-right:.35rem; vertical-align:-1px; }}
.m3k-dona {{ display:flex; align-items:center; gap:1.1rem; flex-wrap:wrap; }}
.m3k-dona svg {{ flex:none; }} .m3k-dona .dc {{ font-size:13px; font-weight:700; fill:var(--texto); }} .m3k-dona .ds {{ font-size:8px; fill:var(--suave); }}
.m3k-dona .seg {{ animation:m3k-aro .5s cubic-bezier(.23,1,.32,1) both; }}
.m3k-dona ul {{ list-style:none; margin:0; padding:0; flex:1; min-width:170px; max-width:380px; }}
.m3k-dona li {{ display:grid; grid-template-columns:12px 1fr auto 38px; gap:.5rem; align-items:center; padding:.3rem 0; border-bottom:1px solid #2A2A2D; font-size:.85rem; }}
.m3k-dona li:last-child {{ border-bottom:0; }} .m3k-dona li i {{ width:10px; height:10px; border-radius:50%; }}
.m3k-dona li em {{ font-style:normal; color:var(--suave); text-align:right; font-size:.78rem; }}
.m3k-panel svg.lin {{ width:100%; height:150px; display:block; }} .m3k-panel .revela {{ animation:m3k-revela .6s cubic-bezier(.23,1,.32,1) both; }}
.extremos {{ display:flex; justify-content:space-between; align-items:flex-start; gap:.5rem; font-size:.76rem; color:var(--suave); margin-top:.35rem; flex-wrap:wrap; }}
.extremos b {{ display:block; color:var(--texto); font-size:.9rem; }} .extremos .der {{ text-align:right; }} .extremos .mm {{ align-self:center; }}

.m3k-sem.una .barras {{ height:140px; }}
.m3k-sem.una .col {{ width:70%; max-width:46px; display:flex; flex-direction:column; align-items:center; }}
.m3k-sem.una .col i {{ width:100%; max-width:none; flex:1; border-radius:3px 3px 0 0; }}
.m3k-sem.una .col .val {{ font-weight:600; color:var(--texto); font-size:.74rem; white-space:nowrap; line-height:1.5; animation:m3k-subir .25s cubic-bezier(.23,1,.32,1) both; }}
.m3k-reparto .barra {{ display:flex; height:22px; border-radius:99px; overflow:hidden; background:#2A2A2D; animation:m3k-revela .45s cubic-bezier(.23,1,.32,1) both; }}
.m3k-reparto .barra i {{ display:block; height:100%; }}
.m3k-reparto ul {{ list-style:none; margin:.7rem 0 0; padding:0; display:grid; grid-template-columns:repeat(auto-fit,minmax(230px,1fr)); gap:.2rem 1.5rem; }}
.m3k-reparto li {{ display:grid; grid-template-columns:12px 1fr auto 38px; gap:.5rem; align-items:center; padding:.3rem 0; font-size:.88rem; border-bottom:1px solid #2A2A2D; }}
.m3k-reparto li i {{ width:10px; height:10px; border-radius:50%; }} .m3k-reparto li em {{ font-style:normal; color:var(--suave); text-align:right; font-size:.78rem; }}

.m3k-cascada .fila {{ display:grid; grid-template-columns:minmax(120px,190px) 1fr auto; gap:.8rem; align-items:center; padding:.38rem 0; border-bottom:1px solid #2A2A2D; font-size:.9rem; }}
.m3k-cascada .fila:last-child {{ border-bottom:0; }} .m3k-cascada .fila.total {{ border-top:2px solid var(--borde); margin-top:.2rem; font-weight:700; }}
.m3k-cascada .pista {{ height:12px; background:#252527; border-radius:99px; overflow:hidden; }}
.m3k-cascada .pista i {{ display:block; height:100%; border-radius:99px; transform-origin:left; animation:m3k-ancho .45s cubic-bezier(.23,1,.32,1) both; }}
.m3k-cascada b {{ text-align:right; min-width:92px; }}
@media (max-width: 640px) {{ .m3k-cascada .fila {{ grid-template-columns:1fr auto; }} .m3k-cascada .pista {{ grid-column:1 / -1; grid-row:2; }} }}

[data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stVerticalBlock"] [data-testid="stHorizontalBlock"]) {{ border-color:var(--borde) !important; background:var(--fondo); border-radius:8px; }}

.m3k-dias.cuotas {{ grid-template-columns:repeat(auto-fill,minmax(118px,1fr)); gap:.5rem; }}
.m3k-dias.cuotas .m3k-dia {{ padding:.5rem .65rem; }} .m3k-dias.cuotas .m {{ font-size:1rem; }}
[class*="st-key-ficha_"] {{ position:relative; background:#161617; border:1px solid #2A2A2D; border-radius:22px; padding:0 0 1rem; overflow:hidden; gap:0 !important; margin-bottom:1rem; }}
[class*="st-key-ficha_"] > div {{ padding-left:0; }}
.f-notch {{ position:absolute; top:-1px; right:-1px; z-index:2; padding:9px 10px 11px 12px; background:#0B0B0C; border-bottom-left-radius:22px; box-shadow:-1px 1px 0 #2A2A2D; }}
.f-notch::before {{ content:''; position:absolute; top:1px; left:-22px; width:22px; height:22px; background:radial-gradient(circle at 0 100%, transparent 21.5px, #0B0B0C 22px); }}
.f-notch .f-pill, .f-notch .f-pill * {{ color:#0A1A05 !important; }}
.f-notch .f-pill {{ display:block; font-size:.78rem; font-weight:700; line-height:1.2; padding:6px 16px; border-radius:99px; background:#B8F53A; }}
.f-notch .f-pill.mal, .f-notch .f-pill.mal * {{ color:#3A1408 !important; }} .f-notch .f-pill.mal {{ background:#F0997B; }}
.f-notch .f-pill.off, .f-notch .f-pill.off * {{ color:#E4E4E8 !important; }} .f-notch .f-pill.off {{ background:#2A2A2D; }}
.f-cab {{ display:flex; align-items:center; gap:.65rem; padding:.9rem 1.1rem .8rem; color:var(--texto); font-weight:600; font-size:.85rem; }}
.f-cab .av {{ width:36px; height:36px; border-radius:50%; background:#B8F53A; color:#0A1A05; font-weight:700; font-size:.8rem; display:flex; align-items:center; justify-content:center; }}
.f-panel {{ margin:.2rem .8rem 0; background:#0F0F10; border:1px solid #2A2A2D; border-radius:16px; padding:.8rem 1rem; display:flex; flex-direction:column; gap:.7rem; }}
.f-est {{ display:flex; justify-content:space-between; align-items:center; color:var(--texto); font-size:.7rem; letter-spacing:.06em; }}
.f-est .ic, .f-panel .ic {{ font-family:'Material Symbols Rounded'; font-style:normal; line-height:1; font-feature-settings:'liga'; -webkit-font-feature-settings:'liga'; }}
.f-est .ic {{ color:#B8F53A; font-size:20px; }}
.f-panel .it {{ display:flex; align-items:center; gap:.7rem; }}
.f-panel .it .ic {{ font-size:19px; width:34px; height:34px; border-radius:10px; background:#222224; color:#B8F53A; display:flex; align-items:center; justify-content:center; flex:none; }}
.f-panel em {{ display:block; font-style:normal; font-size:.66rem; letter-spacing:.05em; text-transform:uppercase; color:var(--suave); }}
.f-panel b {{ display:block; color:#B8F53A; font-weight:600; font-size:.95rem; }}
.f-nom {{ text-align:center; padding:1rem 1rem 1rem; }} .f-nom b {{ display:block; color:var(--texto); font-size:1.1rem; }} .f-nom small {{ color:var(--suave); }}
/* Ficha compacta: nombre en la cabecera (deja sitio a la etiqueta de estado) y datos en menos alto */
/* deja sitio a la etiqueta de estado de la esquina (Al día, Con atraso…) */
.f-cab {{ padding:.9rem 7.4rem .75rem 1rem; align-items:flex-start; }}
/* fichas de una misma fila con el mismo alto (botones alineados abajo); si una se abre para editar, las demás no se estiran */
[data-testid="stHorizontalBlock"]:has([class*="st-key-ficha_"] details[open]) {{ align-items:flex-start !important; }}
[data-testid="stHorizontalBlock"]:not(:has([class*="st-key-ficha_"] details[open])) > [data-testid="stColumn"]:has(> [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"] > [class*="st-key-ficha_"]) > [data-testid="stVerticalBlock"] {{ height:100%; }}
[data-testid="stLayoutWrapper"]:has(> [class*="st-key-ficha_"]) {{ flex:1 1 auto; display:flex; flex-direction:column; }}
[class*="st-key-ficha_"] {{ flex:1 1 auto; }}
[class*="st-key-ficha_"] > :first-child {{ flex:1 1 auto; }}
[class*="st-key-ficha_"] .stButton button {{ padding-left:.5rem; padding-right:.5rem; }}
[class*="st-key-ficha_"] .stButton button p {{ white-space:nowrap !important; }}
.f-cab .av {{ flex:none; }}
.f-tit {{ min-width:0; }} .f-tit b {{ display:block; font-size:1rem; line-height:1.25; color:var(--texto); }}
.f-tit small {{ display:block; margin-top:.15rem; color:var(--suave); font-weight:400; font-size:.78rem; }}
.f-panel {{ gap:.55rem; padding:.7rem .85rem; margin-bottom:.75rem; }}
.f-panel .it {{ gap:.55rem; min-width:0; }}
.f-panel .it > div {{ min-width:0; }}
.f-panel .it .ic {{ width:30px; height:30px; font-size:17px; border-radius:9px; }}
.f-panel b {{ font-size:.9rem; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }}
.f-par {{ display:grid; grid-template-columns:1fr 1fr; gap:.55rem; }}
[class*="st-key-ficha_"] [data-testid="stHorizontalBlock"] {{ padding:0 .8rem; margin-top:.2rem; }}
[class*="st-key-ficha_"] [data-testid="stHorizontalBlock"] button {{ border-radius:999px; }}
html body .stApp [class*="st-key-nc_"] button:not(:disabled) {{ background:#B8F53A !important; border-color:#B8F53A !important; }}
html body .stApp [class*="st-key-nc_"] button:not(:disabled), html body .stApp [class*="st-key-nc_"] button:not(:disabled) * {{ color:#0A1A05 !important; font-weight:600; }}
html body .stApp [class*="st-key-nc_"] button:not(:disabled):hover {{ background:#CBFA66 !important; }}
[class*="st-key-nc_"] button:disabled {{ background:#222224 !important; border-color:#2A2A2D !important; }}
[class*="st-key-nc_"] button:disabled, [class*="st-key-nc_"] button:disabled * {{ color:#6A6A70 !important; }}
[class*="st-key-ficha_"] [data-testid="stExpander"] {{ margin:.6rem .8rem 0; width:calc(100% - 1.6rem) !important; box-sizing:border-box; }}
html body .stApp [class*="st-key-ficha_"] [data-testid="stExpander"], html body .stApp [class*="st-key-ficha_"] [data-testid="stExpander"] details {{ background:#161617 !important; border-color:#2A2A2D !important; border-radius:14px !important; }}
html body .stApp [class*="st-key-ficha_"] [data-testid="stExpander"] summary, html body .stApp [class*="st-key-ficha_"] [data-testid="stExpander"] summary:hover, html body .stApp [class*="st-key-ficha_"] [data-testid="stExpander"] summary:focus, html body .stApp [class*="st-key-ficha_"] [data-testid="stExpander"] details[open] > summary {{ background:#161617 !important; color:#F4F4F2 !important; }}
html body .stApp [class*="st-key-ficha_"] [data-testid="stExpander"] summary *, html body .stApp [class*="st-key-ficha_"] [data-testid="stExpander"] summary:hover * {{ color:#F4F4F2 !important; fill:#F4F4F2 !important; }}
/* etiquetas de los campos con icono (formulario de cliente): icono lima, alineado con el texto */
[data-testid="stWidgetLabel"] [data-testid="stIconMaterial"] {{ color:#B8F53A !important; font-size:1.1rem !important; margin-right:.35rem; vertical-align:-.22rem; }}
[data-testid="stForm"] [data-testid="stWidgetLabel"] p {{ font-weight:600; letter-spacing:.01em; }}
[data-testid="stForm"] input::placeholder {{ color:#6B6B72 !important; }}
/* desplegables (p. ej. «Nuevo cliente»): siempre oscuros, abiertos o cerrados, con el texto legible */
html body .stApp [data-testid="stExpander"], html body .stApp [data-testid="stExpander"] details, html body .stApp [data-testid="stExpander"] details[open] {{ background:#161617 !important; border-color:#2A2A2D !important; }}
html body .stApp [data-testid="stExpander"] summary, html body .stApp [data-testid="stExpander"] summary:hover, html body .stApp [data-testid="stExpander"] summary:focus, html body .stApp [data-testid="stExpander"] summary:focus-visible, html body .stApp [data-testid="stExpander"] summary:active, html body .stApp [data-testid="stExpander"] details[open] > summary, html body .stApp [data-testid="stExpander"] details[open] > summary:hover {{ background:#161617 !important; color:#F4F4F2 !important; }}
html body .stApp [data-testid="stExpander"] summary *, html body .stApp [data-testid="stExpander"] summary:hover *, html body .stApp [data-testid="stExpander"] details[open] > summary * {{ color:#F4F4F2 !important; fill:#F4F4F2 !important; }}

.m3k-sem .val b {{ color:var(--texto); font-weight:600; }} .m3k-sem .val.f {{ color:var(--aviso); font-weight:600; }} .m3k-sem .val.ok {{ color:var(--ok); font-weight:600; }}
.m3k-aldia b {{ display:block; font-size:1.8rem; color:var(--ok); }} .m3k-aldia span {{ color:var(--suave); }} .m3k-aldia strong {{ color:var(--texto); }}

/* Selectores horizontales (st.radio) con aspecto de navegación: píldoras, la opción activa en verde.
   Si Streamlit cambia su estructura interna, estas reglas simplemente dejan de aplicarse y quedan los botones de opción normales. */
[data-testid="stRadio"] [role="radiogroup"] {{ gap:.45rem; flex-wrap:wrap; }}
[data-testid="stRadio"] label[data-baseweb="radio"] {{ background:var(--fondo); border:1px solid var(--borde); border-radius:999px; padding:.28rem .95rem; margin:0;
  cursor:pointer; transition:background .15s ease, border-color .15s ease, box-shadow .15s ease; }}
[data-testid="stRadio"] label[data-baseweb="radio"] > div:first-child:not(:has(p)) {{ display:none; }}
[data-testid="stRadio"] label[data-baseweb="radio"]:hover {{ border-color:var(--acento); background:#1F1F21; }}
[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) {{ background:var(--acento); border-color:var(--acento); box-shadow:0 2px 8px rgba(184,245,58,.25); }}
[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) p {{ color:#0A1A05 !important; font-weight:600; }}
[data-testid="stRadio"] label[data-baseweb="radio"] p {{ font-size:.9rem; margin:0; }}
/* selector principal de cada pantalla (st.container(key="nav_principal")): más grande, con una línea que lo separa del contenido */
.st-key-nav_principal {{ border-bottom:1px solid var(--borde); padding-bottom:.7rem; margin-bottom:.3rem; }}
.st-key-nav_principal [data-testid="stRadio"] label[data-baseweb="radio"] {{ padding:.5rem 1.25rem; border-radius:10px; }}
.st-key-nav_principal [data-testid="stRadio"] label[data-baseweb="radio"] p {{ font-size:1rem; }}

/* Encabezado con ícono y fondo de color por sección; tarjetas con ícono y tinte */
.m3k-cab {{ justify-content:flex-start; background:linear-gradient(100deg, color-mix(in srgb, var(--sec, var(--acento)) 16%, #161617) 0%, #161617 75%); border:1px solid var(--borde);
  border-bottom:3px solid var(--sec, var(--acento)); border-radius:12px; padding:.9rem 1.1rem; align-items:center; gap:1rem; }}
.m3k-cab .ico {{ width:54px; height:54px; border-radius:14px; background:color-mix(in srgb, var(--sec, var(--acento)) 20%, #161617); font-size:1.7rem;
  display:flex; align-items:center; justify-content:center; flex:none; box-shadow:inset 0 0 0 1px color-mix(in srgb, var(--sec, var(--acento)) 35%, #161617); }}
.m3k-cab .marca {{ color:var(--sec, var(--acento)); }}
.m3k-kpi {{ background:linear-gradient(135deg, color-mix(in srgb, var(--tono, #9A9AA0) 12%, #161617), #161617 70%); position:relative; padding-right:3.4rem; }}
.m3k-kpi.heroe {{ background:linear-gradient(135deg, color-mix(in srgb, var(--tono, #9A9AA0) 22%, #161617), #161617 80%); }}
.m3k-kpi .ic {{ position:absolute; top:.7rem; right:.7rem; width:38px; height:38px; border-radius:50%; font-size:1.2rem;
  background:color-mix(in srgb, var(--tono, #9A9AA0) 22%, #161617); display:flex; align-items:center; justify-content:center; }}
[data-testid="stSidebar"] {{ background:linear-gradient(180deg, #111112 0%, #0B0B0C 100%) !important; }}

.m3k-pagadas {{ background:#1F1F21; border:1px solid #38383C; color:#B8F53A; border-radius:8px; padding:.45rem .8rem; font-size:.85rem; margin:.2rem 0 .6rem; }}

.m3k-paso {{ display:flex; align-items:center; gap:.65rem; margin:.1rem 0 .6rem; font-size:1.15rem; }}
.m3k-paso span {{ width:30px; height:30px; border-radius:50%; background:var(--acento); color:#0A1A05; font-weight:700; font-size:.95rem;
  display:flex; align-items:center; justify-content:center; flex:none; box-shadow:0 0 0 3px rgba(184,245,58,.15); }}
.m3k-simula {{ background:linear-gradient(135deg,#1F1F21,#161617 70%); border:1px dashed #4A4A4F; border-radius:12px; padding:1.6rem 1.4rem; }}
.m3k-simula .gran {{ font-size:2.6rem; line-height:1; margin-bottom:.4rem; }}
.m3k-simula b {{ font-size:1.15rem; }} .m3k-simula p {{ color:var(--suave); margin:.4rem 0 .3rem; }} .m3k-simula ul {{ margin:0; padding-left:1.1rem; line-height:1.9; }}

/* Tema oscuro forzado: Streamlit Cloud usa la configuración de la raíz del repositorio, así que los colores base se fijan aquí
   para que esta app se vea igual en cualquier despliegue. */
:root {{ color-scheme: dark; }}
.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"], [data-testid="stMain"] {{ background-color:#0B0B0C !important; color:var(--texto) !important; }}
/* Fondo: resplandor lima en las esquinas y textura fina de puntos, como en las referencias */
[data-testid="stAppViewContainer"] {{ background-image:
  radial-gradient(ellipse 60% 45% at 100% 0%, rgba(184,245,58,.08), transparent 70%),
  radial-gradient(ellipse 50% 40% at 0% 100%, rgba(255,255,255,.03), transparent 70%),
  radial-gradient(rgba(184,245,58,.07) 1px, transparent 1px) !important;
  background-size:auto, auto, 22px 22px !important; background-attachment:fixed !important; }}
[data-testid="stHeader"] {{ background:#0B0B0C !important; }}  /* sólida: el contenido ya no se ve por detrás del logo y las flechas al desplazarse */
[data-testid="stSidebar"], [data-testid="stSidebarContent"] {{ background-image:radial-gradient(ellipse 120% 35% at 0% 0%, rgba(255,255,255,.04), transparent 70%) !important; }}
[data-testid="stSidebar"], [data-testid="stSidebarContent"], [data-testid="stSidebarNav"] {{ background:#111112 !important; border-right:1px solid var(--borde); }}
.stApp, .stApp p, .stApp li, .stApp span, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp [data-testid="stMarkdownContainer"], .stApp [data-testid="stWidgetLabel"], .stApp [data-testid="stCaptionContainer"] {{ color:var(--texto); }}
.stApp [data-testid="stCaptionContainer"], .stApp small {{ color:var(--suave) !important; }}
[data-testid="stSidebar"] a, [data-testid="stSidebar"] [data-testid="stSidebarNavLink"] span, [data-testid="stSidebarNavSeparator"] span,
[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] {{ color:#D4D4D8 !important; }}
[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] {{ background:#B8F53A !important; font-weight:700; }}
[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"], [data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] * {{ color:#0A1A05 !important; }}
[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover {{ background:#1F1F21 !important; }}
[data-testid="stSidebar"] hr {{ border-color:var(--borde) !important; }}
[data-testid="stSidebarNav"] header span, [data-testid="stSidebarNav"] [data-testid="stNavSectionHeader"], [data-testid="stSidebarNav"] ul li > div > span {{ color:var(--suave) !important; }}
.stTextInput input, .stNumberInput input, .stDateInput input, .stTextArea textarea, div[data-baseweb="select"] > div,
div[data-baseweb="input"], div[data-baseweb="base-input"], [data-testid="stNumberInputContainer"] {{ background:#161617 !important; color:var(--texto) !important; border-color:#38383C !important; }}
[data-testid="stNumberInputContainer"] button {{ background:#1F1F21 !important; color:var(--texto) !important; }}
div[data-baseweb="popover"] ul, div[data-baseweb="menu"], div[data-baseweb="popover"] li, div[data-baseweb="calendar"] {{ background:#161617 !important; color:var(--texto) !important; }}
div[data-baseweb="popover"] li:hover {{ background:#252527 !important; }}
::placeholder {{ color:#77777C !important; opacity:1; }}
.stButton button, .stDownloadButton button, .stFormSubmitButton button {{ background:#161617; color:#D4D4D8; border:1px solid #38383C; }}
.stButton button p, .stButton button span, .stDownloadButton button p, .stFormSubmitButton button p {{ color:inherit !important; }}
button[data-testid^="stBaseButton-secondary"], [data-testid="stFormSubmitButton"] button, [data-testid="stDownloadButton"] button {{ background:#161617 !important; color:#D4D4D8 !important; border:1px solid #38383C !important; }}
button[data-testid^="stBaseButton-secondary"] *, [data-testid="stFormSubmitButton"] button *, [data-testid="stDownloadButton"] button * {{ color:#D4D4D8 !important; }}
button[data-testid^="stBaseButton-secondary"]:hover, [data-testid="stFormSubmitButton"] button:hover, [data-testid="stDownloadButton"] button:hover {{ border-color:var(--acento) !important; background:#1F1F21 !important; }}
.stButton button[kind="primary"], button[data-testid="stBaseButton-primary"], .stFormSubmitButton button[kind="primary"],
[data-testid="stFormSubmitButton"] button[kind="primaryFormSubmit"], [data-testid="stFormSubmitButton"] button[data-testid="stBaseButton-primaryFormSubmit"] {{
  background:#B8F53A !important; border-color:#B8F53A !important; color:#0A1A05 !important; font-weight:700; }}
.stButton button[kind="primary"] *, button[data-testid="stBaseButton-primary"] *, .stFormSubmitButton button[kind="primary"] *,
[data-testid="stFormSubmitButton"] button[kind="primaryFormSubmit"] *, [data-testid="stFormSubmitButton"] button[data-testid="stBaseButton-primaryFormSubmit"] * {{ color:#0A1A05 !important; }}
.stButton button[kind="primary"]:hover, button[data-testid="stBaseButton-primary"]:hover, [data-testid="stFormSubmitButton"] button[kind="primaryFormSubmit"]:hover {{ background:#D9FB8C !important; border-color:#D9FB8C !important; }}
.stButton button:disabled {{ opacity:.45; }}
[data-testid="stExpander"] {{ background:#161617; border:1px solid var(--borde); }}
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary * {{ color:var(--texto) !important; }}
[data-baseweb="tab-list"] button, [data-baseweb="tab-list"] button * {{ color:var(--suave) !important; }}
[data-baseweb="tab-list"] button[aria-selected="true"], [data-baseweb="tab-list"] button[aria-selected="true"] * {{ color:var(--acento) !important; font-weight:700; }}
[data-testid="stRadio"] label, [data-testid="stRadio"] label * {{ color:var(--texto) !important; }}
[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked), [data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) * {{ color:#0A1A05 !important; }}
[data-testid="stForm"] {{ border:1px solid var(--borde); background:var(--fondo); }}
[data-testid="stAlert"] {{ border:1px solid #38383C; background:#1A1A1C !important; }}
[data-testid="stAlert"], [data-testid="stAlert"] * {{ color:var(--texto) !important; }}
[data-testid="stVerticalBlockBorderWrapper"] {{ border-color:var(--borde) !important; }}
hr {{ border-color:var(--borde) !important; }}
code {{ background:#252527 !important; color:#D9FB8C !important; }}

.stApp .m3k-recibo, .stApp .m3k-recibo * {{ color:#0A1A05; }} .stApp .m3k-recibo .anul {{ color:#B3261E; }} .stApp .m3k-recibo .canc {{ color:#1F6B4F; font-weight:800; font-size:1.15rem; letter-spacing:.04em; border:2px solid #1F6B4F; border-radius:10px; padding:.35rem .7rem; margin:.5rem 0 .2rem; display:inline-block; }} .stApp .m3k-recibo small {{ color:#3E5A2A !important; }}

/* ---- Correcciones de visibilidad: todo control con fondo oscuro y texto claro ---- */
div[data-baseweb="select"], div[data-baseweb="select"] * {{ background-color:#161617 !important; color:#F4F4F2 !important; border-color:#38383C !important; }}
div[data-baseweb="select"] svg {{ fill:#B8F53A !important; }}
div[data-baseweb="select"] > div:hover {{ border-color:#B8F53A !important; }}
[data-testid="stDateInput"] *, [data-testid="stDateInputField"], [data-baseweb="datepicker"] * {{ background-color:#161617 !important; color:#F4F4F2 !important; border-color:#38383C !important; }}
[data-testid="stDateInput"] svg {{ fill:#B8F53A !important; }}
[data-testid="stDateInput"] input::placeholder {{ color:#9A9AA0 !important; }}
[data-baseweb="popover"], [data-baseweb="popover"] > div, [data-baseweb="popover"] ul, [data-baseweb="popover"] li, [data-baseweb="calendar"], [data-baseweb="calendar"] * {{ background-color:#161617 !important; color:#F4F4F2 !important; }}
[data-baseweb="popover"] {{ border:1px solid #38383C; border-radius:10px; }}
[data-baseweb="popover"] li:hover, [data-baseweb="popover"] li[aria-selected="true"] {{ background-color:#252527 !important; color:#B8F53A !important; }}
[data-baseweb="calendar"] [aria-selected="true"], [data-baseweb="calendar"] [aria-selected="true"] * {{ background-color:#B8F53A !important; color:#0A1A05 !important; }}
[data-testid="stFileUploaderDropzone"], [data-testid="stFileUploaderDropzone"] * {{ background-color:#161617 !important; color:#D4D4D8 !important; }}
[data-testid="stFileUploaderDropzone"] {{ border:1.5px dashed #4A4A4F !important; border-radius:12px; transition:border-color .2s ease, box-shadow .2s ease; }}
[data-testid="stFileUploaderDropzone"]:hover {{ border-color:#B8F53A !important; box-shadow:0 0 18px rgba(184,245,58,.12); }}
[data-testid="stFileUploaderDropzone"] button {{ background-color:#B8F53A !important; color:#0A1A05 !important; }}
[data-testid="stFileUploaderDropzone"] button * {{ background-color:transparent !important; color:#0A1A05 !important; }}
[data-testid="stAlert"], [data-testid="stAlertContainer"], [data-baseweb="notification"], [role="alert"] {{ background-color:#1A1A1C !important; color:#F4F4F2 !important; border:1px solid #4A4A4F !important; border-left:4px solid #B8F53A !important; border-radius:10px; }}
[data-testid="stAlert"] *, [data-baseweb="notification"] * {{ background-color:transparent !important; color:#F4F4F2 !important; }}
[data-testid="stAlert"] svg {{ fill:#B8F53A !important; }}
[data-testid="stException"], [data-testid="stNotification"] {{ background:#1A1A1C !important; }}

/* Selectores (selectbox / multiselect): se cubren todos los envoltorios posibles con más especificidad */
html body .stApp [data-testid="stSelectbox"], html body .stApp [data-testid="stSelectbox"] *, html body .stApp [data-testid="stMultiSelect"] *,
html body .stApp div:has(> [data-baseweb="select"]), html body .stApp [data-baseweb="select"], html body .stApp [data-baseweb="select"] *,
html body .stApp [data-baseweb="select"] > div, html body .stApp [data-baseweb="select"] > div > div {{ background:#161617 !important; background-color:#161617 !important; color:#F4F4F2 !important; -webkit-text-fill-color:#F4F4F2 !important; }}
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div {{ border:1px solid #38383C !important; border-radius:8px !important; box-shadow:none !important; }}
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div:hover, html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within {{ border-color:#B8F53A !important; }}
html body .stApp [data-testid="stSelectbox"] label, html body .stApp [data-testid="stSelectbox"] label * {{ background:transparent !important; }}
html body .stApp [data-testid="stSelectbox"] svg, html body .stApp [data-baseweb="select"] svg {{ fill:#B8F53A !important; color:#B8F53A !important; }}
html body [data-baseweb="popover"] [role="listbox"], html body [data-baseweb="popover"] [role="option"], html body [data-baseweb="popover"] [role="option"] *, html body [data-baseweb="menu"], html body [data-baseweb="menu"] * {{ background:#161617 !important; color:#F4F4F2 !important; -webkit-text-fill-color:#F4F4F2 !important; }}
html body [data-baseweb="popover"] [role="option"]:hover, html body [data-baseweb="popover"] [role="option"]:hover *, html body [data-baseweb="popover"] [aria-selected="true"], html body [data-baseweb="popover"] [aria-selected="true"] * {{ background:#252527 !important; color:#B8F53A !important; -webkit-text-fill-color:#B8F53A !important; }}

/* Tarjeta destacada: lima sólido con letras oscuras, como en las referencias */
.m3k-kpi.heroe {{ background:linear-gradient(135deg,#C9FB4E,#B8F53A 60%,#9BE02A) !important; border:1px solid #D9FB8C !important; border-left:4px solid #0A1A05 !important; }}
.m3k-kpi.heroe .e, .m3k-kpi.heroe .nota {{ color:#2B4A0C !important; font-weight:600; }}
.m3k-kpi.heroe .v {{ color:#0A1A05 !important; font-size:1.8rem; }}
.m3k-kpi.heroe .ic {{ background:#0A1A05 !important; box-shadow:none !important; }}
.m3k-kpi.heroe:hover {{ box-shadow:0 0 30px rgba(184,245,58,.35); }}
.m3k-vacio {{ background:radial-gradient(ellipse at 50% 0%, rgba(184,245,58,.10), transparent 70%), var(--fondo); border:1.5px dashed #4A4A4F; padding:1.6rem 1.3rem; }}
.m3k-vacio .gran {{ display:inline-flex; width:68px; height:68px; border-radius:20px; background:#DDF7A8; align-items:center; justify-content:center; font-size:2.1rem;
  margin-bottom:.7rem; box-shadow:0 0 0 6px rgba(184,245,58,.12); animation:m3k-subir .25s cubic-bezier(.23,1,.32,1) both; }}
.m3k-vacio b {{ font-size:1.1rem; }}
.m3k-login h1 span {{ color:#B8F53A; }}

/* Autocompletado del navegador (la clave guardada pinta el campo de azul claro) */
input:-webkit-autofill, input:-webkit-autofill:hover, input:-webkit-autofill:focus, textarea:-webkit-autofill {{
  -webkit-box-shadow:0 0 0 1000px #161617 inset !important; box-shadow:0 0 0 1000px #161617 inset !important;
  -webkit-text-fill-color:#F4F4F2 !important; caret-color:#B8F53A; transition:background-color 9999s ease-in-out 0s; }}
[data-testid="stTextInput"] button, [data-testid="stTextInput"] button * {{ background-color:#1F1F21 !important; color:#B8F53A !important; fill:#B8F53A !important; }}

/* Campos de texto y clave: todo el contenedor oscuro, incluido el ojo para ver la clave */
html body .stApp [data-testid="stTextInput"] [data-baseweb="input"], html body .stApp [data-testid="stTextInput"] [data-baseweb="base-input"],
html body .stApp [data-testid="stTextInput"] [data-baseweb="input"] > div, html body .stApp [data-testid="stTextInput"] input,
html body .stApp [data-testid="stTextArea"] [data-baseweb="textarea"], html body .stApp [data-testid="stTextArea"] textarea {{ background:#161617 !important; background-color:#161617 !important; color:#F4F4F2 !important; }}
html body .stApp [data-testid="stTextInput"] [data-baseweb="input"], html body .stApp [data-testid="stTextArea"] [data-baseweb="textarea"] {{ border:1px solid #38383C !important; border-radius:8px !important; overflow:hidden; }}
html body .stApp [data-testid="stTextInput"] [data-baseweb="input"]:focus-within, html body .stApp [data-testid="stTextArea"] [data-baseweb="textarea"]:focus-within {{ border-color:#B8F53A !important; box-shadow:0 0 0 2px rgba(184,245,58,.18) !important; }}
html body .stApp [data-testid="stTextInput"] [data-baseweb="input"] > div:last-child:not(:first-child), html body .stApp [data-testid="stTextInput"] button {{ background:#161617 !important; border:0 !important; box-shadow:none !important; }}
html body .stApp [data-testid="stTextInput"] button svg, html body .stApp [data-testid="stTextInput"] button svg * {{ fill:#B8F53A !important; stroke:none !important; color:#B8F53A !important; }}
html body .stApp [data-testid="stTextInput"] button:hover svg * {{ fill:#D9FB8C !important; }}
html body .stApp [data-testid="stTextInput"] button:hover {{ transform:none; box-shadow:none; }}

/* Campo de clave: cualquier elemento dentro del campo es oscuro, sea cual sea la estructura interna de Streamlit */
html body .stApp [data-testid="stTextInput"] *:not(svg):not(path):not(circle):not(g), html body .stApp [data-testid="stTextInputRootElement"],
html body .stApp [data-testid="stTextInputRootElement"] * {{ background:#161617 !important; background-color:#161617 !important; border-color:#38383C !important; color:#F4F4F2 !important; }}
html body .stApp [data-testid="stTextInput"] > div > div, html body .stApp [data-testid="stTextInputRootElement"] {{ border:1px solid #38383C !important; border-radius:8px !important; overflow:hidden; }}
html body .stApp [data-testid="stTextInput"] input {{ border:0 !important; }}
html body .stApp [data-testid="stTextInputRootElement"]:focus-within {{ border-color:#B8F53A !important; box-shadow:0 0 0 2px rgba(184,245,58,.18) !important; }}
html body .stApp [data-testid="stTextInput"] button {{ border:0 !important; border-radius:0 !important; box-shadow:none !important; outline:none; }}
html body .stApp [data-testid="stTextInput"] svg, html body .stApp [data-testid="stTextInput"] svg * {{ fill:#B8F53A !important; stroke:none !important; background:transparent !important; }}

/* Iconos: fichas claras para que se vean sobre fondo oscuro */
.m3k-cab .ico {{ background:#B8F53A !important; box-shadow:0 0 0 4px rgba(184,245,58,.14), 0 0 22px rgba(184,245,58,.25) !important; }}
.m3k-kpi .ic {{ background:#DDF7A8 !important; box-shadow:0 0 0 3px rgba(184,245,58,.14); }}
.m3k-modo .ico {{ background:#DDF7A8 !important; }} .m3k-modo.sel .ico {{ background:#B8F53A !important; }}
.m3k-simula .gran {{ display:inline-flex; width:64px; height:64px; border-radius:18px; background:#DDF7A8; align-items:center; justify-content:center; font-size:2rem; }}

/* Barras y pistas: más contraste sobre las tarjetas */
.m3k-barra, .m3k-avance .pista, .m3k-dia .nivel, .m3k-cascada .pista, .m3k-reparto .barra {{ background:#4A4A4F !important; }}
.m3k-sem i.esp, .leyenda i.esp {{ background:#5E9B4A !important; }}
.m3k-sem .barras {{ border-bottom:1px solid #5A5A60 !important; }}
.m3k-dona circle[stroke="#2A2A2D"] {{ stroke:#4A4A4F; }}
.m3k-panel svg line {{ stroke:#4A4A4F !important; }}

/* Botones y pestañas: el texto se parte en dos líneas en vez de cortarse con «…» */
.stButton button p, .stDownloadButton button p, .stFormSubmitButton button p {{ white-space:normal !important; overflow:visible !important; text-overflow:clip !important; line-height:1.25; }}
.stButton button, .stDownloadButton button {{ height:auto; min-height:44px; padding-top:.4rem; padding-bottom:.4rem; }}
.stButton button > div, .stButton button [data-testid="stMarkdownContainer"] {{ overflow:visible !important; }}

/* Transiciones y movimiento */
@keyframes m3k-entra {{ from {{ opacity:0; transform:translateY(12px); }} to {{ opacity:1; transform:none; }} }}
@keyframes m3k-brillo {{ 0%,100% {{ box-shadow:0 0 0 0 rgba(184,245,58,.0); }} 50% {{ box-shadow:0 0 22px 2px rgba(184,245,58,.22); }} }}
.block-container {{ animation:m3k-entra .25s cubic-bezier(.23,1,.32,1) both; }}
.stButton button, .stDownloadButton button, .stFormSubmitButton button {{ transition:transform .15s ease, box-shadow .2s ease, background-color .2s ease, border-color .2s ease; }}
.stButton button:hover, .stDownloadButton button:hover, .stFormSubmitButton button:hover {{ transform:translateY(-2px); box-shadow:0 6px 18px rgba(0,0,0,.45); }}
.stButton button[kind="primary"]:hover, button[data-testid="stBaseButton-primary"]:hover {{ box-shadow:0 0 22px rgba(184,245,58,.45); }}
.stButton button:active {{ transform:scale(.98); }}
[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] {{ transition:background-color .2s ease, padding-left .2s ease; }}
[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover {{ padding-left:1.1rem; }}
.m3k-cab {{ animation:m3k-entra .25s cubic-bezier(.23,1,.32,1) both; }}
.m3k-kpi.heroe {{ animation:m3k-subir .25s cubic-bezier(.23,1,.32,1) both; }}
.m3k-modo {{ transition:transform .2s ease, border-color .2s ease, box-shadow .2s ease; }}
.m3k-modo:hover {{ transform:translateY(-3px); border-color:#B8F53A; box-shadow:0 8px 22px rgba(0,0,0,.45); }}
.m3k-tabla tbody tr {{ transition:background-color .15s ease; }}
[data-testid="stExpander"] {{ transition:border-color .2s ease; }} [data-testid="stExpander"]:hover {{ border-color:#4A4A4F; }}
[data-testid="stVerticalBlockBorderWrapper"] {{ transition:border-color .2s ease, box-shadow .2s ease; }}
[data-testid="stVerticalBlockBorderWrapper"]:hover {{ box-shadow:0 0 24px rgba(184,245,58,.06); }}

/* Acceso: tarjeta central con marca y tres razones para entrar */
.m3k-login {{ max-width:460px; margin:1.2rem auto .8rem; text-align:center; position:relative; }}
.m3k-login::before {{ content:''; position:absolute; left:50%; top:-60px; width:520px; height:360px; transform:translateX(-50%); z-index:-1;
  background:radial-gradient(ellipse at center, rgba(214,165,40,.34), rgba(184,245,58,.10) 48%, transparent 68%); pointer-events:none; }}
.m3k-login .logo-img {{ width:170px; height:170px; display:block; margin:0 auto .6rem; position:relative; }}
.m3k-login .logo {{ width:76px; height:76px; border-radius:22px; background:#B8F53A; color:#0A1A05; font-size:2.3rem;
  display:flex; align-items:center; justify-content:center; margin:0 auto 1rem; box-shadow:0 0 0 8px rgba(184,245,58,.12); }}
.m3k-login .marca {{ font-size:.74rem; letter-spacing:.16em; color:#B8F53A; font-weight:700; }}
.m3k-login h1 {{ font-size:2rem; margin:.25rem 0 .3rem; color:#F4F4F2; }}
.m3k-login p {{ color:var(--suave); margin:0 0 1.1rem; }}
.m3k-login .pasos {{ display:grid; grid-template-columns:repeat(3,1fr); gap:.6rem; margin:0 0 1rem; }}
.m3k-login .pasos div {{ background:#161617; border:1px solid var(--borde); border-radius:12px; padding:.7rem .4rem; font-size:.78rem; color:#D4D4D8; }}
.m3k-login .pasos span {{ display:block; font-size:1.4rem; margin-bottom:.2rem; }}
@keyframes m3k-logo-in {{ from {{ opacity:0; transform:translateY(10px) scale(.92); }} to {{ opacity:1; transform:none; }} }}
@keyframes m3k-glow-in {{ from {{ opacity:0; transform:translateX(-50%) scale(.6); }} to {{ opacity:1; transform:translateX(-50%) scale(1); }} }}
@keyframes m3k-respira {{ 0%,100% {{ opacity:.35; transform:translateX(-50%) scale(.82); }} 50% {{ opacity:1; transform:translateX(-50%) scale(1.2); }} }}
@keyframes m3k-logo-luz {{ 0%,100% {{ filter:drop-shadow(0 0 4px rgba(214,165,40,.15)) brightness(.94); }} 50% {{ filter:drop-shadow(0 0 30px rgba(255,205,70,.85)) brightness(1.12); }} }}
@keyframes m3k-orbita {{ from {{ transform:translateX(-50%) rotate(0deg); }} to {{ transform:translateX(-50%) rotate(360deg); }} }}
.m3k-login::before {{ animation:m3k-glow-in 1.1s cubic-bezier(.2,.8,.2,1) both, m3k-respira 3.2s 1.1s ease-in-out infinite; }}
.m3k-login .logo-img {{ animation:m3k-logo-in .7s cubic-bezier(.2,.8,.2,1) both, m3k-logo-luz 3.2s .8s ease-in-out infinite; }}
.m3k-login .marca {{ animation:m3k-entra .6s .3s cubic-bezier(.2,.8,.2,1) both; }}
.m3k-login h1 {{ animation:m3k-entra .6s .4s cubic-bezier(.2,.8,.2,1) both; }}
.m3k-login p {{ animation:m3k-entra .6s .5s cubic-bezier(.2,.8,.2,1) both; }}
.m3k-login .pasos div:nth-child(1) {{ animation:m3k-entra .6s .6s cubic-bezier(.2,.8,.2,1) both; }}
.m3k-login .pasos div:nth-child(2) {{ animation:m3k-entra .6s .72s cubic-bezier(.2,.8,.2,1) both; }}
.m3k-login .pasos div:nth-child(3) {{ animation:m3k-entra .6s .84s cubic-bezier(.2,.8,.2,1) both; }}
@media (prefers-reduced-motion: reduce) {{ .m3k-login *, .m3k-login::before, .m3k-login::after {{ animation:none !important; }} }}
.st-key-acceso_form {{ max-width:460px; margin:0 auto; }}

/* Modalidades: tarjetas con icono y ejemplo */
.m3k-modos {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:.7rem; margin:.2rem 0 1rem; }}
.m3k-modo {{ background:var(--fondo); border:1px solid var(--borde); border-radius:12px; padding:.85rem 1rem; }}
.m3k-modo.sel {{ border:1.5px solid #B8F53A; background:#1F1F21; }}
.m3k-modo .ico {{ width:40px; height:40px; border-radius:11px; background:#252527; display:flex; align-items:center; justify-content:center; font-size:1.3rem; margin-bottom:.5rem; }}
.m3k-modo.sel .ico {{ background:#B8F53A; }}
.m3k-modo b {{ font-size:1.02rem; }} .m3k-modo .sub {{ color:var(--suave); font-size:.8rem; margin:.1rem 0 .5rem; }}
.m3k-modo ul {{ list-style:none; margin:0; padding:0; font-size:.84rem; color:#D4D4D8; line-height:1.7; }}
.m3k-modo .ej {{ margin-top:.5rem; padding-top:.45rem; border-top:1px dashed var(--borde); font-size:.8rem; color:var(--suave); }}
.m3k-modo .ej strong {{ color:#B8F53A; }}
/* Registrar cobro: el resumen y el botón quedan a la vista mientras se eligen las cuotas */
html body .stApp [class*="st-key-cobro_resumen"] {{ position:sticky; top:4.5rem; background:#111213; border:1px solid #2A2C2E; border-radius:14px; padding:.9rem 1rem; }}
/* Nuevo préstamo: botón principal y tarjetas de modalidad más compactas (3 en una fila) */
html body .stApp [class*="st-key-np_abrir"] button, html body .stApp [class*="st-key-np_confirmar"] button:not(:disabled), html body .stApp [class*="st-key-cobro_registrar"] button:not(:disabled) {{ background:#B8F53A !important; border:1px solid #B8F53A !important; min-height:3.1rem; box-shadow:0 6px 18px rgba(184,245,58,.22); }}
html body .stApp [class*="st-key-np_abrir"] button *, html body .stApp [class*="st-key-np_confirmar"] button:not(:disabled) *, html body .stApp [class*="st-key-cobro_registrar"] button:not(:disabled) * {{ color:#0A1A05 !important; font-weight:700 !important; background:transparent !important; }}
html body .stApp [class*="st-key-np_abrir"] button {{ background:#B8F53A !important; }}
html body .stApp [class*="st-key-np_abrir"] button:hover, html body .stApp [class*="st-key-np_confirmar"] button:not(:disabled):hover, html body .stApp [class*="st-key-cobro_registrar"] button:not(:disabled):hover {{ background:#CBFA66 !important; }}
.m3k-modos {{ grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:.5rem; margin:.1rem 0 .4rem; }}
.m3k-modo {{ padding:.6rem .75rem; }}
.m3k-modo .ico {{ width:30px; height:30px; font-size:1rem; margin-bottom:.3rem; border-radius:9px; }}
.m3k-modo .sub {{ margin:.05rem 0 .3rem; }}
.m3k-modo ul {{ font-size:.78rem; line-height:1.5; }}
.m3k-modo .ej {{ margin-top:.35rem; padding-top:.3rem; }}

/* Barra lateral: panel con marca arriba, secciones en mayúsculas, iconos en fichas y la página activa como tarjeta con acento lima */
html body .stApp [data-testid="stSidebar"], html body .stApp [data-testid="stSidebarContent"] {{ background:linear-gradient(180deg,#151516 0%,#0E0E0F 100%) !important;
  border-right:1px solid #2A2A2D !important; }}
html body .stApp [data-testid="stSidebarHeader"] {{ display:flex; align-items:center; gap:.7rem; padding:1.1rem 1rem .9rem !important; border-bottom:1px solid #2A2A2D; margin-bottom:.4rem; }}
html body .stApp [data-testid="stSidebarHeader"] img {{ height:42px !important; width:auto !important; max-width:none; }}
html body .stApp [data-testid="stSidebarHeader"]::after {{ content:"Préstamos"; order:1; flex:1; font-weight:700; font-size:1.02rem; color:#F4F4F2; letter-spacing:.01em; }}
html body .stApp [data-testid="stSidebarCollapseButton"] {{ order:2; }}
html body .stApp [data-testid="stSidebarNav"] [data-testid="stNavSectionHeader"], html body .stApp [data-testid="stSidebarNav"] [data-testid="stNavSectionHeader"] span, html body .stApp [data-testid="stSidebarNav"] ul li > div > span {{
  text-transform:uppercase; letter-spacing:.14em; font-size:.68rem !important; font-weight:700; color:#77777C !important; padding:.9rem .9rem .25rem; }}
html body .stApp [data-testid="stSidebar"] [data-testid="stSidebarNavLink"] {{ border-radius:12px !important; margin:3px 10px !important; padding:.42rem .6rem !important;
  gap:.7rem !important; border:1px solid transparent; color:#D4D4D8 !important; background:transparent !important;
  transition:background-color .2s ease, border-color .2s ease, transform .2s ease !important; }}
html body .stApp [data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover {{ background:#1E1E20 !important; border-color:#2A2A2D; padding-left:.6rem !important; transform:translateX(2px); }}
html body .stApp [data-testid="stSidebar"] [data-testid="stSidebarNavLink"] [data-testid="stIconMaterial"] {{ width:32px; height:32px; border-radius:10px;
  display:inline-flex !important; align-items:center; justify-content:center; font-size:1.1rem !important; flex:none;
  background:linear-gradient(180deg,#2A2A2D,#1E1E20); border:1px solid #333336; color:#A8A8AD !important; }}
html body .stApp [data-testid="stSidebar"] [data-testid="stSidebarNavLink"] {{ position:relative; }}
html body .stApp [data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] {{
  background:linear-gradient(100deg, rgba(184,245,58,.30) 0%, rgba(86,92,70,.95) 30%, #38383A 100%) !important; border-color:rgba(184,245,58,.55);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.14), 0 6px 16px rgba(0,0,0,.45); font-weight:700; }}
html body .stApp [data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"]::before {{ content:''; position:absolute; left:-10px; top:50%; transform:translateY(-50%);
  width:5px; height:62%; background:#B8F53A; border-radius:0 5px 5px 0; box-shadow:0 0 12px rgba(184,245,58,.7); }}
html body .stApp [data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"], html body .stApp [data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] * {{ color:#FFFFFF !important; text-shadow:0 1px 2px rgba(0,0,0,.5); }}
html body .stApp [data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] [data-testid="stIconMaterial"], html body .stApp [data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] [data-testid="stIconMaterial"] * {{ background:linear-gradient(180deg,#3A3C33,#26271F); border-color:rgba(184,245,58,.5); color:#B8F53A !important; text-shadow:none; }}
html body .stApp [data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"]::after {{ content:"›"; margin-left:auto; font-size:1.3rem; line-height:1; color:#D4D4D8; }}
.m3k-liq {{ background:linear-gradient(180deg,#242426,#171718); border:1px solid #2A2A2D; border-radius:14px; padding:.85rem .95rem; margin:.4rem 0 .7rem; }}
.m3k-liq .et {{ font-size:.66rem; letter-spacing:.14em; text-transform:uppercase; color:#77777C; font-weight:700; }}
.m3k-liq .val {{ font-size:1.5rem; font-weight:700; color:#B8F53A; margin:.15rem 0 .35rem; }}
.m3k-liq .est {{ display:flex; align-items:center; gap:.45rem; font-size:.76rem; color:#9A9AA0; }}
.m3k-liq .pt {{ width:8px; height:8px; border-radius:50%; background:#7EDC6A; box-shadow:0 0 8px #7EDC6A; flex:none; }}
.m3k-liq .pt.off {{ background:#F2B84B; box-shadow:0 0 8px #F2B84B; }}
html body .stApp [data-testid="stSidebar"] .stButton button {{ width:100%; background:transparent !important; border:1px solid #38383C !important; color:#D4D4D8 !important; border-radius:12px; }}
html body .stApp [data-testid="stSidebar"] .stButton button:hover {{ border-color:#B8F53A !important; color:#B8F53A !important; }}

/* Encabezado con foto de billetes difuminada a la derecha, que se desvanece hacia el texto */
.m3k-cab {{ position:relative; overflow:hidden; min-height:158px; align-items:center; }}
.m3k-cab::before {{ content:''; position:absolute; top:0; right:0; bottom:0; left:auto; width:auto; height:100%; aspect-ratio:962 / 317;
  background-image:{_BANNER}; background-size:100% 100%; background-position:center; pointer-events:none; z-index:0;
  -webkit-mask-image:linear-gradient(90deg, rgba(0,0,0,0) 0%, rgba(0,0,0,.03) 10%, rgba(0,0,0,.10) 20%, rgba(0,0,0,.22) 30%, rgba(0,0,0,.38) 40%, rgba(0,0,0,.56) 50%, rgba(0,0,0,.74) 60%, rgba(0,0,0,.88) 70%, rgba(0,0,0,.96) 80%, #000 92%); mask-image:linear-gradient(90deg, rgba(0,0,0,0) 0%, rgba(0,0,0,.03) 10%, rgba(0,0,0,.10) 20%, rgba(0,0,0,.22) 30%, rgba(0,0,0,.38) 40%, rgba(0,0,0,.56) 50%, rgba(0,0,0,.74) 60%, rgba(0,0,0,.88) 70%, rgba(0,0,0,.96) 80%, #000 92%); }}
.m3k-cab > * {{ position:relative; z-index:1; }}
.m3k-cab.cont::before {{ background-image:{_BANNER_CONT}; }}
.m3k-cab.ctrl::before {{ background-image:{_BANNER_CTRL}; }}
.m3k-cab.app::before {{ background-image:{_BANNER_APP}; }}
@media (max-width:640px) {{ .m3k-cab::before {{ width:100%; opacity:.35; }} }}
/* lima suavizado: relleno translúcido, borde fino y texto claro (menos intensidad que el lima sólido) */
html body .stApp .stButton button[kind="primary"], html body .stApp button[data-testid="stBaseButton-primary"], html body .stApp [data-testid="stFormSubmitButton"] button[kind="primaryFormSubmit"], html body .stApp [data-testid="stFormSubmitButton"] button[data-testid="stBaseButton-primaryFormSubmit"],
html body .stApp [class*="st-key-nc_"] button:not(:disabled), html body .stApp [data-testid="stFileUploaderDropzone"] button {{ background:rgba(184,245,58,.14) !important; border:1px solid rgba(184,245,58,.5) !important; color:#D6F58C !important; font-weight:600; }}
html body .stApp .stButton button[kind="primary"] *, html body .stApp button[data-testid="stBaseButton-primary"] *, html body .stApp [data-testid="stFormSubmitButton"] button[kind="primaryFormSubmit"] *, html body .stApp [class*="st-key-nc_"] button:not(:disabled) *, html body .stApp [data-testid="stFileUploaderDropzone"] button * {{ color:#D6F58C !important; background:transparent !important; }}
html body .stApp .stButton button[kind="primary"]:hover, html body .stApp button[data-testid="stBaseButton-primary"]:hover, html body .stApp [data-testid="stFormSubmitButton"] button[kind="primaryFormSubmit"]:hover, html body .stApp [class*="st-key-nc_"] button:not(:disabled):hover {{ background:rgba(184,245,58,.24) !important; border-color:rgba(184,245,58,.8) !important; }}
html body .stApp [data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) {{ background:rgba(184,245,58,.14) !important; border-color:rgba(184,245,58,.5) !important; box-shadow:none !important; }}
html body .stApp [data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked), html body .stApp [data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) * {{ color:#D6F58C !important; }}
html body .stApp [data-testid="stNumberInputContainer"] button {{ background:rgba(184,245,58,.14) !important; color:#D6F58C !important; }}
html body .stApp [data-testid="stNumberInputContainer"] button * {{ color:#D6F58C !important; fill:#D6F58C !important; background:transparent !important; }}
html body .stApp [data-baseweb="select"] > div > div:last-child {{ background:rgba(184,245,58,.14) !important; }}
html body .stApp [data-baseweb="select"] svg {{ fill:#D6F58C !important; color:#D6F58C !important; }}
html body .stApp .m3k-paso span {{ background:rgba(184,245,58,.14) !important; border:1px solid rgba(184,245,58,.55); color:#D6F58C !important; box-shadow:none; }}
html body .stApp [data-testid="stSidebar"] [data-testid="stSidebarNavLink"] [data-testid="stIconMaterial"] {{ font-weight:400 !important; font-variation-settings:'FILL' 0, 'wght' 400 !important; }}
/* alertas: el borde va solo en el contenedor externo (si no, se ve una marca doble) */
html body .stApp [data-testid="stAlert"] [data-testid="stAlertContainer"], html body .stApp [data-testid="stAlert"] [data-baseweb="notification"], html body .stApp [data-testid="stAlert"] [role="alert"] {{ border:none !important; border-left:none !important; border-radius:0 !important; background:transparent !important; box-shadow:none !important; }}
/* iconos Material: trazo normal aunque el texto de al lado esté en negrita */
html body .stApp [data-testid="stIconMaterial"], html body .stApp [data-testid="stIconMaterial"] *, html body .stApp [data-testid="stRadio"] label span[class*="material"], html body .stApp button span[data-testid="stIconMaterial"] {{ font-weight:400 !important; font-variation-settings:'FILL' 0, 'wght' 300 !important; }}
html body .stApp [data-testid="stRadio"] label[data-baseweb="radio"] p {{ font-size:.92rem; word-break:normal; overflow-wrap:normal; hyphens:none; }}
/* botones de enlace (st.link_button): mismo aspecto oscuro que los demás */
html body .stApp [data-testid="stLinkButton"] a, html body .stApp [data-testid="stLinkButton"] a:visited {{ background:#161617 !important; border:1px solid #38383C !important; color:#F4F4F2 !important; text-decoration:none !important; }}
html body .stApp [data-testid="stLinkButton"] a *, html body .stApp [data-testid="stLinkButton"] a p {{ color:#F4F4F2 !important; background:transparent !important; }}
html body .stApp [data-testid="stLinkButton"] a:hover {{ border-color:#B8F53A !important; background:#1F1F21 !important; }}
/* logos de Yape, Plin y WhatsApp en los botones correspondientes */
[class*="st-key-nc_entrega__1"] button p::before, [class*="st-key-mp_"][class*="__1"] button p::before {{ content:''; display:inline-block; width:22px; height:22px; margin-right:.5rem; vertical-align:-6px; background:{_LOGO_YAPE} center / contain no-repeat; }}
[class*="st-key-nc_entrega__2"] button p::before, [class*="st-key-mp_"][class*="__2"] button p::before {{ content:''; display:inline-block; width:22px; height:22px; margin-right:.5rem; vertical-align:-6px; background:{_LOGO_PLIN} center / contain no-repeat; }}
[class*="st-key-wa_chat"] p::before {{ content:''; display:inline-block; width:22px; height:22px; margin-right:.5rem; vertical-align:-6px; background:{_LOGO_WA} center / contain no-repeat; }}
/* botones de método (Efectivo, Yape, Plin, Transferencia): el texto no se parte por la mitad */
html body .stApp [class*="st-key-nc_entrega__"] button, html body .stApp [class*="st-key-mp_"][class*="__"] button {{ padding-left:.25rem !important; padding-right:.25rem !important; }}
html body .stApp [class*="st-key-nc_entrega__"] button p, html body .stApp [class*="st-key-mp_"][class*="__"] button p {{ white-space:nowrap !important; word-break:normal !important; overflow-wrap:normal !important; hyphens:none !important; font-size:.8rem !important; }}
html body .stApp [class*="st-key-nc_entrega__"] button [data-testid="stIconMaterial"], html body .stApp [class*="st-key-mp_"][class*="__"] button [data-testid="stIconMaterial"] {{ font-size:1.05rem !important; margin-right:.1rem; }}
html body .stApp [class*="st-key-nc_entrega__"] button > div, html body .stApp [class*="st-key-mp_"][class*="__"] button > div {{ gap:.25rem; flex-wrap:nowrap; }}
/* enlace «Recordar por WhatsApp» en la cobranza de Inicio */
html body .stApp .m3k-recordar {{ display:inline-block; margin:.25rem 0 0 .4rem; padding:.2rem .7rem; border-radius:99px; border:1px solid rgba(184,245,58,.5); background:rgba(184,245,58,.12); color:#D6F58C !important; font-size:.78rem; font-weight:600; text-decoration:none !important; white-space:nowrap; }}
html body .stApp .m3k-recordar:hover {{ background:rgba(184,245,58,.22); border-color:#B8F53A; }}
/* animaciones de entrada más cortas: la app se siente más ágil (la pantalla de acceso conserva las suyas) */
.block-container {{ animation-duration:.2s !important; }}
.m3k-kpi, .m3k-kpi:nth-child(n), .m3k-panel, .m3k-dia, .m3k-sem.una .col .val {{ animation-duration:.25s !important; animation-delay:0s !important; }}
.m3k-avance .pista i, .m3k-dia .nivel i, .m3k-sem .barras i, .m3k-cascada .pista i, .m3k-dona .seg, .m3k-panel .revela, .m3k-reparto .barra {{ animation-duration:.45s !important; animation-delay:0s !important; }}
/* accesos directos de Inicio: solo en el celular */
html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-qa_"]) {{ display:none !important; }}
/* barra inferior: solo en el celular */
html body .stApp [class*="st-key-barra_movil"] {{ display:none !important; }}
/* móvil: encabezado compacto y filas de botones que NO se apilan (solo las filas de botones; el resto de columnas sí se apila) */
@media (max-width: 640px) {{
  html body .stApp .m3k-cab {{ min-height:108px; padding:.7rem .8rem; gap:.7rem; }}
  html body .stApp .m3k-cab .ico {{ width:42px; height:42px; font-size:1.3rem; border-radius:12px; }}
  html body .stApp .m3k-cab .marca {{ font-size:.62rem; letter-spacing:.08em; }}
  html body .stApp [data-testid="stToolbarActions"] {{ display:none !important; }}
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-nc_entrega__"]),
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-nc_modalidad__"]),
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-nc_meses__"]),
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-nc_cuando__"]),
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-mp_"]),
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-vc_"]) {{ flex-direction:row !important; flex-wrap:nowrap !important; gap:.4rem !important; }}
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-nc_entrega__"]) > [data-testid="stColumn"],
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-nc_modalidad__"]) > [data-testid="stColumn"],
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-nc_meses__"]) > [data-testid="stColumn"],
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-nc_cuando__"]) > [data-testid="stColumn"],
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-mp_"]) > [data-testid="stColumn"],
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-vc_"]) > [data-testid="stColumn"] {{ min-width:0 !important; width:auto !important; flex:1 1 0 !important; }}
  html body .stApp [class*="st-key-nc_"] button p, html body .stApp [class*="st-key-mp_"] button p, html body .stApp [class*="st-key-vc_"] button p {{ font-size:.8rem !important; white-space:normal; }}
  html body .stApp [class*="st-key-ficha_"] {{ margin-bottom:.8rem; }}
  html body .stApp [data-testid="stColumn"]:has([class*="st-key-cobro_resumen"]) {{ order:-1; }}
  html body .stApp [class*="st-key-cobro_resumen"] {{ position:static; }}
  html body .stApp .f-panel b {{ font-size:.95rem; }}
  /* la animación de entrada del contenido impedía que la barra inferior quedara fija a la pantalla */
  html body .stApp, html body .stApp [data-testid="stAppViewContainer"], html body .stApp [data-testid="stMain"], html body .stApp [data-testid="stMainBlockContainer"], html body .stApp .block-container {{ animation:none !important; transform:none !important; filter:none !important; will-change:auto !important; contain:none !important; perspective:none !important; }}
  /* celular: sin barra lateral ni cabecera; la navegación va en la barra inferior */
  html body .stApp [data-testid="stSidebar"], html body .stApp [data-testid="stSidebarCollapsedControl"], html body .stApp [data-testid="stExpandSidebarButton"], html body .stApp [data-testid="collapsedControl"], html body .stApp [data-testid="stHeader"] {{ display:none !important; }}
  html body .stApp [data-testid="stMainBlockContainer"], html body .stApp .block-container {{ padding-top:1rem !important; padding-bottom:7rem !important; }}
  html body .stApp [class*="st-key-barra_movil"] {{ display:block !important; position:fixed !important; left:0; right:0; bottom:0; width:100% !important; z-index:999990; background:#121213; border-top:1px solid #2A2A2D; padding:.25rem .3rem calc(.3rem + env(safe-area-inset-bottom)); box-sizing:border-box; }}
  html body .stApp [class*="st-key-barra_movil"] [data-testid="stHorizontalBlock"] {{ flex-direction:row !important; flex-wrap:nowrap !important; gap:0 !important; align-items:stretch; }}
  html body .stApp [class*="st-key-barra_movil"] [data-testid="stColumn"] {{ min-width:0 !important; width:auto !important; flex:1 1 0 !important; }}
  html body .stApp [class*="st-key-barra_movil"] a[data-testid="stPageLink-NavLink"], html body .stApp [class*="st-key-barra_movil"] [data-testid="stPopover"] button {{ flex-direction:column !important; justify-content:center; align-items:center; gap:2px !important; padding:.3rem 0 !important; min-height:52px; background:transparent !important; border:0 !important; box-shadow:none !important; color:#9A9AA0 !important; width:100%; }}
  html body .stApp [class*="st-key-barra_movil"] a[data-testid="stPageLink-NavLink"] > div, html body .stApp [class*="st-key-barra_movil"] [data-testid="stPopover"] button > div {{ flex-direction:column !important; align-items:center; gap:2px !important; justify-content:center; }}
  html body .stApp [class*="st-key-barra_movil"] a[data-testid="stPageLink-NavLink"] p, html body .stApp [class*="st-key-barra_movil"] [data-testid="stPopover"] button p {{ font-size:.68rem !important; margin:0; color:inherit !important; white-space:nowrap; }}
  html body .stApp [class*="st-key-barra_movil"] [data-testid="stIconMaterial"] {{ font-size:1.4rem !important; color:inherit !important; margin:0 !important; }}
  html body .stApp [class*="st-key-barra_movil"] [data-testid="stPopover"] button [data-testid="stIconMaterial"]:last-child:not(:first-child) {{ display:none !important; }}
  html body .stApp [class*="st-key-barra_movil"] a[data-testid="stPageLink-NavLink"][aria-current="page"] {{ color:#B8F53A !important; background:rgba(184,245,58,.10) !important; border-radius:12px; }}
  html body .stApp [data-testid="stPopoverBody"] {{ min-width:min(260px,90vw); }}
  html body .stApp [class*="st-key-barra_movil"] [data-testid="stIconEmoji"] {{ font-size:1.65rem !important; line-height:1.1 !important; margin:0 !important; }}
  /* barra inferior: iconos más grandes, texto completo y claro, pestaña activa marcada */
  html body .stApp [class*="st-key-barra_movil"] {{ background:#141416 !important; border-top:1px solid #2F2F33 !important; box-shadow:0 -8px 20px rgba(0,0,0,.5); padding:.35rem .25rem calc(.35rem + env(safe-area-inset-bottom)) !important; }}
  html body .stApp [class*="st-key-barra_movil"] [data-testid="stColumn"], html body .stApp [class*="st-key-barra_movil"] [data-testid="stElementContainer"], html body .stApp [class*="st-key-barra_movil"] [data-testid="stPopover"] {{ overflow:visible !important; min-width:0 !important; }}
  html body .stApp [class*="st-key-barra_movil"] a[data-testid="stPageLink-NavLink"], html body .stApp [class*="st-key-barra_movil"] [data-testid="stPopover"] button {{ position:relative; min-height:58px; gap:3px !important; color:#C4C4CA !important; border-radius:14px !important; padding:.35rem 0 !important; }}
  html body .stApp [class*="st-key-barra_movil"] [data-testid="stPopover"] button div, html body .stApp [class*="st-key-barra_movil"] a[data-testid="stPageLink-NavLink"] div {{ display:flex !important; flex-direction:column !important; align-items:center !important; justify-content:center !important; gap:3px !important; width:auto !important; min-width:0 !important; }}
  html body .stApp [class*="st-key-barra_movil"] [data-testid="stIconMaterial"] {{ font-size:1.7rem !important; line-height:1 !important; font-weight:400; }}
  html body .stApp [class*="st-key-barra_movil"] a[data-testid="stPageLink-NavLink"] p, html body .stApp [class*="st-key-barra_movil"] [data-testid="stPopover"] button p {{ font-size:.74rem !important; font-weight:600 !important; line-height:1.1 !important; letter-spacing:.01em; overflow:visible !important; text-overflow:clip !important; }}
  html body .stApp [class*="st-key-barra_movil"] a[data-testid="stPageLink-NavLink"][aria-current="page"], html body .stApp [class*="st-key-barra_movil"] [data-testid="stPopover"] button[aria-expanded="true"] {{ color:#B8F53A !important; background:rgba(184,245,58,.13) !important; }}
  html body .stApp [class*="st-key-barra_movil"] a[data-testid="stPageLink-NavLink"][aria-current="page"]::before, html body .stApp [class*="st-key-barra_movil"] [data-testid="stPopover"] button[aria-expanded="true"]::before {{ content:""; position:absolute; top:-.35rem; left:28%; right:28%; height:3px; border-radius:0 0 4px 4px; background:#B8F53A; }}
  html body .stApp [class*="st-key-barra_movil"] a[data-testid="stPageLink-NavLink"][aria-current="page"] [data-testid="stIconMaterial"] {{ font-variation-settings:'FILL' 1, 'wght' 500 !important; }}
  /* barra inferior: el icono y el texto cada uno en su propio renglón, sin encimarse */
  html body .stApp [class*="st-key-barra_movil"] a[data-testid="stPageLink-NavLink"], html body .stApp [class*="st-key-barra_movil"] [data-testid="stPopover"] button {{ min-height:66px !important; height:auto !important; padding:.4rem .1rem .35rem !important; gap:.2rem !important; overflow:visible !important; }}
  html body .stApp [class*="st-key-barra_movil"] [data-testid="stIconEmoji"], html body .stApp [class*="st-key-barra_movil"] [data-testid="stIconMaterial"] {{ display:block !important; flex:none !important; width:auto !important; height:auto !important; min-height:0 !important; font-size:1.5rem !important; line-height:1.3 !important; margin:0 0 .15rem !important; padding:0 !important; }}
  html body .stApp [class*="st-key-barra_movil"] a[data-testid="stPageLink-NavLink"] p, html body .stApp [class*="st-key-barra_movil"] [data-testid="stPopover"] button p {{ display:block !important; flex:none !important; margin:0 !important; padding:0 !important; font-size:.72rem !important; line-height:1.25 !important; height:auto !important; white-space:nowrap !important; }}
  html body .stApp [class*="st-key-barra_movil"] a[data-testid="stPageLink-NavLink"] > div, html body .stApp [class*="st-key-barra_movil"] [data-testid="stPopover"] button > div {{ gap:.15rem !important; height:auto !important; }}
  html body .stApp .m3k-modo ul {{ font-size:.8rem; line-height:1.45; }}
  /* accesos directos de Inicio: 2 por línea */
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-qa_"]) {{ display:flex !important; flex-direction:row !important; flex-wrap:wrap !important; gap:.4rem !important; }}
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-qa_"]) > [data-testid="stColumn"] {{ min-width:0 !important; width:auto !important; flex:1 1 calc(50% - .4rem) !important; }}
  html body .stApp [class*="st-key-qa_"] button p {{ font-size:.85rem !important; white-space:nowrap; }}
  /* tablas anchas (opción apilar): en el celular cada fila es una tarjeta con sus datos etiquetados */
  html body .stApp .m3k-scroll:has(.m3k-tabla.apilar) {{ overflow:visible; max-height:none; border:0; background:none; }}
  html body .stApp .m3k-tabla.apilar, html body .stApp .m3k-tabla.apilar tbody, html body .stApp .m3k-tabla.apilar tfoot,
  html body .stApp .m3k-tabla.apilar tr, html body .stApp .m3k-tabla.apilar td {{ display:block; width:100%; box-sizing:border-box; }}
  html body .stApp .m3k-tabla.apilar thead {{ display:none; }}
  html body .stApp .m3k-tabla.apilar tbody tr, html body .stApp .m3k-tabla.apilar tfoot tr {{ border:1px solid #2A2A2D; border-radius:14px; background:#161617; margin:0 0 .6rem; padding:.35rem 0; }}
  html body .stApp .m3k-tabla.apilar tfoot tr {{ border-color:rgba(184,245,58,.5); }}
  html body .stApp .m3k-tabla.apilar td, html body .stApp .m3k-tabla.apilar tbody tr:nth-child(even) td, html body .stApp .m3k-tabla.apilar tbody tr:hover td {{ display:flex; justify-content:space-between; align-items:center; gap:.8rem; border-top:0; padding:.28rem .8rem; text-align:right; white-space:normal; background:transparent; }}
  html body .stApp .m3k-tabla.apilar td::before {{ content:attr(data-label); color:#9A9AA0; font-size:.7rem; text-transform:uppercase; letter-spacing:.05em; text-align:left; flex:0 0 auto; }}
  html body .stApp .m3k-tabla.apilar td.nw, html body .stApp .m3k-tabla.apilar td.n {{ white-space:normal; }}
  html body .stApp .m3k-tabla.apilar td .m3k-barra {{ width:55%; min-width:90px; flex:0 1 55%; }}
  /* cabecera con fondo sólido: el logo y el botón del menú ya no se encimen con el contenido al hacer scroll */
  html body .stApp [data-testid="stHeader"] {{ background:#0B0B0C !important; }}
  /* filtros y vistas: botones en fila (2 por línea como mínimo), no uno debajo de otro */
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-filtro_prestamo__"]),
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-filtro_cliente__"]),
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-filtro_caja__"]),
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-vista_prestamos__"]) {{ flex-direction:row !important; flex-wrap:wrap !important; gap:.4rem !important; }}
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-filtro_prestamo__"]) > [data-testid="stColumn"],
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-filtro_cliente__"]) > [data-testid="stColumn"],
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-filtro_caja__"]) > [data-testid="stColumn"],
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-vista_prestamos__"]) > [data-testid="stColumn"] {{ min-width:0 !important; width:auto !important; flex:1 1 calc(50% - .4rem) !important; }}
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-filtro_prestamo__"]) > [data-testid="stColumn"]:not(:has(button)),
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-filtro_cliente__"]) > [data-testid="stColumn"]:not(:has(button)),
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-filtro_caja__"]) > [data-testid="stColumn"]:not(:has(button)),
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-vista_prestamos__"]) > [data-testid="stColumn"]:not(:has(button)) {{ display:none !important; }}
  html body .stApp [class*="st-key-filtro_"] button p, html body .stApp [class*="st-key-vista_prestamos__"] button p {{ font-size:.8rem !important; white-space:normal; }}
  /* Caja: los 3 filtros (Todo, Entradas, Salidas) caben en una sola fila */
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-filtro_caja__"]) {{ flex-wrap:nowrap !important; }}
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-filtro_caja__"]) > [data-testid="stColumn"] {{ flex:1 1 0 !important; }}
}}
/* ===== Pulido visual (estilo fintech: jerarquía clara, números grandes, bordes suaves, un solo acento) ===== */
html body .stApp {{ --radio:14px; --linea:#242628; }}
html body .stApp h1, html body .stApp h2, html body .stApp h3 {{ letter-spacing:-.015em; font-weight:700; }}
html body .stApp h3 {{ font-size:1.25rem; margin-top:1.4rem; }}
/* tarjetas de cifras: etiqueta pequeña, número protagonista */
html body .stApp .m3k-kpis {{ gap:.85rem; margin:.4rem 0 1.4rem; }}
html body .stApp .m3k-kpi {{ border-radius:var(--radio); border:1px solid var(--linea); border-left:1px solid var(--linea); border-top:3px solid var(--tono, var(--linea)); padding:1rem 1.15rem; background:linear-gradient(180deg,#151617,#101112); }}
html body .stApp .m3k-kpi.heroe {{ border-color:transparent; box-shadow:0 10px 30px rgba(184,245,58,.18); }}
html body .stApp .m3k-kpi .e {{ font-size:.72rem; letter-spacing:.07em; font-weight:600; }}
html body .stApp .m3k-kpi .v {{ font-size:1.9rem; font-weight:800; letter-spacing:-.02em; margin:.25rem 0 .15rem; }}
html body .stApp .m3k-kpi .nota {{ font-size:.8rem; }}
/* paneles, filas y contenedores con bordes */
html body .stApp .m3k-panel, html body .stApp .m3k-fila, html body .stApp .m3k-dia, html body .stApp .m3k-vacio {{ border-radius:var(--radio); border-color:var(--linea); }}
html body .stApp [data-testid="stVerticalBlockBorderWrapper"] {{ border-radius:var(--radio) !important; border-color:var(--linea) !important; }}
html body .stApp [data-testid="stExpander"] {{ border-radius:var(--radio) !important; border-color:var(--linea) !important; }}
html body .stApp .m3k-scroll {{ border-radius:var(--radio); border-color:var(--linea); }}
html body .stApp .m3k-tabla tbody tr:hover td {{ background:rgba(184,245,58,.05); }}
/* botones y campos: misma altura, esquinas y foco coherentes */
html body .stApp .stButton button, html body .stApp [data-testid="stFormSubmitButton"] button {{ border-radius:11px; min-height:2.7rem; font-weight:600; transition:transform .12s ease, background .15s ease, border-color .15s ease; }}
html body .stApp .stButton button:active {{ transform:scale(.98); }}
html body .stApp [data-baseweb="input"], html body .stApp [data-baseweb="select"] > div, html body .stApp [data-baseweb="textarea"] {{ border-radius:11px !important; }}
html body .stApp [data-baseweb="input"]:focus-within, html body .stApp [data-baseweb="select"]:focus-within > div {{ border-color:#B8F53A !important; box-shadow:0 0 0 3px rgba(184,245,58,.16) !important; }}
/* menú lateral: elementos redondeados */
html body .stApp [data-testid="stSidebarNav"] a, html body .stApp [data-testid="stSidebar"] a[data-testid="stSidebarNavLink"] {{ border-radius:11px; }}
/* texto de ayuda más discreto */
html body .stApp [data-testid="stCaptionContainer"] {{ color:#8E949A; }}
@media (max-width: 640px) {{
  html body .stApp .m3k-kpi .v {{ font-size:1.55rem; }}
  html body .stApp .m3k-kpi {{ padding:.85rem .95rem; }}
  html body .stApp .stButton button {{ min-height:3rem; }}
}}
/* ===== Inicio: tarjeta principal con el capital y los cobros del día ===== */
html body .stApp .m3k-hero {{ display:grid; grid-template-columns:minmax(0,1.7fr) minmax(0,1fr); gap:1rem; margin:.3rem 0 1.4rem; padding:1.3rem 1.4rem; border-radius:18px; border:1px solid #2A2D2A;
  background:radial-gradient(120% 140% at 0% 0%, rgba(184,245,58,.13), rgba(184,245,58,0) 55%), linear-gradient(180deg,#151716,#0F1010); }}
html body .stApp .m3k-hero .e {{ font-size:.72rem; letter-spacing:.08em; text-transform:uppercase; color:#9AA0A6; font-weight:600; }}
html body .stApp .m3k-hero .v {{ font-size:2.8rem; font-weight:800; letter-spacing:-.03em; line-height:1.1; margin:.3rem 0 .8rem; }}
html body .stApp .m3k-hero .barra {{ height:10px; border-radius:6px; background:#F5A524; overflow:hidden; }}
html body .stApp .m3k-hero .barra i {{ display:block; height:100%; background:#B8F53A; border-radius:6px 0 0 6px; }}
html body .stApp .m3k-hero .leyenda {{ display:flex; flex-wrap:wrap; gap:.4rem 1.4rem; margin:.7rem 0 .4rem; font-size:.9rem; color:#C9CDD1; }}
html body .stApp .m3k-hero .leyenda strong {{ color:#fff; margin-left:.3rem; }}
html body .stApp .m3k-hero .leyenda b {{ display:inline-block; width:10px; height:10px; border-radius:50%; margin-right:.4rem; }}
html body .stApp .m3k-hero .d1 {{ background:#B8F53A; }} html body .stApp .m3k-hero .d2 {{ background:#F5A524; }}
html body .stApp .m3k-hero .nota {{ color:#8E949A; font-size:.82rem; }}
html body .stApp .m3k-hero .der {{ display:grid; gap:.7rem; align-content:center; }}
html body .stApp .m3k-hero .mini {{ background:rgba(255,255,255,.04); border:1px solid #2A2C2E; border-radius:14px; padding:.8rem 1rem; }}
html body .stApp .m3k-hero .mini .v2 {{ font-size:1.6rem; font-weight:800; letter-spacing:-.02em; margin:.1rem 0; }}
html body .stApp .m3k-hero .mini small {{ color:#8E949A; }}
html body .stApp .m3k-hero .mini.malo {{ border-color:rgba(255,99,99,.45); }} html body .stApp .m3k-hero .mini.malo .v2 {{ color:#FF7A7A; }}
html body .stApp .m3k-hero .mini.ok .v2 {{ color:#B8F53A; }}
@media (max-width: 640px) {{
  html body .stApp .m3k-hero {{ grid-template-columns:1fr; padding:1.05rem 1rem; border-radius:16px; }}
  html body .stApp .m3k-hero .v {{ font-size:2.15rem; }}
  html body .stApp .m3k-hero .der {{ grid-template-columns:1fr 1fr; }}
  html body .stApp .m3k-hero .mini {{ padding:.65rem .75rem; }} html body .stApp .m3k-hero .mini .v2 {{ font-size:1.2rem; }}
}}
/* ===== Cartera de préstamos: tarjetas ===== */
html body .stApp .m3k-creds {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(300px,1fr)); gap:.9rem; margin:.4rem 0 1rem; }}
html body .stApp .m3k-cred {{ background:linear-gradient(180deg,#151617,#101112); border:1px solid #242628; border-radius:16px; padding:1rem 1.1rem; transition:transform .15s ease, border-color .15s ease; }}
html body .stApp .m3k-cred:hover {{ transform:translateY(-2px); border-color:#3A3F32; }}
html body .stApp .m3k-cred.sel {{ border-color:#B8F53A; box-shadow:0 0 0 1px rgba(184,245,58,.35); }}
html body .stApp .m3k-cred .cab {{ display:flex; justify-content:space-between; align-items:center; gap:.5rem; }}
html body .stApp .m3k-cred .cab b {{ font-size:1.02rem; }}
html body .stApp .m3k-cred .sub {{ color:#8E949A; font-size:.8rem; margin:.15rem 0 .6rem; }}
html body .stApp .m3k-cred .saldo {{ display:flex; align-items:baseline; gap:.5rem; margin-bottom:.4rem; }}
html body .stApp .m3k-cred .saldo small {{ color:#8E949A; font-size:.75rem; text-transform:uppercase; letter-spacing:.06em; }}
html body .stApp .m3k-cred .saldo span {{ font-size:1.7rem; font-weight:800; letter-spacing:-.02em; }}
html body .stApp .m3k-cred .pie {{ display:flex; justify-content:space-between; gap:.5rem; font-size:.8rem; color:#9AA0A6; margin-top:.35rem; }}
html body .stApp .m3k-cred .pie b {{ color:#E6E8EA; font-weight:600; }}
@media (max-width: 640px) {{
  html body .stApp .m3k-creds {{ grid-template-columns:1fr; gap:.7rem; }}
  html body .stApp [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stVerticalBlock"] {{ gap:.55rem; }}
  html body .stApp [data-testid="stVerticalBlockBorderWrapper"] {{ padding:.1rem; }}
}}
/* ===== Movimiento: rápido, con curva de salida marcada y sin animar lo que se ve muchas veces al día ===== */
html body .stApp {{ --salida:cubic-bezier(.23,1,.32,1); }}
html body .stApp .m3k-kpi, html body .stApp .m3k-dia, html body .stApp .m3k-cred, html body .stApp .m3k-hero, html body .stApp .m3k-panel {{ animation-duration:.2s !important; animation-delay:0s !important; animation-timing-function:var(--salida) !important; }}
html body .stApp .m3k-kpi, html body .stApp .m3k-modo, html body .stApp .m3k-cred, html body .stApp .stButton button {{ transition-property:transform, box-shadow, border-color, background-color; transition-duration:.18s; transition-timing-function:var(--salida); }}
html body .stApp .stButton button:active, html body .stApp [data-testid="stFormSubmitButton"] button:active {{ transform:scale(.97); transition-duration:.08s; }}
@media (hover:none) {{
  html body .stApp .m3k-kpi:hover, html body .stApp .m3k-modo:hover, html body .stApp .m3k-cred:hover {{ transform:none; box-shadow:none; }}
}}
@media (prefers-reduced-motion: reduce) {{
  html body .stApp *, html body .stApp *::before, html body .stApp *::after {{ transition-duration:.01ms !important; }}
}}
/* ===== Fluidez: la página no se apaga ni parpadea al actualizarse ===== */
/* Streamlit atenúa el contenido mientras recalcula; se mantiene nítido y la carga se indica con una línea fina arriba */
html body .stApp [data-stale="true"], html body .stApp [data-stale="true"] * {{ opacity:1 !important; transition:none !important; }}
html body .stApp [data-testid="stStatusWidget"] {{ display:none !important; }}
@keyframes m3k-carga {{ from {{ transform:translateX(-100%); }} to {{ transform:translateX(100%); }} }}
html body .stApp[data-teststate="running"]::after {{ content:""; position:fixed; top:0; left:0; right:0; height:2px; z-index:99999; background:linear-gradient(90deg,transparent,#B8F53A,transparent); animation:m3k-carga .9s ease-in-out infinite; pointer-events:none; }}
@media (prefers-reduced-motion: reduce) {{ html body .stApp[data-teststate="running"]::after {{ animation:none; background:#B8F53A; opacity:.6; }} }}
/* listas desplegables: los nombres largos se ven completos en vez de cortarse */
html body [data-baseweb="popover"] li[role="option"], html body [data-baseweb="popover"] li[role="option"] * {{ white-space:normal !important; overflow:visible !important; text-overflow:clip !important; }}
html body [data-baseweb="popover"] li[role="option"] {{ line-height:1.35; padding-top:.55rem; padding-bottom:.55rem; }}
html body .stApp [data-baseweb="select"] [data-testid="stSelectboxVirtualDropdown"], html body .stApp [data-baseweb="select"] div[value] {{ white-space:normal; }}
/* desplazamiento y selección */
html body .stApp [data-testid="stMain"] {{ scroll-behavior:smooth; overscroll-behavior:contain; }}
html body .stApp ::selection {{ background:rgba(184,245,58,.3); }}
@media (max-width: 640px) {{
  /* objetivos táctiles de al menos 44 px */
  html body .stApp [data-testid="stCheckbox"] label, html body .stApp [data-testid="stToggle"] label {{ min-height:44px; align-items:center; }}
  html body .stApp [data-baseweb="input"] input, html body .stApp [data-baseweb="select"] > div {{ min-height:46px; }}
  html body .stApp [data-testid="stNumberInput"] button {{ min-width:44px; }}
  html body .stApp [data-testid="stExpander"] summary {{ min-height:48px; }}
  html body .stApp .block-container {{ padding-bottom:6.5rem; }}
}}
/* ===== Tarjetas contenedoras: borde suave y fondo propio (reemplazan el borde blanco por defecto) ===== */
html body .stApp [class*="st-key-tarj_"] {{ background:linear-gradient(180deg,#141516,#101112); border:1px solid #25282A; border-radius:16px; padding:1rem 1.15rem; margin-bottom:.15rem; transition:border-color .18s cubic-bezier(.23,1,.32,1); }}
html body .stApp [class*="st-key-tarj_"]:hover {{ border-color:#34382E; }}
html body .stApp [class*="st-key-tarj_cuota_"] {{ padding:.7rem 1rem; }}
html body .stApp [class*="st-key-tarj_cuota_"] [data-testid="stCheckbox"] label p {{ white-space:nowrap; }}
html body .stApp [class*="st-key-tarj_cuota_"]:has(input:checked) {{ border-color:#B8F53A; background:linear-gradient(180deg,#182010,#11160B); }}
html body .stApp [class*="st-key-tarj_cob_"] {{ padding:.75rem 1rem; }}
/* Botón «Cobrar» de la cobranza: el texto nunca se parte en varias líneas */
html body .stApp [class*="st-key-tarj_cob_"] .stButton button {{ white-space:nowrap; min-width:6.5rem; padding-left:.6rem; padding-right:.6rem; }}
html body .stApp [class*="st-key-tarj_cob_"] .stButton button p {{ white-space:nowrap; }}
/* Cobranza: «Recordar por WhatsApp» en su propio renglón, alineado a la izquierda */
html body .stApp [class*="st-key-tarj_cob_"] .m3k-recordar {{ display:table; margin:.4rem 0 0; }}
@media (min-width: 641px) {{
  html body .stApp [class*="st-key-tarj_cob_"] [data-testid="stColumn"] {{ flex:2 1 0 !important; min-width:0; }}
  html body .stApp [class*="st-key-tarj_cob_"] [data-testid="stColumn"]:nth-child(2) {{ flex:3 1 0 !important; }}
  html body .stApp [class*="st-key-tarj_cob_"] [data-testid="stColumn"]:last-child {{ flex:0 0 auto !important; width:auto !important; }}
  /* Pestañas y filtros (Caja, Resultados, Préstamos, Clientes…): cada botón del ancho de su texto, en una sola línea */
  html body .stApp [class*="st-key-pestfila_"] [data-testid="stHorizontalBlock"] {{ flex-wrap:wrap; gap:.6rem; }}
  html body .stApp [class*="st-key-pestfila_"] [data-testid="stColumn"] {{ flex:0 0 auto !important; width:auto !important; min-width:7.5rem; }}
  html body .stApp [class*="st-key-pestfila_"] [data-testid="stColumn"]:last-child {{ display:none; }}
  html body .stApp [class*="st-key-pestfila_"] .stButton button {{ padding-left:1.1rem; padding-right:1.1rem; }}
  html body .stApp [class*="st-key-pestfila_"] .stButton button p {{ white-space:nowrap !important; }}
  /* Subtítulo del encabezado: termina antes de la foto para que se lea bien */
  html body .stApp .m3k-cab p {{ max-width:30rem; text-wrap:pretty; }}
  /* Dona: algo más compacta para que montos y porcentajes quepan en la tarjeta */
  html body .stApp .m3k-dona {{ gap:.8rem; }}
  html body .stApp .m3k-dona svg {{ width:130px; height:130px; }}
  html body .stApp .m3k-dona li {{ grid-template-columns:10px minmax(0,1fr) auto auto; gap:.45rem; }}
}}
/* Celular: las pestañas y filtros van en fila (se acomodan en 1-2 renglones) en vez de un botón por renglón */
@media (max-width: 640px) {{
  html body .stApp [class*="st-key-pestfila_"] [data-testid="stHorizontalBlock"] {{ flex-direction:row !important; flex-wrap:wrap !important; gap:.45rem !important; }}
  html body .stApp [class*="st-key-pestfila_"] [data-testid="stColumn"] {{ flex:1 1 auto !important; width:auto !important; min-width:0 !important; }}
  html body .stApp [class*="st-key-pestfila_"] [data-testid="stColumn"]:last-child {{ display:none !important; }}
  html body .stApp [class*="st-key-pestfila_"] .stButton button {{ min-height:40px; padding:.35rem .75rem; }}
  html body .stApp [class*="st-key-pestfila_"] .stButton button p {{ white-space:nowrap !important; font-size:.88rem; }}
  /* Registrar cobro: Vencidas / Próxima / Todas en una fila */
  html body .stApp .st-key-atajos_cobro [data-testid="stHorizontalBlock"] {{ flex-direction:row !important; flex-wrap:nowrap !important; gap:.4rem !important; }}
  html body .stApp .st-key-atajos_cobro [data-testid="stColumn"] {{ flex:1 1 0 !important; width:auto !important; min-width:0 !important; }}
  html body .stApp .st-key-atajos_cobro .stButton button {{ min-height:40px; padding:.35rem .4rem; }}
  html body .stApp .st-key-atajos_cobro .stButton button p {{ white-space:nowrap !important; font-size:.85rem; }}
  /* Cada cuota en 2 renglones: [casilla · monto] y [fecha · estado] */
  html body .stApp [class*="st-key-tarj_cuota_"] [data-testid="stHorizontalBlock"] {{ flex-direction:row !important; flex-wrap:wrap !important; gap:.35rem .6rem !important; }}
  html body .stApp [class*="st-key-tarj_cuota_"] [data-testid="stColumn"] {{ width:auto !important; min-width:0 !important; }}
  html body .stApp [class*="st-key-tarj_cuota_"] [data-testid="stColumn"]:nth-child(1) {{ flex:1 1 55% !important; order:1; }}
  html body .stApp [class*="st-key-tarj_cuota_"] [data-testid="stColumn"]:nth-child(4) {{ flex:1 1 35% !important; order:2; }}
  html body .stApp [class*="st-key-tarj_cuota_"] [data-testid="stColumn"]:nth-child(2) {{ flex:1 1 55% !important; order:3; }}
  html body .stApp [class*="st-key-tarj_cuota_"] [data-testid="stColumn"]:nth-child(3) {{ flex:1 1 35% !important; order:4; text-align:right; }}
}}
html body .stApp .num, html body .stApp .m3k-hero .v, html body .stApp .m3k-hero .v2, html body .stApp .m3k-kpi .v, html body .stApp .m3k-cred .saldo span {{ font-feature-settings:"tnum" 1, "ss01" 1; }}
/* ===== Iconos de línea (un solo juego) ===== */
html body .stApp svg.svg {{ width:1.1em; height:1.1em; vertical-align:-.17em; flex:none; }}
html body .stApp .m3k-cab .ico, html body .stApp .m3k-kpi .ic, html body .stApp .m3k-vacio .gran, html body .stApp .m3k-simula .gran, html body .stApp .m3k-modo .ico {{ color:#10210A; display:flex; align-items:center; justify-content:center; }}
html body .stApp .m3k-cab .ico svg.svg, html body .stApp .m3k-vacio .gran svg.svg, html body .stApp .m3k-simula .gran svg.svg {{ width:56%; height:56%; vertical-align:baseline; stroke-width:1.9; }}
html body .stApp .m3k-kpi .ic svg.svg, html body .stApp .m3k-modo .ico svg.svg {{ width:58%; height:58%; vertical-align:baseline; }}
html body .stApp .m3k-simula li svg.svg {{ color:#B8F53A; margin-right:.2rem; }}
/* ===== Barra inferior del celular: indicador que se desliza entre pantallas ===== */
@media (max-width: 640px) {{
  html body .stApp [class*="st-key-barra_movil"] {{ --i:3; }}
  html body .stApp [class*="st-key-barra_movil"] {{ background-image:linear-gradient(#B8F53A,#B8F53A) !important; background-repeat:no-repeat !important; background-size:calc((100% - .5rem) / 4) 3px !important; background-position:calc(var(--i) * 33.333%) 0 !important; transition:background-position .32s cubic-bezier(.77,0,.175,1); }}
  html body .stApp [class*="st-key-barra_movil"]:has([data-testid="stColumn"]:nth-child(1) a[aria-current="page"]) {{ --i:0; }}
  html body .stApp [class*="st-key-barra_movil"]:has([data-testid="stColumn"]:nth-child(2) a[aria-current="page"]) {{ --i:1; }}
  html body .stApp [class*="st-key-barra_movil"]:has([data-testid="stColumn"]:nth-child(3) a[aria-current="page"]) {{ --i:2; }}
  html body .stApp [class*="st-key-barra_movil"] a[data-testid="stPageLink-NavLink"][aria-current="page"]::before {{ display:none !important; }}
  html body .stApp [class*="st-key-barra_movil"] a[data-testid="stPageLink-NavLink"], html body .stApp [class*="st-key-barra_movil"] [data-testid="stPopover"] button {{ transition:color .2s cubic-bezier(.23,1,.32,1), background-color .2s cubic-bezier(.23,1,.32,1); }}
}}

/* animación extra: escalonado, pulsación, desplegables, avisos */
@keyframes m3k-abre {{ from {{ opacity:0; transform:translateY(-6px); }} to {{ opacity:1; transform:none; }} }}
@keyframes m3k-aviso {{ from {{ opacity:0; transform:translateX(18px); }} to {{ opacity:1; transform:none; }} }}
[class*="st-key-tarj_"] {{ animation:m3k-subir .28s cubic-bezier(.23,1,.32,1) both; }}
[class*="st-key-tarj_"]:nth-of-type(2) {{ animation-delay:.04s; }} [class*="st-key-tarj_"]:nth-of-type(3) {{ animation-delay:.08s; }}
[class*="st-key-tarj_"]:nth-of-type(4) {{ animation-delay:.12s; }} [class*="st-key-tarj_"]:nth-of-type(n+5) {{ animation-delay:.16s; }}
.m3k-kpi:nth-child(2) {{ animation-delay:.04s; }} .m3k-kpi:nth-child(3) {{ animation-delay:.08s; }} .m3k-kpi:nth-child(4) {{ animation-delay:.12s; }}
.stButton button:active, .stFormSubmitButton button:active, .stDownloadButton button:active {{ transform:scale(.97) !important; }}
[data-testid="stExpander"] details[open] > div {{ animation:m3k-abre .22s cubic-bezier(.23,1,.32,1) both; }}
[data-testid="stPopoverBody"], [data-baseweb="popover"] > div {{ animation:m3k-abre .18s cubic-bezier(.23,1,.32,1) both; }}
/* Menú «Más» del celular: fondo oscuro como el resto de la app (vive fuera de .stApp y salía en blanco) */
html body [data-testid="stPopoverBody"] {{ background:#161617 !important; border:1px solid #2A2A2D !important; border-radius:16px !important; box-shadow:0 18px 40px rgba(0,0,0,.55) !important; padding:.5rem !important; }}
html body [data-testid="stPopoverBody"] a, html body [data-testid="stPopoverBody"] a * {{ color:#F4F4F2 !important; -webkit-text-fill-color:#F4F4F2 !important; text-decoration:none !important; }}
html body [data-testid="stPopoverBody"] a {{ border-radius:10px; padding:.55rem .7rem !important; }}
html body [data-testid="stPopoverBody"] a:hover, html body [data-testid="stPopoverBody"] a:active {{ background:#252527 !important; }}
html body [data-testid="stPopoverBody"] button {{ background:#1F1F21 !important; border:1px solid #38383C !important; color:#F4F4F2 !important; }}
html body [data-testid="stPopoverBody"] button * {{ color:#F4F4F2 !important; }}
@media (max-width: 640px) {{
  /* se abre justo encima del botón «Más» de la barra inferior */
  html body [data-testid="stPopoverBody"] {{ position:fixed !important; top:auto !important; left:auto !important; right:10px !important; bottom:78px !important; transform:none !important; }}
}}
[data-testid="stToast"], [data-testid="stAlert"] {{ animation:m3k-aviso .25s cubic-bezier(.23,1,.32,1) both; }}
@media (hover:hover) {{ [class*="st-key-tarj_"]:hover {{ transform:translateY(-1px); transition:transform .2s ease; }} }}

/* luz y movimiento: foco que sigue al puntero, barrido de luz, brillo al enfocar */
@keyframes m3k-barrido {{ from {{ left:-55%; }} to {{ left:125%; }} }}
.m3k-hero, [class*="st-key-tarj_"], .m3k-kpi, .m3k-panel {{ position:relative; }}
.m3k-hero {{ overflow:hidden; }}
.m3k-hero::after {{ content:""; position:absolute; top:0; bottom:0; width:38%; left:-55%; pointer-events:none;
  background:linear-gradient(100deg, rgba(255,255,255,0), rgba(255,255,255,.07), rgba(255,255,255,0)); transform:skewX(-18deg);
  animation:m3k-barrido .9s .35s cubic-bezier(.23,1,.32,1) both; }}
[data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="textarea"] {{ transition:box-shadow .2s ease, border-color .2s ease; }}
[data-baseweb="input"]:focus-within, [data-baseweb="select"]:focus-within > div, [data-baseweb="textarea"]:focus-within {{
  box-shadow:0 0 0 3px rgba(184,245,58,.18) !important; }}
@media (hover:hover) {{
  .m3k-hero::before, [class*="st-key-tarj_"]::before, .m3k-kpi::before, .m3k-panel::before {{ content:""; position:absolute; inset:0;
    border-radius:inherit; pointer-events:none; opacity:0; transition:opacity .3s ease; z-index:1;
    background:radial-gradient(280px circle at var(--mx,50%) var(--my,50%), rgba(184,245,58,.075), rgba(184,245,58,0) 70%); }}
  .m3k-hero::before {{ background:radial-gradient(360px circle at var(--mx,50%) var(--my,50%), rgba(76,141,255,.16), rgba(76,141,255,0) 70%); }}
  .m3k-hero:hover::before, [class*="st-key-tarj_"]:hover::before, .m3k-kpi:hover::before, .m3k-panel:hover::before {{ opacity:1; }}
  [class*="st-key-tarj_"]:hover, .m3k-kpi:hover {{ box-shadow:0 8px 26px rgba(0,0,0,.35), 0 0 0 1px rgba(184,245,58,.22); }}
  .stButton button[kind="primary"]:hover, .stFormSubmitButton button[kind="primary"]:hover, .stFormSubmitButton button[kind="primaryFormSubmit"]:hover {{
    box-shadow:0 0 0 3px rgba(184,245,58,.16), 0 8px 24px rgba(184,245,58,.28) !important; transform:translateY(-1px); }}
}}

/* luz global, barrido periódico y resplandor del menú */
@keyframes m3k-barrido-ciclo {{ 0% {{ left:-55%; }} 13% {{ left:125%; }} 100% {{ left:125%; }} }}
@keyframes m3k-pulso-menu {{ 0%,100% {{ box-shadow:inset 0 1px 0 rgba(255,255,255,.14), 0 0 0 1px rgba(184,245,58,.35), 0 0 14px rgba(184,245,58,.22); }}
  50% {{ box-shadow:inset 0 1px 0 rgba(255,255,255,.14), 0 0 0 1px rgba(184,245,58,.55), 0 0 26px rgba(184,245,58,.45); }} }}
html body .stApp [data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] {{ animation:m3k-pulso-menu 3.6s ease-in-out infinite; }}
.m3k-hero, [class*="st-key-tarj_"], .m3k-kpi {{ overflow:hidden; }}
.m3k-hero::after {{ animation:m3k-barrido-ciclo 8s .35s cubic-bezier(.23,1,.32,1) infinite; }}
[class*="st-key-tarj_"]::after, .m3k-kpi::after {{ content:""; position:absolute; top:0; bottom:0; width:34%; left:-55%; pointer-events:none; z-index:1;
  background:linear-gradient(100deg, rgba(255,255,255,0), rgba(255,255,255,.055), rgba(255,255,255,0)); transform:skewX(-18deg);
  animation:m3k-barrido-ciclo 9s 2s cubic-bezier(.23,1,.32,1) infinite; }}
[class*="st-key-tarj_"]:nth-of-type(even)::after, .m3k-kpi:nth-child(even)::after {{ animation-delay:5.5s; }}
[class*="st-key-tarj_"]:nth-of-type(3n)::after, .m3k-kpi:nth-child(3n)::after {{ animation-delay:7.5s; }}
@media (hover:hover) {{
  .stApp::after {{ content:""; position:fixed; inset:0; pointer-events:none; z-index:2;
    background:radial-gradient(520px circle at var(--gx,-400px) var(--gy,-400px), rgba(76,141,255,.085), rgba(76,141,255,0) 70%); }}
}}

/* ventanas flotantes */
@keyframes m3k-ventana {{ from {{ opacity:0; transform:translateY(14px) scale(.98); }} to {{ opacity:1; transform:none; }} }}
[data-testid="stDialog"] div[role="dialog"] {{ border-radius:18px !important; border:1px solid #2A2A2D; box-shadow:0 24px 60px rgba(0,0,0,.55);
  animation:m3k-ventana .25s cubic-bezier(.23,1,.32,1) both; }}
[data-testid="stDialog"] > div {{ backdrop-filter:blur(3px); }}

/* ventanas flotantes: tema oscuro propio (el cuadro vive fuera de .stApp y no hereda sus colores) */
[data-testid="stDialog"] div[role="dialog"] {{ background:#0C1322 !important; border-color:#1F2B47 !important; }}
[data-testid="stDialog"] [data-testid="stDialogTitle"], [data-testid="stDialog"] div[role="dialog"] h1, [data-testid="stDialog"] div[role="dialog"] h2 {{ color:#F4F4F2 !important; }}
[data-testid="stDialog"] div[role="dialog"] button[aria-label="Close"], [data-testid="stDialog"] div[role="dialog"] button[aria-label="Close"] svg {{ color:#D4D4D8 !important; fill:#D4D4D8 !important; }}
[data-testid="stDialog"] label, [data-testid="stDialog"] label *, [data-testid="stDialog"] [data-testid="stWidgetLabel"] * {{ color:#E4E4E7 !important; }}
[data-testid="stDialog"] [data-testid="stCaptionContainer"], [data-testid="stDialog"] [data-testid="stCaptionContainer"] * {{ color:#A8B0C2 !important; }}
[data-testid="stDialog"] [data-testid="stExpander"] summary, [data-testid="stDialog"] [data-testid="stExpander"] summary * {{ color:#E4E4E7 !important; }}
[data-testid="stDialog"] [data-testid="stExpander"] {{ border-color:#1F2B47 !important; }}
[data-testid="stDialog"] .m3k-recibo {{ zoom:.82; max-width:none; }}
[data-testid="stDialog"] [data-testid="stDownloadButton"] button {{ background:#16223C !important; color:#F4F4F2 !important; border:1px solid #2B3A5F !important; }}
[data-testid="stDialog"] [data-testid="stDownloadButton"] button * {{ color:#F4F4F2 !important; }}
[data-testid="stDialog"] [class*="st-key-wa_chat"] a {{ background:#16223C !important; color:#F4F4F2 !important; border:1px solid #2B3A5F !important; box-shadow:none !important; }}
[data-testid="stDialog"] [class*="st-key-wa_chat"] a * {{ background:transparent !important; color:#F4F4F2 !important; border:0 !important; box-shadow:none !important; outline:0 !important; }}
[data-testid="stDialog"] [class*="st-key-wa_chat"] > div, [data-testid="stDialog"] [class*="st-key-wa_chat"] [data-testid="stElementContainer"] {{ background:transparent !important; border:0 !important; padding:0 !important; box-shadow:none !important; }}
[data-testid="stDialog"] [data-testid="stFormSubmitButton"] button, [data-testid="stDialog"] [data-testid="stFormSubmitButton"] button * {{ color:#0A1A05 !important; }}

/* ventanas flotantes: fondo oscuro garantizado (la base del tema es clara y el cuadro vive fuera de .stApp) */
[data-testid="stDialog"] [role="dialog"], [data-baseweb="modal"] [role="dialog"], [data-testid="stDialog"] [data-baseweb="modal"] > div > div,
[data-testid="stDialog"] [data-testid="stDialogContent"] {{ background:#0C1322 !important; background-color:#0C1322 !important; color:#E4E4E7; }}
[data-testid="stDialog"] :is(h1,h2,h3,header,[data-testid="stDialogTitle"]), [data-testid="stDialog"] :is(h1,h2,h3) * {{ color:#F4F4F2 !important; background:transparent !important; }}
[data-testid="stDialog"] [role="dialog"] button[aria-label="Close"] {{ background:transparent !important; color:#D4D4D8 !important; }}
[data-testid="stDialog"] [role="dialog"] button[aria-label="Close"] * {{ color:#D4D4D8 !important; fill:#D4D4D8 !important; }}
[data-testid="stDialog"] [data-testid="stMarkdownContainer"] :is(p,strong,li) {{ color:#E4E4E7; }}
[data-testid="stDialog"] .m3k-recibo, [data-testid="stDialog"] .m3k-recibo * {{ color:#0A1A05 !important; background-color:transparent; }}
[data-testid="stDialog"] .m3k-recibo {{ background:#F4F4F2 !important; }}
[data-testid="stDialog"] .m3k-recibo .anul {{ color:#B3261E !important; }}
[data-testid="stDialog"] [data-testid="stCaptionContainer"] * {{ color:#B6BED0 !important; }}
/* ===== Inicio: figura a la derecha del banner, solo en pantallas anchas ===== */
.m3k-hero .fig {{ display:none; }}
@media (min-width: 1100px) {{
  html body .stApp .m3k-hero.con-fig {{ grid-template-columns:minmax(0,1.5fr) minmax(0,1fr) 210px; }}
  html body .stApp .m3k-hero.con-fig .fig {{ display:block; position:absolute; right:1.4rem; bottom:0; height:calc(100% - .4rem); width:auto; z-index:1;
    filter:drop-shadow(0 10px 24px rgba(0,0,0,.55)); pointer-events:none; transform-origin:50% 100%; animation:m3k-respira-fig 6s ease-in-out infinite; }}
}}
@keyframes m3k-respira-fig {{ 0%, 100% {{ transform:scale(1); }} 50% {{ transform:scale(1.02); }} }}
@media (prefers-reduced-motion: reduce) {{ html body .stApp .m3k-hero .fig {{ animation:none !important; }} }}

/* botones de guardar con estados: resorte al tocar, círculo con spinner al procesar, verde con check al terminar */
@keyframes m3k-gira {{ to {{ transform:rotate(360deg); }} }}
@keyframes m3k-pop {{ 0% {{ transform:scale(.82); }} 60% {{ transform:scale(1.07); }} 100% {{ transform:scale(1); }} }}
@keyframes m3k-flota-entra {{ from {{ opacity:0; transform:translateX(-50%) translateY(14px) scale(.7); }} to {{ opacity:1; transform:translateX(-50%) scale(1); }} }}
@keyframes m3k-flota-sale {{ to {{ opacity:0; transform:translateX(-50%) translateY(10px) scale(.96); }} }}
[data-testid="stElementContainer"]:has(.m3k-ok) {{ display:none !important; }}
.st-key-cobro_registrar button, .st-key-np_confirmar button, [data-testid="stFormSubmitButton"] button {{
  position:relative; transition:width .38s cubic-bezier(.34,1.3,.64,1), min-width .38s cubic-bezier(.34,1.3,.64,1), height .3s ease, padding .3s ease,
  background-color .25s ease, border-color .25s ease, box-shadow .25s ease, transform .35s cubic-bezier(.34,1.56,.64,1) !important; }}
.st-key-cobro_registrar button:active, .st-key-np_confirmar button:active, [data-testid="stFormSubmitButton"] button:active {{ transform:scale(.95) !important; }}
.st-key-cobro_registrar button.m3k-carga, .st-key-np_confirmar button.m3k-carga, [data-testid="stFormSubmitButton"] button.m3k-carga {{
  display:flex !important; width:54px !important; min-width:54px !important; max-width:54px !important; height:54px !important; padding:0 !important;
  margin-inline:auto !important; border-radius:999px !important; pointer-events:none; }}
button.m3k-carga > *, button.m3k-exito > * {{ opacity:0 !important; transition:opacity .15s ease; }}
button.m3k-carga::after {{ content:""; position:absolute; inset:0; margin:auto; width:22px; height:22px; border-radius:50%;
  border:3px solid rgba(10,26,5,.25); border-top-color:#0A1A05; animation:m3k-gira .7s linear infinite; }}
button.m3k-exito {{ background:#2FD07A !important; border-color:#2FD07A !important; box-shadow:0 0 0 3px rgba(47,208,122,.22), 0 8px 24px rgba(47,208,122,.35) !important;
  animation:m3k-pop .42s cubic-bezier(.34,1.56,.64,1) both; }}
button.m3k-exito::after {{ content:"✓"; position:absolute; inset:0; display:grid; place-items:center; font-size:1.55rem; font-weight:800; color:#06240F; }}
.m3k-ok-flota {{ position:fixed; left:50%; bottom:30px; z-index:2147483000; display:flex; align-items:center; gap:.6rem; max-width:90vw;
  background:#2FD07A; color:#06240F; font:700 .95rem Inter, system-ui, sans-serif; padding:.7rem 1.2rem; border-radius:999px;
  box-shadow:0 10px 30px rgba(47,208,122,.38); animation:m3k-flota-entra .45s cubic-bezier(.34,1.56,.64,1) both, m3k-flota-sale .3s 2.3s ease forwards; }}
.m3k-ok-flota b {{ display:grid; place-items:center; width:24px; height:24px; border-radius:50%; background:#06240F; color:#2FD07A; font-size:.9rem; }}
@media (max-width: 640px) {{ .m3k-ok-flota {{ bottom:96px; }} }}

/* tablero de Resultados en horizontal: 6 cifras en una fila y los gráficos en una fila ancha */
.st-key-tablero_kpis .m3k-kpis {{ grid-template-columns:repeat(auto-fit,minmax(168px,1fr)); }}
.m3k-panelera {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(300px,1fr)); gap:.85rem; margin:.2rem 0 1.1rem; align-items:stretch; }}
.m3k-panelera .m3k-panel {{ margin:0; min-width:0; }}
@media (min-width: 1250px) {{ .m3k-panelera {{ grid-template-columns:repeat(4,minmax(0,1fr)); }} }}
.m3k-panelera .m3k-dona {{ flex-direction:column; align-items:center; gap:.6rem; }}
.m3k-panelera .m3k-dona ul {{ width:100%; }}
.m3k-panelera .m3k-cascada .fila {{ grid-template-columns:1fr auto; row-gap:.3rem; }}
.m3k-panelera .m3k-cascada .fila .pista {{ grid-column:1 / -1; grid-row:2; }}
.m3k-panelera .m3k-cascada .fila b {{ text-align:right; }}

/* tablero ampliado: flechas de comparación, avisos, curva, calendario */
.m3k-kpi .dl {{ display:inline-block; margin:.15rem 0 .1rem; padding:.08rem .5rem; border-radius:99px; font-size:.74rem; font-weight:700; white-space:nowrap; }}
.m3k-kpi .dl.sube {{ background:rgba(126,220,106,.16); color:#8CE87A; }} .m3k-kpi .dl.baja {{ background:rgba(255,90,74,.16); color:#FF8A7C; }}
.m3k-kpi .dl.igual {{ background:rgba(160,170,190,.16); color:#B6BED0; }}
.m3k-kpi.heroe .dl {{ background:rgba(6,36,15,.18); color:#06240F; }}
.m3k-alertas {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:.6rem; margin:.1rem 0 1rem; }}
.m3k-alertas .al {{ display:flex; align-items:center; gap:.65rem; padding:.7rem .9rem; border-radius:12px; border-left:4px solid #2B3A5F; line-height:1.3; }}
.m3k-alertas .al i {{ font-style:normal; font-size:1.25rem; flex:none; }}
.m3k-alertas .al span {{ min-width:0; overflow-wrap:anywhere; }}
.m3k-alertas .al.malo {{ border-left-color:#FF5A4A; }} .m3k-alertas .al.aviso {{ border-left-color:#F2B84B; }} .m3k-alertas .al.ok {{ border-left-color:#7EDC6A; }}
.m3k-alertas .al {{ font-size:.88rem; font-weight:600; border:1px solid #2B3A5F; background:#111A2E; color:#E4E4E7; }}
.m3k-alertas .al.malo {{ border-color:rgba(255,90,74,.55); background:rgba(255,90,74,.10); color:#FFB3AA; }}
.m3k-alertas .al.aviso {{ border-color:rgba(242,184,75,.55); background:rgba(242,184,75,.10); color:#F6D58F; }}
.m3k-alertas .al.ok {{ border-color:rgba(126,220,106,.5); background:rgba(126,220,106,.10); color:#A8EE9A; }}
html body .stApp .m3k-alertas .al {{ border:1px solid #2B3A5F; border-left:5px solid #5B8DEF; background:#111A2E; color:#E4E4E7; }}
html body .stApp .m3k-alertas .al.malo {{ border-color:rgba(255,90,74,.45); border-left:5px solid #FF5A4A; background:rgba(255,90,74,.12); color:#FFD0CA; }}
html body .stApp .m3k-alertas .al.aviso {{ border-color:rgba(242,184,75,.45); border-left:5px solid #F2B84B; background:rgba(242,184,75,.12); color:#F6D58F; }}
html body .stApp .m3k-alertas .al.ok {{ border-color:rgba(126,220,106,.45); border-left:5px solid #7EDC6A; background:rgba(126,220,106,.10); color:#A8EE9A; }}
.m3k-ejex {{ display:flex; justify-content:space-between; font-size:.72rem; color:#9AA3B8; margin-top:.15rem; }}
.m3k-panel .leyenda {{ display:flex; flex-wrap:wrap; gap:.4rem 1rem; margin-top:.5rem; font-size:.82rem; color:#B6BED0; }}
.m3k-panel .leyenda i {{ display:inline-block; width:10px; height:10px; border-radius:50%; margin-right:.35rem; vertical-align:-1px; }}
.m3k-cal {{ display:grid; grid-template-columns:repeat(7,minmax(0,1fr)); gap:6px; }}
.m3k-cal .cab {{ text-align:center; font-size:.74rem; color:#9AA3B8; text-transform:uppercase; letter-spacing:.06em; padding-bottom:.15rem; }}
.m3k-cal .dia {{ position:relative; min-height:58px; border-radius:10px; border:1px solid #1F2B47; background:#0F1830; padding:.3rem .45rem; display:flex; flex-direction:column; justify-content:space-between;
  transition:transform .2s cubic-bezier(.23,1,.32,1), border-color .2s ease; }}
.m3k-cal .dia.vacio {{ border:0; background:transparent; }} .m3k-cal .dia.dom {{ opacity:.45; }}
.m3k-cal .dia b {{ font-size:.78rem; color:#C9D0E0; }} .m3k-cal .dia .m {{ font-size:.8rem; font-weight:700; color:#F4F4F2; text-align:right; }}
.m3k-cal .dia.hoy {{ border-color:#B8F53A; box-shadow:0 0 0 1px rgba(184,245,58,.45); }}
.m3k-cal .dia .p {{ position:absolute; top:7px; right:7px; width:8px; height:8px; border-radius:50%; background:#FF5A4A; box-shadow:0 0 8px rgba(255,90,74,.7); }}
@media (hover:hover) {{ .m3k-cal .dia:not(.vacio):hover {{ transform:translateY(-2px); border-color:#4C8DFF; }} }}
.m3k-panelera.uno {{ grid-template-columns:minmax(0,1fr); }}
@media (max-width: 640px) {{ .m3k-cal .dia {{ min-height:44px; padding:.2rem .3rem; }} .m3k-cal .dia .m {{ font-size:.66rem; }} }}

.m3k-panelera .ancho2 {{ grid-column:1 / -1; min-width:0; }}
@media (min-width: 1250px) {{ .m3k-panelera .ancho2 {{ grid-column:span 2; }} }}
.m3k-panelera .ancho2 .m3k-panel {{ height:100%; }}
.m3k-panel .sub {{ font-size:.78rem; text-transform:uppercase; letter-spacing:.06em; color:#9AA3B8; margin:.4rem 0 .3rem; }}
.m3k-calres {{ display:flex; flex-wrap:wrap; gap:.4rem 1.4rem; margin:.1rem 0 .7rem; font-size:.85rem; color:#9AA3B8; }}
.m3k-calres b {{ color:#F4F4F2; font-size:1rem; }} .m3k-calres .v b {{ color:#7EDC6A; }} .m3k-calres .r b {{ color:#FF7A6B; }}
.m3k-cal .dia {{ min-height:72px; gap:.1rem; justify-content:flex-start; }}
.m3k-cal .dia .l {{ font-size:.72rem; font-weight:700; line-height:1.25; }}
.m3k-cal .dia .l.cob {{ color:#F4F4F2; }} .m3k-cal .dia .l.atr {{ color:#FF9A8D; }} .m3k-cal .dia .l.ven {{ color:#9AA3B8; font-weight:500; }}
.m3k-cal .dia .tip {{ display:none; position:absolute; z-index:30; bottom:calc(100% + 8px); left:50%; transform:translateX(-50%); min-width:170px; padding:.6rem .75rem; border-radius:10px; background:#0A1020; border:1px solid #4C8DFF; box-shadow:0 10px 28px rgba(0,0,0,.55); text-align:left; white-space:nowrap; }}
.m3k-cal .dia .tip.izq {{ left:0; transform:none; }} .m3k-cal .dia .tip.der {{ left:auto; right:0; transform:none; }}
.m3k-cal .dia .tip strong {{ grid-column:1 / -1; display:block; color:#F4F4F2; margin-bottom:.3rem; font-size:.85rem; }}
.m3k-cal .dia .tip em {{ display:block; font-style:normal; font-size:.78rem; color:#9AA3B8; }}
.m3k-cal .dia .tip u {{ display:block; text-align:right; text-decoration:none; font-size:.85rem; font-weight:700; color:#F4F4F2; }}
.m3k-cal .dia .tip .v {{ color:#7EDC6A; }} .m3k-cal .dia .tip .r {{ color:#FF7A6B; }} .m3k-cal .dia .tip br {{ display:none; }}
.m3k-cal .dia .tip u::after {{ content:""; display:block; }}
@media (hover:hover) {{ .m3k-cal .dia:hover .tip {{ display:grid; grid-template-columns:auto auto; gap:.15rem .9rem; }} .m3k-cal .dia:hover {{ z-index:20; }} }}
.m3k-panel:has(.m3k-cal) {{ overflow:visible; }}
.m3k-calres .r, .m3k-cal ~ .leyenda .r {{ color:#FF9A8D; }}
@media (max-width: 640px) {{ .m3k-cal .dia {{ min-height:56px; }} .m3k-cal .dia .l {{ font-size:.58rem; }} .m3k-cal .dia .tip {{ display:none !important; }} }}
/* acento de color por tema en los paneles del tablero */
.m3k-panel {{ --ac:#6CC4E8; }}
.m3k-panel.tp-ok {{ --ac:#7EDC6A; }} .m3k-panel.tp-info {{ --ac:#6CC4E8; }} .m3k-panel.tp-proy {{ --ac:#9B7BFF; }}
.m3k-panel.tp-aviso {{ --ac:#F2B84B; }} .m3k-panel.tp-malo {{ --ac:#FF7A6B; }}
.m3k-panel[class*="tp-"] {{ border-top:3px solid var(--ac); background:linear-gradient(180deg, color-mix(in srgb, var(--ac) 9%, #111A2E) 0%, #111A2E 55%); }}
.m3k-panel[class*="tp-"] .t {{ color:var(--ac); }}
/* medidores circulares, listas y fichas del tablero (variedad frente a tantas barras) */
.m3k-anillo {{ width:var(--t,150px); height:var(--t,150px); border-radius:50%; margin:.2rem auto .5rem; display:grid; place-items:center; background:conic-gradient(var(--c,#7EDC6A) calc(var(--p,0) * 1%), #252A3A 0); }}
.m3k-anillo .n {{ width:76%; height:76%; border-radius:50%; background:#111A2E; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; line-height:1.15; }}
.m3k-anillo .n b {{ font-size:calc(var(--t,150px) * .19); color:#F4F4F2; }} .m3k-anillo .n small {{ font-size:.7rem; color:#9AA3B8; }}
.m3k-anillo.mini .n b {{ font-size:.82rem; }}
.m3k-centro {{ text-align:center; font-size:.9rem; color:#C9D0E0; margin:.15rem 0; }} .m3k-centro b {{ color:#F4F4F2; }}
.m3k-pastel {{ display:flex; align-items:center; gap:.9rem; margin-bottom:.4rem; }} .m3k-pastel .m3k-anillo {{ flex:none; margin:0; }}
.m3k-pastel .n b {{ font-size:.82rem !important; }}
.m3k-reparto-lista {{ list-style:none; margin:0; padding:0; flex:1; min-width:0; }}
.m3k-reparto-lista li {{ display:grid; grid-template-columns:10px 1fr auto auto; gap:.45rem; align-items:center; padding:.2rem 0; font-size:.85rem; }}
.m3k-reparto-lista li i {{ width:10px; height:10px; border-radius:50%; }} .m3k-reparto-lista li em {{ font-style:normal; color:#9AA3B8; font-size:.75rem; min-width:2.2rem; text-align:right; }}
.m3k-top {{ list-style:none; margin:0; padding:0; }}
.m3k-top li {{ display:grid; grid-template-columns:1.2rem 12px 1fr auto; gap:.6rem; align-items:center; padding:.55rem 0; border-bottom:1px solid #1F2B47; }}
.m3k-top li:last-child {{ border-bottom:0; }} .m3k-top .pos {{ color:#6B7590; font-weight:700; font-size:.85rem; }}
.m3k-top .sem {{ width:12px; height:12px; border-radius:50%; }} .m3k-top .n {{ min-width:0; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }}
.m3k-top .n small {{ display:block; font-size:.76rem; }} .m3k-top b {{ white-space:nowrap; }}
.m3k-fichas {{ display:grid; gap:.55rem; }}
.m3k-fichas .ficha {{ display:flex; align-items:center; gap:.8rem; padding:.55rem .7rem; border:1px solid #1F2B47; border-radius:12px; background:rgba(255,255,255,.02); }}
.m3k-fichas .m3k-anillo {{ flex:none; margin:0; }} .m3k-fichas .d {{ display:flex; flex-direction:column; min-width:0; }}
.m3k-fichas .nom {{ font-size:.78rem; color:#9AA3B8; text-transform:uppercase; letter-spacing:.05em; }} .m3k-fichas .d b {{ font-size:1.25rem; color:#7EDC6A; }} .m3k-fichas small {{ color:#9AA3B8; font-size:.74rem; }}
.m3k-fichas .d b em {{ font-style:normal; font-size:.8rem; font-weight:500; color:#9AA3B8; }}
/* Nuevo préstamo: los botones de las tarjetas no se parten en dos líneas y todos miden lo mismo */
.st-key-tarj_pago button, .st-key-tarj_entrega button {{ white-space:nowrap; min-height:2.6rem; }}
.st-key-tarj_pago button p, .st-key-tarj_entrega button p {{ white-space:nowrap; }}
/* Nuevo préstamo: resumen compacto tipo recibo (una cuota destacada y dos renglones) */
.m3k-recibo {{ border:1px solid #1F2B47; border-radius:14px; overflow:hidden; background:#111A2E; margin:.2rem 0 .8rem; }}
.m3k-recibo .gran {{ background:linear-gradient(135deg,#B8F53A,#8FD81F); color:#0C1322; padding:.7rem 1rem; display:flex; flex-direction:column; }}
.m3k-recibo .gran span {{ font-size:.74rem; text-transform:uppercase; letter-spacing:.06em; font-weight:700; opacity:.8; }}
.m3k-recibo .gran b {{ font-size:1.9rem; line-height:1.15; }} .m3k-recibo .gran small {{ font-size:.78rem; opacity:.8; }}
.m3k-recibo .fila {{ display:flex; justify-content:space-between; align-items:center; gap:.8rem; padding:.55rem 1rem; border-top:1px solid #1F2B47; }}
.m3k-recibo .fila span {{ display:block; font-size:.9rem; color:#F4F4F2; }} .m3k-recibo .fila small {{ display:block; font-size:.74rem; color:#9AA3B8; }}
.m3k-recibo .fila b {{ font-size:1.2rem; color:#F4F4F2; white-space:nowrap; }} .m3k-recibo .fila b.ok {{ color:#7EDC6A; }}
html body .stApp .m3k-recibo .fila small, html body .stApp .m3k-recibo .gran small {{ font-size:.82rem; }}
html body .stApp .m3k-recibo .fila small {{ color:#C9D0E0; }}
html body .stApp .m3k-recibo .gran small {{ color:#1B2A0A; opacity:.85; }}
/* Nuevo préstamo: los 10 atajos de monto caben de 5 en 5 en la tarjeta del paso 1 */
.st-key-atajos button {{ padding-left:.2rem; padding-right:.2rem; white-space:nowrap; min-width:0; }}
.st-key-atajos button p {{ font-size:.82rem; white-space:nowrap; }}
/* Atajos de monto: los 10 botones iguales (mismo alto y ancho), más pequeños */
html body .stApp .st-key-atajos button {{ height:2rem; min-height:2rem; padding:0 .1rem; width:100%; }}
html body .stApp .st-key-atajos button p {{ font-size:.74rem; line-height:1; white-space:nowrap; margin:0; }}
html body .stApp .st-key-atajos [data-testid="stHorizontalBlock"] {{ gap:.35rem; }}
.st-key-tarj_cliente [data-testid="stHorizontalBlock"] {{ align-items:flex-start; }}
.st-key-tarj_cliente [data-testid="stNumberInput"] label p {{ margin:0; line-height:1.4; }}
/* ===== Ventana «Registrar cobro» (vive fuera de .stApp: lleva sus propios colores) ===== */
[data-testid="stDialog"] [data-baseweb="input"], [data-testid="stDialog"] [data-baseweb="base-input"], [data-testid="stDialog"] input, [data-testid="stDialog"] [data-baseweb="select"] > div {{ background:#111A2E !important; color:#F4F4F2 !important; border-color:#2B3A5F !important; }}
[data-testid="stDialog"] [data-testid="stNumberInput"] button {{ background:#16223C !important; color:#F4F4F2 !important; border-color:#2B3A5F !important; }}
[data-testid="stDialog"] [data-testid="stNumberInput"] button * {{ color:#F4F4F2 !important; fill:#F4F4F2 !important; }}
[data-testid="stDialog"] .stButton button[kind="secondary"] {{ background:#16223C !important; border:1px solid #2B3A5F !important; color:#F4F4F2 !important; }}
[data-testid="stDialog"] .stButton button[kind="secondary"] * {{ color:#F4F4F2 !important; }}
[data-testid="stDialog"] .stButton button[kind="primary"] {{ background:#B8F53A !important; border:1px solid #B8F53A !important; }}
[data-testid="stDialog"] .stButton button[kind="primary"] *, [data-testid="stDialog"] .stButton button[kind="primary"] p {{ color:#0A1A05 !important; font-weight:700; }}
[data-testid="stDialog"] .stButton button:disabled {{ opacity:.45; }}
[data-testid="stDialog"] [class*="st-key-mp_"][class*="__"] button {{ padding-left:.25rem !important; padding-right:.25rem !important; }}
[data-testid="stDialog"] [class*="st-key-mp_"][class*="__"] button p {{ white-space:nowrap !important; font-size:.82rem !important; }}
[data-testid="stDialog"] [class*="st-key-mp_"][class*="__"] button > div {{ gap:.25rem; flex-wrap:nowrap; }}
[data-testid="stDialog"] [class*="st-key-tarj_cuota_"] {{ background:#111A2E; border:1px solid #1F2B47; border-radius:12px; padding:.6rem .9rem; margin-bottom:.4rem; }}
[data-testid="stDialog"] [class*="st-key-tarj_cuota_"]:has(input:checked) {{ border-color:#B8F53A; background:#16200F; }}
[data-testid="stDialog"] [class*="st-key-tarj_cuota_"] [data-testid="stCheckbox"] label p {{ white-space:nowrap; font-weight:600; }}
[data-testid="stDialog"] [class*="st-key-tarj_cuota_"] small {{ color:#9AA6C0; }}
[data-testid="stDialog"] [class*="st-key-cobro_resumen"] {{ background:#111A2E; border:1px solid #1F2B47; border-radius:14px; padding:.9rem 1rem; }}
[data-testid="stDialog"] .m3k-fila {{ background:#0C1322; border:1px solid #1F2B47; border-left:4px solid var(--tono, #1F2B47); color:#E4E4E7; }}
[data-testid="stDialog"] .m3k-fila small {{ color:#9AA6C0; }}
[data-testid="stDialog"] .m3k-pagadas {{ background:#111A2E; border:1px solid #1F2B47; color:#B8F53A; border-radius:8px; padding:.45rem .8rem; font-size:.85rem; margin:.2rem 0 .6rem; }}
[data-testid="stDialog"] .st-key-atajos_cobro button {{ min-height:36px; padding:.25rem .5rem; }}
[data-testid="stDialog"] .st-key-atajos_cobro button p {{ white-space:nowrap; font-size:.82rem; }}
@media (max-width: 640px) {{
  [data-testid="stDialog"] [class*="st-key-tarj_cuota_"] [data-testid="stHorizontalBlock"] {{ flex-direction:row !important; flex-wrap:wrap !important; gap:.3rem .6rem !important; }}
  [data-testid="stDialog"] [class*="st-key-tarj_cuota_"] [data-testid="stColumn"] {{ width:auto !important; min-width:0 !important; }}
  [data-testid="stDialog"] [class*="st-key-tarj_cuota_"] [data-testid="stColumn"]:nth-child(1) {{ flex:1 1 55% !important; order:1; }}
  [data-testid="stDialog"] [class*="st-key-tarj_cuota_"] [data-testid="stColumn"]:nth-child(4) {{ flex:1 1 35% !important; order:2; }}
  [data-testid="stDialog"] [class*="st-key-tarj_cuota_"] [data-testid="stColumn"]:nth-child(2) {{ flex:1 1 55% !important; order:3; }}
  [data-testid="stDialog"] [class*="st-key-tarj_cuota_"] [data-testid="stColumn"]:nth-child(3) {{ flex:1 1 35% !important; order:4; text-align:right; }}
  [data-testid="stDialog"] .st-key-atajos_cobro [data-testid="stHorizontalBlock"] {{ flex-direction:row !important; flex-wrap:nowrap !important; gap:.4rem !important; }}
  [data-testid="stDialog"] .st-key-atajos_cobro [data-testid="stColumn"] {{ flex:1 1 0 !important; width:auto !important; min-width:0 !important; }}
}}
/* Inicio: botones de cobro por adelantado, compactos */
html body .stApp .st-key-cobro_adelantado button {{ white-space:nowrap; padding-left:.5rem; padding-right:.5rem; min-height:38px; }}
html body .stApp .st-key-cobro_adelantado button p {{ white-space:nowrap; font-size:.82rem; overflow:hidden; text-overflow:ellipsis; }}

/* Ventana «Registrar cobro»: todos los textos en claro (los montos y «Medio de pago» salían oscuros sobre fondo oscuro) */
[data-testid="stDialog"] [data-testid="stMarkdownContainer"], [data-testid="stDialog"] [data-testid="stMarkdownContainer"] :is(div,span,b,strong,p) {{ color:#E8ECF5; }}
[data-testid="stDialog"] [data-testid="stMarkdownContainer"] small {{ color:#A8B3CC; }}
[data-testid="stDialog"] .num {{ color:#F4F6FB; }}
[data-testid="stDialog"] [class*="st-key-tarj_cuota_"] .num {{ color:#F4F6FB; font-weight:700; }}
[data-testid="stDialog"] [class*="st-key-cobro_resumen"] [data-testid="stMarkdownContainer"] > div:first-child {{ color:#C9D0E0; }}
[data-testid="stDialog"] [data-testid="stToggle"] label, [data-testid="stDialog"] [data-testid="stToggle"] label * {{ color:#E8ECF5 !important; }}
/* ===== Celular: ajustes de Inicio, calendario, Nuevo préstamo y ventana de cobro (solo en celular) ===== */
[data-testid="stDialog"] label, [data-testid="stDialog"] [data-testid="stWidgetLabel"] {{ background:transparent !important; }}
@media (max-width: 640px) {{
  /* cifras del tablero: sin textos cortados */
  html body .stApp .m3k-kpi {{ padding:.75rem .8rem; }}
  html body .stApp .m3k-kpi .e {{ font-size:.66rem; padding-right:2.1rem; line-height:1.3; }}
  html body .stApp .m3k-kpi .v {{ font-size:1.3rem; }}
  html body .stApp .m3k-kpi .ic {{ width:30px; height:30px; top:.55rem; right:.55rem; font-size:1rem; }}
  html body .stApp .m3k-kpi .dl {{ white-space:normal; font-size:.66rem; border-radius:10px; line-height:1.3; }}
  html body .stApp .m3k-kpi .nota {{ font-size:.72rem; line-height:1.35; }}
  /* calendario: solo el monto en cada día (el color dice si está pagado, atrasado o por pagar) */
  html body .stApp .m3k-cal .dia .l i {{ display:none; }}
  html body .stApp .m3k-cal .dia .l {{ font-size:.7rem; }}
  html body .stApp .m3k-cal .dia .l.cob::before {{ content:"✓ "; }}
  /* accesos directos de Inicio en una sola fila */
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-qa_"]) {{ flex-direction:row !important; flex-wrap:nowrap !important; gap:.35rem !important; }}
  html body .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [class*="st-key-qa_"]) > [data-testid="stColumn"] {{ flex:1 1 0 !important; min-width:0 !important; width:auto !important; }}
  html body .stApp [class*="st-key-qa_"] button {{ padding:.35rem .3rem; min-height:40px; }}
  html body .stApp [class*="st-key-qa_"] button p {{ font-size:.74rem; white-space:nowrap; }}
  html body .stApp [class*="st-key-qa_"] button [data-testid="stIconMaterial"] {{ display:none; }}
  /* cobro por adelantado: de dos en dos */
  html body .stApp .st-key-cobro_adelantado [data-testid="stHorizontalBlock"] {{ flex-direction:row !important; flex-wrap:wrap !important; gap:.4rem !important; }}
  html body .stApp .st-key-cobro_adelantado [data-testid="stColumn"] {{ flex:1 1 calc(50% - .4rem) !important; min-width:0 !important; width:auto !important; }}
  html body .stApp .st-key-cobro_adelantado button [data-testid="stIconMaterial"] {{ display:none; }}
  /* Nuevo préstamo: los 10 atajos de monto, 5 por fila y del mismo tamaño */
  html body .stApp .st-key-atajos [data-testid="stHorizontalBlock"] {{ flex-direction:row !important; flex-wrap:nowrap !important; gap:.3rem !important; margin-bottom:.3rem; }}
  html body .stApp .st-key-atajos [data-testid="stColumn"] {{ flex:1 1 0 !important; min-width:0 !important; width:auto !important; }}
  html body .stApp .st-key-atajos button p {{ font-size:.7rem; }}
  /* ventana de cobro: medios de pago en una fila, botones sin partir el texto */
  [data-testid="stDialog"] [data-testid="stHorizontalBlock"]:has([class*="st-key-mp_"]) {{ flex-direction:row !important; flex-wrap:nowrap !important; gap:.35rem !important; }}
  [data-testid="stDialog"] [data-testid="stHorizontalBlock"]:has([class*="st-key-mp_"]) > [data-testid="stColumn"] {{ flex:1 1 0 !important; min-width:0 !important; width:auto !important; }}
  [data-testid="stDialog"] [class*="st-key-mp_"][class*="__"] button p {{ font-size:.74rem !important; }}
  [data-testid="stDialog"] [class*="st-key-mp_"][class*="__"] button p::before {{ width:18px !important; height:18px !important; margin-right:.3rem !important; vertical-align:-4px !important; }}
  [data-testid="stDialog"] [class*="st-key-mp_"][class*="__"] button [data-testid="stIconMaterial"] {{ display:none; }}
  [data-testid="stDialog"] .st-key-atajos_cobro button [data-testid="stIconMaterial"] {{ display:none; }}
  [data-testid="stDialog"] .st-key-atajos_cobro button p {{ font-size:.78rem; }}
  [data-testid="stDialog"] [data-testid="stVerticalBlock"] {{ gap:.6rem; }}
  /* barra inferior: pantalla activa resaltada */
  html body .stApp [class*="st-key-barra_movil"] a[data-activo="1"] {{ color:#B8F53A !important; background:rgba(184,245,58,.10) !important; border-radius:12px; }}
}}
/* Celular: el cuadro «Te deben, con interés» ocupa todo el ancho de la banda */
@media (max-width: 640px) {{
  html body .stApp .m3k-hero .der {{ grid-template-columns:1fr; width:100%; }}
  html body .stApp .m3k-hero .mini {{ width:100%; box-sizing:border-box; padding:.8rem 1rem; text-align:left; }}
  html body .stApp .m3k-hero .mini .v2 {{ font-size:1.5rem; }}
}}
/* flecha de comparación con el mes anterior: puede ocupar dos líneas para que se lea completa */
html body .stApp .m3k-kpi .dl {{ white-space:normal; line-height:1.3; border-radius:10px; padding:.2rem .55rem; }}
/* Ganancia acumulada: montos en el eje y frase de resultado */
.m3k-lin {{ position:relative; }}
.m3k-lin .y {{ position:absolute; left:2px; font-size:.66rem; color:#9AA3B8; transform:translateY(-110%); pointer-events:none; }}
.m3k-lin-res {{ margin-top:.6rem; font-size:.9rem; color:#C9D0E0; line-height:1.45; }}
.m3k-lin-res b {{ color:#F4F6FB; }}
/* Prestado y cobrado por mes: dos barras por mes */
.m3k-pares {{ display:grid; gap:.9rem; align-items:stretch; height:200px; padding-top:1.4rem; border-bottom:1px solid #1F2B47; margin-bottom:.6rem; }}
.m3k-pares .mes {{ display:flex; flex-direction:column; justify-content:flex-end; height:100%; min-width:0; }}
.m3k-pares .par {{ display:flex; align-items:flex-end; justify-content:center; gap:.3rem; flex:1; }}
.m3k-pares .bp {{ position:relative; width:42%; max-width:46px; border-radius:6px 6px 0 0; animation:m3k-subir .3s cubic-bezier(.23,1,.32,1) both; }}
.m3k-pares .bp.pre {{ background:#6CC4E8; }} .m3k-pares .bp.cob {{ background:#7EDC6A; }}
.m3k-pares .bp.cero {{ height:2px; background:#2A3A5E; }}
.m3k-pares .bp span {{ position:absolute; top:-1.15rem; left:50%; transform:translateX(-50%); font-size:.74rem; font-weight:700; color:#E8ECF5; white-space:nowrap; }}
.m3k-pares .mes .rot {{ position:static; text-align:center; font-size:.74rem; color:#9AA3B8; margin-top:.3rem; }}
.m3k-pares .mes.act .rot {{ color:#F4F6FB; font-weight:700; }}
@media (min-width: 1250px) {{ .m3k-panelera.tres {{ grid-template-columns:repeat(3,minmax(0,1fr)); }} }}
/* ── Tarjetas con anillo de avance ── */
.m3k-kpi .ic.anillo {{ background:transparent !important; box-shadow:none !important; width:54px; height:54px; top:.6rem; right:.7rem; border-radius:0; }}
.m3k-kpi .ic.anillo svg {{ position:absolute; inset:0; width:100%; height:100%; transform:rotate(-90deg); }}
.m3k-kpi .ic.anillo circle {{ fill:none; stroke-width:6; }}
.m3k-kpi .ic.anillo .fo {{ stroke:rgba(255,255,255,.12); }}
.m3k-kpi .ic.anillo .ar {{ stroke:var(--tono, #7EDC6A); stroke-linecap:round; stroke-dasharray:150.8; stroke-dashoffset:calc(150.8 * (1 - var(--p) / 100));
  animation:m3k-anillo 1.2s cubic-bezier(.23,1,.32,1) both; filter:drop-shadow(0 0 3px var(--tono, #7EDC6A)); }}
.m3k-kpi .ic.anillo b {{ position:absolute; inset:0; display:flex; align-items:center; justify-content:center; font-size:.74rem; font-weight:700; color:#E8ECF5; }}
.m3k-kpi.heroe .ic.anillo {{ background:transparent !important; }}
.m3k-kpi.heroe .ic.anillo .fo {{ stroke:rgba(10,26,5,.22); }} .m3k-kpi.heroe .ic.anillo .ar {{ stroke:#0A1A05; filter:none; }}
.m3k-kpi.heroe .ic.anillo b {{ color:#0A1A05; }}
@keyframes m3k-anillo {{ from {{ stroke-dashoffset:150.8; }} }}
@media (max-width: 640px) {{ html body .stApp .m3k-kpi .ic.anillo {{ width:42px; height:42px; top:.5rem; right:.5rem; }}
  html body .stApp .m3k-kpi .ic.anillo b {{ font-size:.62rem; }} }}
@media (prefers-reduced-motion: reduce) {{ .m3k-kpi .ic.anillo .ar {{ animation:none; }} }}
/* ── Minibarras en tarjetas, barras del ranking y tablero en una sola pantalla ── */
.m3k-top .barra {{ grid-column:3 / -1; height:7px; border-radius:6px; background:#1B2A4D; overflow:hidden; margin-top:-.15rem; }}
.m3k-top .barra i {{ display:block; height:100%; border-radius:6px; transform-origin:left; animation:m3k-barra-x 1s cubic-bezier(.23,1,.32,1) var(--d,0s) both; }}
@keyframes m3k-barra-x {{ from {{ transform:scaleX(0); }} }}
@media (prefers-reduced-motion: reduce) {{ .m3k-top .barra i {{ animation:none; }} }}
@media (min-width: 641px) {{
  .st-key-tab_cal .m3k-panel {{ min-height:592px; margin:0; }}
  .st-key-tab_cal .m3k-cal .dia {{ min-height:52px; }}
  .st-key-tab_cal .m3k-cal {{ gap:5px; }}
  .st-key-tab_rank .m3k-panel {{ height:288px; overflow:auto; margin:0; }}
  .st-key-tab_rank .m3k-top li {{ padding:.4rem 0; row-gap:.2rem; }}
  .st-key-tablero_kpis .m3k-kpis {{ margin-bottom:.6rem; }}
  .st-key-tablero_kpis .m3k-kpi {{ padding-top:.75rem; padding-bottom:.75rem; }}
  .st-key-tab_cols [data-testid="stVerticalBlock"] {{ gap:1rem; }}
}}
/* ── Calendario ordenado: resumen en 4 casillas, próximo cobro y días de la semana próxima ── */
.st-key-tab_cal .m3k-calres {{ display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:.5rem; margin:.1rem 0 .6rem; }}
.st-key-tab_cal .m3k-calres span {{ display:flex; flex-direction:column; gap:.1rem; padding:.4rem .6rem; border-radius:10px; background:#0F1830; border:1px solid #1F2B47; font-size:.72rem; text-transform:uppercase; letter-spacing:.04em; color:#9AA3B8; }}
.st-key-tab_cal .m3k-calres b {{ font-size:1.02rem; text-transform:none; letter-spacing:0; }}
.m3k-prox {{ display:flex; align-items:center; flex-wrap:wrap; gap:.3rem .9rem; margin:0 0 .7rem; padding:.5rem .75rem; border-radius:10px;
  background:linear-gradient(135deg,rgba(124,108,240,.28),rgba(124,108,240,.08)); border:1px solid rgba(124,108,240,.55); font-size:.88rem; }}
.m3k-prox span:first-child {{ color:#C9C2FF; font-weight:600; }} .m3k-prox b {{ color:#F4F4F2; }}
.m3k-prox em {{ margin-left:auto; font-style:normal; font-size:.76rem; font-weight:700; padding:.1rem .6rem; border-radius:99px; background:#7C6CF0; color:#fff; }}
.m3k-cal .dia.pronto {{ background:linear-gradient(135deg,#2A3A78,#5B4FD0) !important; border-color:#7C6CF0; }}
.m3k-cal .dia.hoy.pronto {{ border-color:#B8F53A; box-shadow:0 0 0 1px rgba(184,245,58,.6); }}
.m3k-cal .dia .l.pro {{ color:#E4E0FF; font-weight:700; }}
.m3k-cal ~ .leyenda .p7 {{ color:#C9C2FF; }} .m3k-cal ~ .leyenda .p7 i {{ display:inline-block; width:9px; height:9px; border-radius:50%; margin-right:.3rem; }}
.m3k-cal ~ .leyenda {{ display:flex; flex-wrap:wrap; gap:.3rem 1rem; margin-top:.6rem; }}
.st-key-descargar_tablero {{ margin-top:1rem; }}
@media (max-width: 640px) {{ .st-key-tab_cal .m3k-calres {{ grid-template-columns:repeat(2,minmax(0,1fr)); }} .m3k-prox em {{ margin-left:0; }} }}
/* ── Inicio: una sola banda (título + billetes + capital + figura) y el bloque «Por cobrar» ── */
html body .stApp .m3k-hero.una {{ grid-template-columns:minmax(0,1fr); gap:.9rem; align-items:center; padding:1rem 1.3rem; margin:.2rem 0 1rem; border-bottom:2px solid #B8F53A;
  background:linear-gradient(120deg,#14233f,#0E1730 62%,#16301f); }}
html body .stApp .m3k-hero.una .bg {{ position:absolute; left:min(9%,120px); top:0; bottom:0; width:min(34%,400px); background-image:{_BANNER}; background-size:cover; background-position:right center; pointer-events:none; z-index:0;
  -webkit-mask-image:linear-gradient(90deg, transparent 0%, rgba(0,0,0,.30) 32%, #000 62%, #000 74%, transparent 100%); mask-image:linear-gradient(90deg, transparent 0%, rgba(0,0,0,.30) 32%, #000 62%, #000 74%, transparent 100%); opacity:.8; }}
html body .stApp .m3k-hero.una > .tit, html body .stApp .m3k-hero.una > .izq {{ position:relative; z-index:1; }}
html body .stApp .m3k-hero.una .tit {{ display:flex; align-items:center; gap:.8rem; }}
html body .stApp .m3k-hero.una .tit .ico {{ width:48px; height:48px; border-radius:13px; flex:none; background:#B8F53A; color:#10210A; display:flex; align-items:center; justify-content:center; font-size:1.5rem;
  box-shadow:0 0 0 4px rgba(184,245,58,.14), 0 0 22px rgba(184,245,58,.25); }}
html body .stApp .m3k-hero.una .tit .marca {{ font-size:.66rem; letter-spacing:.1em; text-transform:uppercase; color:#B8F53A; font-weight:700; }}
html body .stApp .m3k-hero.una .tit h1 {{ font-size:1.35rem; line-height:1.2; margin:0; padding:0; text-shadow:0 1px 8px rgba(8,14,30,.9); }}
html body .stApp .m3k-hero.una .tit p {{ margin:.1rem 0 0; color:#B6BED0; font-size:.85rem; }}
html body .stApp .m3k-hero.una .v {{ font-size:2.1rem; margin:.15rem 0 .5rem; }}
html body .stApp .m3k-hero.una .leyenda {{ margin:.5rem 0 0; font-size:.85rem; }}
@media (min-width: 760px) {{ html body .stApp .m3k-hero.una {{ grid-template-columns:minmax(0,1fr) minmax(0,1.4fr); gap:1.4rem; }} }}
@media (min-width: 1100px) {{ html body .stApp .m3k-hero.una.con-fig {{ grid-template-columns:minmax(0,1fr) minmax(0,1.3fr) 200px; }}
  html body .stApp .m3k-hero.una.con-fig .fig {{ height:calc(100% + .6rem); bottom:-.3rem; right:1.2rem; }} }}
@media (max-width: 640px) {{ html body .stApp .m3k-hero.una .bg {{ left:auto; right:0; bottom:auto; height:64px; width:60%; opacity:.5; }}
  html body .stApp .m3k-hero.una {{ padding:.8rem .9rem; gap:.7rem; }} html body .stApp .m3k-hero.una .v {{ font-size:1.8rem; }}
  html body .stApp .m3k-hero.una .tit .ico {{ width:40px; height:40px; font-size:1.25rem; }} html body .stApp .m3k-hero.una .tit h1 {{ font-size:1.15rem; }} }}

html body .stApp .st-key-por_cobrar {{ background:linear-gradient(160deg,#121C36,#0E1730); border:1px solid #22325A; border-radius:14px; padding:.8rem 1rem 1rem; margin:0 0 .6rem; gap:.6rem; }}
.pc-cab {{ display:flex; justify-content:space-between; align-items:baseline; gap:.6rem; flex-wrap:wrap; }} .pc-cab b {{ font-size:1.05rem; }} .pc-cab span {{ font-size:.78rem; color:#8D9AB8; }}
.pc-lbl {{ font-size:.7rem; letter-spacing:.07em; text-transform:uppercase; color:#8D9AB8; margin:.1rem 0 .1rem; }}
.pc-vacio {{ color:#9AA3B8; font-size:.88rem; padding:.5rem 0; }}
.pc-pie {{ color:#8D9AB8; font-size:.84rem; }} .pc-pie b {{ color:#E8ECF5; }}
html body .stApp .st-key-por_cobrar [class*="st-key-dia_"] {{ background:#0F1830; border:1px solid #1E2D52; border-radius:10px; padding:.5rem .8rem .35rem; gap:.25rem; margin-bottom:.15rem; }}
.dia-cab {{ display:flex; align-items:baseline; gap:.7rem; flex-wrap:wrap; }} .dia-cab b {{ font-size:.95rem; }} .dia-cab span {{ color:#8D9AB8; font-size:.78rem; }}
.dia-cab strong {{ margin-left:auto; font-size:.92rem; }} .dia-cli {{ color:#C9D0E0; font-size:.88rem; }}
html body .stApp .st-key-por_cobrar [class*="st-key-dia_"] [data-testid="stHorizontalBlock"] {{ gap:.6rem; border-top:1px dashed #1E2D52; padding-top:.25rem; }}
html body .stApp .st-key-por_cobrar [class*="st-key-dia_"] button {{ min-height:34px; padding:.1rem .5rem; white-space:nowrap; }}
html body .stApp .st-key-por_cobrar [class*="st-key-dia_"] button p {{ font-size:.82rem; white-space:nowrap; }}
@media (max-width: 640px) {{
  html body .stApp .st-key-por_cobrar [class*="st-key-dia_"] [data-testid="stHorizontalBlock"] {{ flex-direction:row !important; flex-wrap:nowrap !important; align-items:center; }}
  html body .stApp .st-key-por_cobrar [class*="st-key-dia_"] [data-testid="stColumn"] {{ min-width:0 !important; width:auto !important; }}
  html body .stApp .st-key-por_cobrar [class*="st-key-dia_"] [data-testid="stColumn"]:nth-child(1) {{ flex:3 1 0 !important; }}
  html body .stApp .st-key-por_cobrar [class*="st-key-dia_"] [data-testid="stColumn"]:nth-child(2) {{ flex:2 1 0 !important; text-align:right; }}
  html body .stApp .st-key-por_cobrar [class*="st-key-dia_"] [data-testid="stColumn"]:nth-child(3) {{ flex:0 0 auto !important; }}
  html body .stApp .st-key-por_cobrar [class*="st-key-dia_"] button [data-testid="stIconMaterial"] {{ display:none; }}
}}
/* ── Por cobrar: Cobrar y Recordar por WhatsApp, del mismo tamaño y en tonos neutros ── */
html body .stApp .st-key-por_cobrar [class*="st-key-tarj_cob_"] .stButton button {{ min-height:42px; border-radius:11px; background:#16223C !important; border:1px solid #2B3A5F !important; color:#E8ECF5 !important; font-weight:600; }}
html body .stApp .st-key-por_cobrar [class*="st-key-tarj_cob_"] .stButton button p {{ color:#E8ECF5 !important; }}
html body .stApp .st-key-por_cobrar [class*="st-key-tarj_cob_"] .m3k-recordar {{ display:flex; align-items:center; justify-content:center; gap:.5rem; box-sizing:border-box; width:100%; min-height:42px; margin:0; padding:.3rem .8rem;
  border-radius:11px; background:#16223C; border:1px solid #2B3A5F; color:#E8ECF5 !important; font-size:.88rem; font-weight:600; text-decoration:none; white-space:nowrap; transition:border-color .2s, background .2s; }}
html body .stApp .st-key-por_cobrar [class*="st-key-tarj_cob_"] .m3k-recordar::before {{ content:''; width:20px; height:20px; flex:none; background:{_LOGO_WA} center / contain no-repeat; }}
@media (hover:hover) {{ html body .stApp .st-key-por_cobrar [class*="st-key-tarj_cob_"] .stButton button:hover {{ border-color:#B8F53A !important; background:#1B2A4B !important; }}
  html body .stApp .st-key-por_cobrar [class*="st-key-tarj_cob_"] .m3k-recordar:hover {{ border-color:#25D366; background:#1B2A4B; }} }}
@media (max-width: 640px) {{ html body .stApp .st-key-por_cobrar [class*="st-key-tarj_cob_"] [data-testid="stHorizontalBlock"] {{ flex-direction:row !important; flex-wrap:nowrap !important; gap:.5rem; }}
  html body .stApp .st-key-por_cobrar [class*="st-key-tarj_cob_"] [data-testid="stColumn"] {{ min-width:0 !important; width:auto !important; }}
  html body .stApp .st-key-por_cobrar [class*="st-key-tarj_cob_"] [data-testid="stColumn"]:nth-child(1) {{ flex:1 1 0 !important; }}
  html body .stApp .st-key-por_cobrar [class*="st-key-tarj_cob_"] [data-testid="stColumn"]:nth-child(2) {{ flex:1.7 1 0 !important; }}
  html body .stApp .st-key-por_cobrar [class*="st-key-tarj_cob_"] .m3k-recordar {{ font-size:.8rem; padding:.3rem .5rem; }} }}
/* ===== Arreglos de maquetación (dic 2026) ===== */
/* Tarjetas de cifras: el título y su icono (o anillo de %) comparten una fila; la cifra va debajo, a todo el ancho.
   Antes el icono flotaba en la esquina y, cuando una regla posterior quitó el margen derecho, se encimaba con la cifra. */
html body .stApp .m3k-kpi {{ padding-right:1.15rem; display:flex; flex-direction:column; }}
html body .stApp .m3k-kpi .cab {{ display:flex; align-items:center; justify-content:space-between; gap:.5rem; min-height:40px; position:relative; z-index:2; }}
html body .stApp .m3k-kpi .cab .e {{ padding-right:0; min-width:0; line-height:1.3; }}
html body .stApp .m3k-kpi .cab .ic {{ position:relative; top:auto; right:auto; flex:none; width:36px; height:36px; font-size:1.1rem; }}
html body .stApp .m3k-kpi .cab .ic.anillo {{ width:44px; height:44px; margin:-4px 0; }}
html body .stApp .m3k-kpi .cab .ic.anillo b {{ font-size:.68rem; }}
html body .stApp .m3k-kpi .v {{ position:relative; z-index:2; }}
@media (max-width: 640px) {{
  html body .stApp .m3k-kpi {{ padding-right:.8rem; }}
  html body .stApp .m3k-kpi .cab {{ min-height:32px; }}
  html body .stApp .m3k-kpi .cab .ic {{ width:30px; height:30px; font-size:1rem; }}
  html body .stApp .m3k-kpi .cab .ic.anillo {{ width:38px; height:38px; }}
  html body .stApp .m3k-kpi .cab .ic.anillo b {{ font-size:.6rem; }}
}}
/* Nuevo préstamo, paso 2: botones en fila arriba; debajo la imagen giratoria y el detalle, que se apilan si la tarjeta es angosta */
.m3k-modvista {{ container-type:inline-size; display:grid; grid-template-columns:minmax(120px,40%) minmax(0,1fr); gap:1rem; align-items:center; margin-top:.4rem; }}
.m3k-modvista .m3k-modo {{ min-width:0; }}
@container (max-width: 380px) {{ .m3k-modvista .m3k-giro {{ max-width:170px; }} }}
@supports not (container-type:inline-size) {{ .m3k-modvista {{ grid-template-columns:1fr; }} }}
.m3k-giro {{ position:relative; width:100%; max-width:220px; aspect-ratio:1; margin:0 auto; pointer-events:none; }}
.m3k-giro .anillo, .m3k-giro .puntos {{ position:absolute; inset:0; border-radius:50%; }}
.m3k-giro .anillo {{ border:2px dashed #34457A; animation:m3k-gira 60s linear infinite; }}
.m3k-giro .puntos {{ animation:m3k-gira 14s linear infinite; }}
.m3k-giro .puntos i {{ position:absolute; width:10px; height:10px; border-radius:50%; margin:-5px 0 0 -5px; box-shadow:0 0 10px currentColor; }}
.m3k-giro .puntos i:nth-child(1) {{ left:50%; top:0; background:#B8F53A; color:#B8F53A; }}
.m3k-giro .puntos i:nth-child(2) {{ left:93.3%; top:75%; background:#7C6CF0; color:#7C6CF0; }}
.m3k-giro .puntos i:nth-child(3) {{ left:6.7%; top:75%; background:#F5A524; color:#F5A524; }}
.m3k-giro .centro {{ position:absolute; inset:13%; width:74%; height:74%; border-radius:50%; object-fit:cover; background:#111A2E;
  box-shadow:0 0 0 5px rgba(124,108,240,.20), 0 0 0 11px rgba(124,108,240,.07), 0 14px 32px rgba(0,0,0,.5); animation:m3k-centro .3s cubic-bezier(.23,1,.32,1) both; }}
@keyframes m3k-centro {{ from {{ opacity:0; transform:scale(.86) rotate(-8deg); }} to {{ opacity:1; transform:none; }} }}
@media (prefers-reduced-motion: reduce) {{ .m3k-giro .anillo, .m3k-giro .puntos, .m3k-giro .centro {{ animation:none !important; }} }}
@media (max-width: 640px) {{ .m3k-modvista {{ grid-template-columns:1fr; }} .m3k-giro {{ max-width:160px; }} }}
/* Tablero: los gráficos de la derecha se estiran hasta la altura del calendario, sin dejar un hueco debajo */
@media (min-width: 641px) {{
  .st-key-tab_cols [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:has(> iframe) {{ flex:1 1 0; min-height:288px; display:flex; }}
  .st-key-tab_cols [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:has(> iframe) > iframe {{ height:100% !important; min-height:288px; }}
}}
/* Pestañas hechas con botones (modalidad, meses, entrega…): la opción elegida se ve rellena y las demás apagadas.
   Antes una regla general pintaba igual todos los botones del formulario y no se notaba cuál estaba elegida. */
html body .stApp [class*="st-key-nc_"][class*="__"] button[kind="secondary"]:not(:disabled) {{ background:#111A2E !important; border:1px solid #2C3B63 !important; }}
html body .stApp [class*="st-key-nc_"][class*="__"] button[kind="secondary"]:not(:disabled) * {{ color:#E4E8F2 !important; font-weight:500; }}
html body .stApp [class*="st-key-nc_"][class*="__"] button[kind="secondary"]:not(:disabled):hover {{ border-color:#B8F53A !important; background:#16223C !important; }}
html body .stApp [class*="st-key-nc_"][class*="__"] button[kind="primary"] {{ background:#B8F53A !important; border:1px solid #B8F53A !important; box-shadow:0 0 0 3px rgba(184,245,58,.16); }}
html body .stApp [class*="st-key-nc_"][class*="__"] button[kind="primary"] * {{ color:#0A1A05 !important; font-weight:700 !important; }}
/* Calendario del tablero: los montos del resumen no se parten en dos líneas */
.st-key-tab_cal .m3k-calres b {{ white-space:nowrap; font-size:.95rem; }}
@media (max-width: 1400px) {{ .st-key-tab_cal .m3k-calres {{ grid-template-columns:repeat(2,minmax(0,1fr)); }} }}
/* Atajos de monto: «S/1000» cabe en una línea (antes el último cero bajaba a otra línea) */
html body .stApp .st-key-atajos [class*="st-key-nc_rapido_"] button {{ padding:0 !important; overflow:visible; }}
html body .stApp .st-key-atajos [class*="st-key-nc_rapido_"] button p {{ white-space:nowrap !important; letter-spacing:-.02em; font-size:clamp(.64rem, .8vw, .74rem) !important; }}
/* Botones Diario / Semanal / Mensual: siempre en una línea; en pantallas medianas sin el icono para que quepa el texto */
html body .stApp .st-key-tarj_pago [class*="st-key-nc_"][class*="__"] button {{ padding-left:.4rem !important; padding-right:.4rem !important; min-width:0; }}
html body .stApp .st-key-tarj_pago [class*="st-key-nc_"][class*="__"] button p {{ white-space:nowrap !important; overflow:hidden; text-overflow:ellipsis; }}
@media (min-width: 641px) and (max-width: 1400px) {{ html body .stApp .st-key-tarj_pago [class*="st-key-nc_modalidad__"] button span:has(> [data-testid="stIconMaterial"]) {{ display:none; }} }}
/* Cifras de las tarjetas: el tamaño se ajusta al ancho de cada tarjeta (con la barra lateral abierta las tarjetas son más angostas),
   así «S/ 2,600.00» siempre cabe en una línea sin montarse en nada */
html body .stApp .m3k-kpi {{ container-type:inline-size; min-width:0; }}
html body .stApp .m3k-kpi .v, html body .stApp .m3k-kpi.heroe .v {{ white-space:nowrap; font-size:clamp(1rem, 12.5cqi, 1.9rem); }}
@supports not (font-size:1cqi) {{ html body .stApp .m3k-kpi .v {{ white-space:normal; }} }}
/* Calendario: si el cuadro del día es angosto (barra lateral abierta) se oculta la palabra y queda solo el monto, sin cortes de palabra */
html body .stApp .st-key-tab_cal .m3k-cal {{ container-type:inline-size; }}
.m3k-cal .dia {{ min-width:0; }} .m3k-cal .dia .l {{ white-space:nowrap; overflow:hidden; text-overflow:clip; }}
@container (max-width: 560px) {{ .m3k-cal .dia .l i {{ display:none; }} }}
/* Paso 3 «¿Cómo se entrega?»: Efectivo / Yape / Plin sin cortarse; sin icono cuando la tarjeta es angosta */
html body .stApp .st-key-tarj_entrega [class*="st-key-nc_entrega__"] button {{ padding-left:.35rem !important; padding-right:.35rem !important; min-width:0; }}
html body .stApp .st-key-tarj_entrega [class*="st-key-nc_entrega__"] button p {{ white-space:nowrap !important; font-size:clamp(.72rem, 1vw, .9rem); }}
@media (min-width: 641px) and (max-width: 1500px) {{ html body .stApp .st-key-tarj_entrega [class*="st-key-nc_entrega__"] button span:has(> [data-testid="stIconMaterial"]) {{ display:none; }} }}
/* «Cobrar» y «Recordar por WhatsApp»: si la tarjeta es angosta (barra lateral abierta) los botones pasan a dos filas en vez de encimarse */
@media (min-width: 641px) {{
  html body .stApp .st-key-por_cobrar [class*="st-key-tarj_cob_"] [data-testid="stHorizontalBlock"] {{ flex-wrap:wrap !important; gap:.5rem !important; }}
  html body .stApp .st-key-por_cobrar [class*="st-key-tarj_cob_"] [data-testid="stColumn"]:nth-child(1) {{ flex:1 1 120px !important; min-width:120px !important; }}
  html body .stApp .st-key-por_cobrar [class*="st-key-tarj_cob_"] [data-testid="stColumn"]:nth-child(2) {{ flex:1.6 1 200px !important; min-width:200px !important; }}
  html body .stApp .st-key-por_cobrar [class*="st-key-tarj_cob_"] .m3k-recordar {{ white-space:nowrap; }}
}}
/* Sin botones de Streamlit arriba (Fork, GitHub, menú de tres puntos, Deploy) ni franja de color; el botón para abrir/cerrar la barra lateral se queda */
[data-testid="stToolbarActions"], [data-testid="stAppDeployButton"], [data-testid="stMainMenu"], [data-testid="stDecoration"], [data-testid="stStatusWidget"], [data-testid="stToolbar"] a, [data-testid="stToolbar"] button:not([data-testid="stExpandSidebarButton"]) {{ display:none !important; }}
/* Teléfono: botones fáciles de tocar (mínimo 44 px) y cifras del calendario que no se cortan */
@media (max-width: 640px) {{
  html body .stApp .stButton button, html body .stApp .stDownloadButton button, html body .stApp .stFormSubmitButton button {{ min-height:44px; }}
  html body .stApp .m3k-cal .dia .m {{ font-size:.58rem; white-space:nowrap; overflow:hidden; text-overflow:clip; letter-spacing:-.02em; }}
  html body .stApp .m3k-cal .dia {{ padding:.2rem .2rem; }}
  html body .stApp .st-key-por_cobrar [class*="st-key-dia_"] [data-testid="stColumn"]:nth-child(1) {{ flex:1 1 0 !important; }}
  html body .stApp .st-key-por_cobrar [class*="st-key-dia_"] [data-testid="stColumn"]:nth-child(2) {{ flex:0 0 auto !important; }}
  html body .stApp .st-key-por_cobrar [class*="st-key-dia_"] [data-testid="stColumn"]:nth-child(3) {{ flex:0 0 auto !important; min-width:96px !important; }}
  html body .stApp .st-key-por_cobrar [class*="st-key-dia_"] .num {{ white-space:nowrap; }}
  html body .stApp .st-key-por_cobrar [class*="st-key-dia_"] button span:has(> [data-testid="stIconMaterial"]) {{ display:none; }}
  html body .stApp .st-key-por_cobrar [class*="st-key-tarj_cob_"] [data-testid="stHorizontalBlock"] {{ flex-wrap:wrap !important; }}
  html body .stApp .st-key-por_cobrar [class*="st-key-tarj_cob_"] [data-testid="stColumn"] {{ flex:1 1 100% !important; min-width:100% !important; }}
  html body .stApp [data-testid="stSidebar"] {{ max-width:86vw; }}
  html body .stApp input, html body .stApp textarea {{ font-size:16px !important; }}
}}

/* Mis préstamos: resumen arriba y una fila compacta por crédito (se abre para ver las cuotas en tabla) */
.m3k-pfres {{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:.6rem; margin:.2rem 0 .9rem; }}
.m3k-pfres > div {{ background:#141516; border:1px solid #25282A; border-radius:12px; padding:.6rem .85rem; }}
.m3k-pfres small {{ display:block; color:#8E949A; font-size:.72rem; letter-spacing:.06em; text-transform:uppercase; }}
.m3k-pfres b {{ display:block; font-size:1.45rem; font-weight:800; letter-spacing:-.02em; font-variant-numeric:tabular-nums; }}
.m3k-pfres .nota {{ color:#8E949A; font-size:.75rem; }}
.m3k-pfres .malo {{ border-color:rgba(255,122,107,.55); }} .m3k-pfres .malo b {{ color:#FF7A6B; }}
.m3k-pfs {{ display:flex; flex-direction:column; gap:.5rem; margin:.4rem 0 1rem; }}
.m3k-pf {{ background:#141516; border:1px solid #25282A; border-left:4px solid var(--c, #4A4A4F); border-radius:12px; }}
.m3k-pf[open] {{ border-color:#3A3F32; border-left-color:var(--c, #4A4A4F); }}
.m3k-pf summary {{ list-style:none; cursor:pointer; padding:.6rem .8rem; display:grid; gap:.3rem .8rem; grid-template-columns:minmax(0,1fr) auto; align-items:center; }}
.m3k-pf summary::-webkit-details-marker {{ display:none; }}
.m3k-pf .quien {{ min-width:0; }}
.m3k-pf .quien b {{ display:block; font-size:1rem; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }}
.m3k-pf .quien small {{ display:block; color:#8E949A; font-size:.76rem; }}
.m3k-pf .cuotas {{ display:flex; align-items:center; gap:.55rem; font-size:.84rem; color:#C9CDD1; }}
.m3k-pf .cuotas .m3k-barra {{ flex:1; min-width:50px; max-width:140px; }}
.m3k-pf .saldo {{ text-align:right; font-size:.8rem; color:#8E949A; }} .m3k-pf .saldo b {{ color:#F4F4F2; font-size:1rem; }}
.m3k-pf .prox {{ grid-column:1 / -1; font-size:.8rem; color:#9AA0A6; }}
.m3k-pf .atraso {{ grid-column:1 / -1; font-size:.8rem; font-weight:600; color:#FF7A6B; }}
.m3k-pf .det {{ border-top:1px solid #25282A; padding:.55rem .8rem .7rem; }}
.m3k-pf .info {{ color:#8E949A; font-size:.78rem; margin-bottom:.45rem; }}
.m3k-pf table, .m3k-tcuo table {{ width:100%; border-collapse:collapse; font-size:.84rem; }}
.m3k-pf th, .m3k-tcuo th {{ text-align:left; color:#8E949A; font-weight:600; font-size:.7rem; letter-spacing:.05em; text-transform:uppercase; padding:.25rem .3rem; }}
.m3k-pf td, .m3k-tcuo td {{ padding:.34rem .3rem; border-top:1px solid #25282A; white-space:nowrap; }}
.m3k-pf th.n, .m3k-pf td.n, .m3k-tcuo th.n, .m3k-tcuo td.n {{ text-align:right; font-variant-numeric:tabular-nums; }}
.m3k-pf tr.vencida td {{ background:rgba(255,122,107,.07); }}
@media (min-width: 900px) {{
  .m3k-pf summary {{ grid-template-columns:minmax(0,2fr) auto minmax(0,1.6fr) minmax(0,1fr) minmax(0,1.5fr); }}
  .m3k-pf .saldo {{ text-align:left; }} .m3k-pf .prox {{ grid-column:auto; }}
}}
/* Nuevo préstamo: interés fijo, montos en cuadrícula pareja, cronograma en tabla y resumen legible */
.m3k-fijo {{ display:inline-block; margin:.1rem 0 .55rem; padding:.2rem .7rem; border-radius:999px; background:rgba(184,245,58,.1); border:1px solid rgba(184,245,58,.35); color:#C9CDD1; font-size:.82rem; }}
.m3k-fijo b {{ color:#B8F53A; }}
html body .stApp .st-key-montos [data-testid="stHorizontalBlock"] {{ flex-direction:row !important; flex-wrap:nowrap !important; gap:.4rem !important; margin-bottom:.4rem; }}
html body .stApp .st-key-montos [data-testid="stColumn"] {{ flex:1 1 0 !important; min-width:0 !important; width:auto !important; }}
html body .stApp .st-key-montos button {{ min-height:44px; height:44px; padding:0 !important; width:100%; }}
html body .stApp .st-key-montos button p {{ white-space:nowrap !important; font-size:clamp(.7rem,1.5vw,.9rem) !important; font-weight:600; margin:0; letter-spacing:-.01em; }}
html body .stApp .st-key-montos button[kind="primary"] {{ background:#B8F53A !important; border-color:#B8F53A !important; }}
html body .stApp .st-key-montos button[kind="primary"] p {{ color:#0A1A05 !important; }}
html body .stApp .st-key-nc_modalidad__2 button {{ opacity:.7; }}
html body .stApp .st-key-nc_modalidad__2 button[kind="primary"] {{ opacity:1; }}
.m3k-tcuo {{ margin:.2rem 0 .3rem; }}
.m3k-tcuo td small {{ color:#8E949A; font-size:.72rem; }}
html body .stApp .m3k-recibo.sim .fila small {{ color:#B5BBC1 !important; }}
@media (max-width: 640px) {{
  html body .stApp .m3k-modvista {{ grid-template-columns:1fr; }}
  html body .stApp .m3k-modvista .m3k-giro {{ display:none; }}
}}
/* Cobros del día: resumen, filas con Cobrar y WhatsApp, y ventana de cobro que cabe en el celular */
/* alerta de cuotas vencidas, dentro de Cobros del día */
html body .stApp .st-key-alerta_venc {{ background:rgba(255,90,74,.10); border:1px solid rgba(255,90,74,.5); border-radius:12px; padding:.7rem .9rem; margin:.3rem 0 .8rem; gap:.5rem; }}
.st-key-alerta_venc .av-t {{ font-weight:700; color:#FFB3AA; font-size:1rem; }} .st-key-alerta_venc .av-s {{ color:#E8B4AE; font-size:.85rem; }}
.m3k-pfres.tres {{ grid-template-columns:repeat(2,minmax(0,1fr)); }}
.m3k-pfres.tres > div:nth-child(3) {{ grid-column:1 / -1; }}
.m3k-pfres .m3k-barra {{ margin-top:.4rem; }}
@media (min-width: 900px) {{ .m3k-pfres.tres {{ grid-template-columns:repeat(3,minmax(0,1fr)); }} .m3k-pfres.tres > div:nth-child(3) {{ grid-column:auto; }} }}
html body .stApp [class*="st-key-cob_"] {{ background:#0F1830; border:1px solid #1E2D52; border-radius:10px; padding:.55rem .75rem; margin-bottom:.45rem; }}
html body .stApp [class*="st-key-cob_"] .cob-monto {{ text-align:right; font-weight:700; font-size:1.05rem; white-space:nowrap; }}
html body .stApp [class*="st-key-cob_"] .stButton button {{ min-height:40px; white-space:nowrap; }}
html body .stApp [class*="st-key-cob_"] .stButton button p {{ white-space:nowrap; font-weight:700; }}
html body .stApp [class*="st-key-cob_"] .m3k-recordar {{ display:flex; align-items:center; justify-content:center; gap:.4rem; box-sizing:border-box; width:100%; min-height:40px; margin:0; padding:.3rem .5rem;
  border-radius:11px; background:#16223C; border:1px solid #2B3A5F; color:#E8ECF5 !important; font-size:.84rem; font-weight:600; text-decoration:none; white-space:nowrap; }}
html body .stApp [class*="st-key-cob_"] .m3k-recordar::before {{ content:''; width:18px; height:18px; flex:none; background:{_LOGO_WA} center / contain no-repeat; }}
html body .stApp [class*="st-key-cob_"] [data-testid="stColumn"]:nth-child(3) {{ min-width:5.6rem; }}
html body .stApp [class*="st-key-cob_"] [data-testid="stColumn"]:nth-child(4) {{ min-width:7.6rem; }}
html body .stApp [class*="st-key-cob_"] [data-testid="stColumn"]:nth-child(2) {{ min-width:6.2rem; }}
html body .stApp .st-key-por_cobrar [class*="st-key-dia_"] [data-testid="stColumn"]:nth-child(2) {{ min-width:5.6rem; }}
html body .stApp .st-key-por_cobrar [class*="st-key-dia_"] [data-testid="stColumn"]:nth-child(2) b {{ white-space:nowrap; }}
html body .stApp .st-key-por_cobrar [class*="st-key-dia_"] [data-testid="stColumn"]:nth-child(3) {{ min-width:6.6rem; }}
html body .stApp .st-key-por_cobrar {{ padding:1rem 1.1rem !important; }}
html body .stApp .st-key-por_cobrar .pc-cab {{ margin-bottom:.5rem; }}
html body .stApp .st-key-por_cobrar .dia-cab strong {{ padding-right:.1rem; }}
html body .stApp .st-key-por_cobrar .pc-lbl {{ margin-top:.8rem; }}
@media (min-width: 641px) {{
  html body .stApp [class*="st-key-cob_"] [data-testid="stHorizontalBlock"], html body .stApp .st-key-por_cobrar [class*="st-key-dia_"] [data-testid="stHorizontalBlock"] {{ flex-wrap:nowrap !important; }}
  html body .stApp [class*="st-key-cob_"] [data-testid="stColumn"], html body .stApp .st-key-por_cobrar [class*="st-key-dia_"] [data-testid="stColumn"] {{ min-width:0; }}
  html body .stApp [class*="st-key-cob_"] [data-testid="stColumn"]:nth-child(1) {{ flex:1 1 0 !important; }}
  html body .stApp [class*="st-key-cob_"] [data-testid="stColumn"]:nth-child(2) {{ flex:0 0 6.2rem !important; }}
  html body .stApp [class*="st-key-cob_"] [data-testid="stColumn"]:nth-child(3) {{ flex:0 0 5.6rem !important; }}
  html body .stApp [class*="st-key-cob_"] [data-testid="stColumn"]:nth-child(4) {{ flex:0 0 7.6rem !important; }}
  html body .stApp .st-key-por_cobrar [class*="st-key-dia_"] [data-testid="stColumn"]:nth-child(1) {{ flex:1 1 0 !important; }}
  html body .stApp .st-key-por_cobrar [class*="st-key-dia_"] [data-testid="stColumn"]:nth-child(2) {{ flex:0 0 5.6rem !important; text-align:right; }}
  html body .stApp .st-key-por_cobrar [class*="st-key-dia_"] [data-testid="stColumn"]:nth-child(3) {{ flex:0 0 6.6rem !important; }}
}}
@media (max-width: 640px) {{
  html body .stApp [class*="st-key-cob_"] [data-testid="stHorizontalBlock"] {{ flex-direction:row !important; flex-wrap:wrap !important; gap:.45rem .5rem !important; }}
  html body .stApp [class*="st-key-cob_"] [data-testid="stColumn"] {{ min-width:0 !important; width:auto !important; }}
  html body .stApp [class*="st-key-cob_"] [data-testid="stColumn"]:nth-child(1) {{ flex:1 1 60% !important; }}
  html body .stApp [class*="st-key-cob_"] [data-testid="stColumn"]:nth-child(2) {{ flex:0 0 auto !important; }}
  html body .stApp [class*="st-key-cob_"] [data-testid="stColumn"]:nth-child(3) {{ flex:1 1 55% !important; }}
  html body .stApp [class*="st-key-cob_"] [data-testid="stColumn"]:nth-child(4) {{ flex:0 0 auto !important; min-width:7.5rem !important; }}
  /* ventana de cobro: una sola columna; primero «Vas a cobrar» y el botón, después fecha y cuotas */
  html body [data-testid="stDialog"] [data-testid="stHorizontalBlock"]:has(.st-key-cobro_resumen) {{ flex-direction:column !important; flex-wrap:nowrap !important; gap:.8rem !important; }}
  html body [data-testid="stDialog"] [data-testid="stHorizontalBlock"]:has(.st-key-cobro_resumen) > [data-testid="stColumn"] {{ width:100% !important; min-width:100% !important; flex:0 0 auto !important; }}
  html body [data-testid="stDialog"] [data-testid="stHorizontalBlock"]:has(.st-key-cobro_resumen) > [data-testid="stColumn"]:has(.st-key-cobro_resumen) {{ order:-1; }}
}}
/* cada cuota del cobro: casilla, fecha y estado, saldo; siempre en una fila */
html body [data-testid="stDialog"] [class*="st-key-tarj_cuota_"] [data-testid="stHorizontalBlock"] {{ flex-direction:row !important; flex-wrap:nowrap !important; gap:.5rem !important; align-items:center; }}
html body [data-testid="stDialog"] [class*="st-key-tarj_cuota_"] [data-testid="stColumn"] {{ width:auto !important; min-width:0 !important; order:0 !important; }}
html body [data-testid="stDialog"] [class*="st-key-tarj_cuota_"] [data-testid="stColumn"]:nth-child(1) {{ flex:0 0 2rem !important; }}
html body [data-testid="stDialog"] [class*="st-key-tarj_cuota_"] [data-testid="stColumn"]:nth-child(2) {{ flex:1 1 0 !important; }}
html body [data-testid="stDialog"] [class*="st-key-tarj_cuota_"] [data-testid="stColumn"]:nth-child(3) {{ flex:0 0 auto !important; text-align:right; }}
/* Resultados del negocio: en celular una sección a la vez; en computadora todo en una pantalla */
@media (min-width: 641px) {{ html body .stApp .st-key-tab_sec {{ display:none !important; }} }}
html body .stApp .st-key-tab_sec [data-testid="stHorizontalBlock"] {{ flex-wrap:nowrap !important; gap:.3rem !important; }}
html body .stApp .st-key-tab_sec [data-testid="stColumn"] {{ min-width:0 !important; flex:1 1 0 !important; }}
html body .stApp .st-key-tab_sec button {{ min-height:38px; padding:.2rem .1rem; }}
html body .stApp .st-key-tab_sec button p {{ font-size:.78rem; white-space:nowrap; }}
html body .stApp .st-key-tab_rank .m3k-panel {{ height:auto !important; min-height:288px; overflow:visible !important; }}
html body .stApp .st-key-tab_filtros [data-testid="stHorizontalBlock"] {{ flex-direction:row !important; flex-wrap:nowrap !important; gap:.6rem !important; }}
html body .stApp .st-key-tab_filtros [data-testid="stColumn"] {{ min-width:0 !important; width:auto !important; flex:1 1 0 !important; }}
html body .stApp .st-key-tab_rank .m3k-top .n {{ white-space:nowrap; overflow:hidden; text-overflow:ellipsis; line-height:1.25; font-size:.9rem; }}
html body .stApp .st-key-tab_rank .m3k-top li {{ grid-template-columns:12px 1fr auto; gap:.5rem; }}
html body .stApp .st-key-tab_rank .m3k-top .pos {{ display:none; }}
html body .stApp .st-key-tab_rank .m3k-top .barra {{ grid-column:2 / -1; }}
@media (min-width: 641px) {{ html body .stApp .st-key-tab_rank .m3k-top .barra {{ display:none; }} }}
@media (max-width: 640px) {{
  html body .stApp .st-key-tablero_kpis .m3k-kpis {{ grid-template-columns:repeat(2,minmax(0,1fr)); }}
  html body .stApp .st-key-tablero_kpis .m3k-kpi.heroe {{ grid-column:1 / -1; order:-1; }}
  html body .stApp .st-key-tablero_sec_gan [data-testid="stColumn"]:has(.st-key-tab_cal),
  html body .stApp .st-key-tablero_sec_gan [data-testid="stColumn"]:has(.st-key-sec_med),
  html body .stApp .st-key-tablero_sec_cal [data-testid="stColumn"]:has(.st-key-sec_gan),
  html body .stApp .st-key-tablero_sec_cal [data-testid="stColumn"]:has(.st-key-sec_med),
  html body .stApp .st-key-tablero_sec_cli [data-testid="stColumn"]:has(.st-key-tab_cal),
  html body .stApp .st-key-tablero_sec_cli [data-testid="stColumn"]:has(.st-key-sec_gan),
  html body .stApp .st-key-tablero_sec_med [data-testid="stColumn"]:has(.st-key-tab_cal),
  html body .stApp .st-key-tablero_sec_med [data-testid="stColumn"]:has(.st-key-sec_gan) {{ display:none !important; }}
  html body .stApp .st-key-tablero_sec_cli .st-key-sec_med, html body .stApp .st-key-tablero_sec_med .st-key-tab_rank {{ display:none !important; }}
}}
</style>
"""


# --- Paletas para comparar: se recolorea el mismo CSS (los tonos neutros ganan un tinte y el lima cambia de matiz) ---
PALETAS = {
    "Original": None,
    "A · Esmeralda y dorado": {"matiz": 148, "tinte": (-2, 8, 5)},
    "B · Azul medianoche": {"matiz": None, "tinte": (-1, 4, 16), "extra": (
        ".m3k-hero .barra {{ background:#7C6CF0 !important; }} .m3k-hero .d2 {{ background:#7C6CF0 !important; }} "
        ".m3k-hero {{ background:radial-gradient(120% 140% at 0% 0%, rgba(76,141,255,.16), rgba(76,141,255,0) 55%), linear-gradient(180deg,#111A2E,#0C1322) !important; border-color:#1F2B47 !important; }}")},
    "C · Grafito cálido y dorado": {"matiz": 42, "tinte": (4, 2, -4)},
}
PALETA_POR_DEFECTO = "B · Azul medianoche"  # la elegida
_CSS_POR_PALETA: dict = {}


def _recolorear(css: str, pal: dict) -> str:
    import colorsys
    import re

    def tono(r: int, g: int, b: int) -> tuple[int, int, int]:
        mx, mn = max(r, g, b), min(r, g, b)
        if mx - mn <= 6 and mx <= 0x4A:                      # gris oscuro: se le da el tinte de la paleta
            k = min(1.0, mx / 0x14)
            tr, tg, tb = pal["tinte"]
            return tuple(max(0, min(255, round(v + t * k))) for v, t in zip((r, g, b), (tr, tg, tb)))
        h, sat, val = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if pal["matiz"] is not None and 60 <= h * 360 <= 100 and sat > .35:   # el lima pasa al matiz de la paleta
            r2, g2, b2 = colorsys.hsv_to_rgb(pal["matiz"] / 360, sat, val)
            return round(r2 * 255), round(g2 * 255), round(b2 * 255)
        return r, g, b

    def hexa(m):
        r, g, b = tono(int(m.group(1)[0:2], 16), int(m.group(1)[2:4], 16), int(m.group(1)[4:6], 16))
        return f"#{r:02X}{g:02X}{b:02X}"

    def rgba(m):
        r, g, b = tono(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        return f"rgba({r},{g},{b},"

    css = re.sub(r"#([0-9a-fA-F]{6})\b", hexa, css)
    css = re.sub(r"rgba\((\d+),\s*(\d+),\s*(\d+),", rgba, css)
    r, g, b = tono(0x0B, 0x0B, 0x0C)
    fondo = f"#{r:02X}{g:02X}{b:02X}"
    extra = pal.get("extra", "").replace("{{", "{").replace("}}", "}")
    return css.replace("</style>", f'{extra} .stApp, [data-testid="stAppViewContainer"], [data-testid="stSidebar"], [data-testid="stSidebar"] > div:first-child {{ background-color:{fondo} !important; }}</style>')


def aplicar() -> None:
    nombre = PALETA_POR_DEFECTO  # paleta fija: Azul medianoche (el selector de colores se quitó)
    pal = PALETAS.get(nombre)
    if nombre not in _CSS_POR_PALETA:
        _CSS_POR_PALETA[nombre] = _recolorear(CSS, pal)
    st.markdown(_CSS_POR_PALETA[nombre], unsafe_allow_html=True)


def _cambiar_paleta(clave: str) -> None:
    st.session_state["paleta"] = st.session_state[clave]
    st.query_params["paleta"] = st.session_state["paleta"]


def selector_paleta(clave: str = "paleta_barra") -> None:
    """Para comparar paletas: Original, A, B y C."""
    opciones = list(PALETAS)
    actual = st.session_state.get("paleta", PALETA_POR_DEFECTO)
    st.selectbox("Paleta de colores", opciones, index=opciones.index(actual) if actual in opciones else 0,
                 key=clave, on_change=_cambiar_paleta, args=(clave,))


# icono y color de cada pantalla (el color agrupa por sección: operación lima, contabilidad celeste, control ámbar)

# --- Iconos de línea (estilo Lucide), un solo juego para toda la app: sustituyen a los emojis ---
_SVG = {
    "🏠": '<path d="M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
    "💵": '<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="2.5"/><path d="M6 12h.01M18 12h.01"/>',
    "💰": '<circle cx="8" cy="8" r="6"/><path d="M18.09 10.37A6 6 0 1 1 10.34 18M7 6h1v4"/>',
    "📊": '<path d="M3 3v16a2 2 0 0 0 2 2h16M18 17V9M13 17V5M8 17v-3"/>',
    "👥": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>',
    "🏦": '<path d="M3 22h18M6 18v-7M10 18v-7M14 18v-7M18 18v-7M12 2 3 7h18z"/>',
    "🏛": '<path d="M3 22h18M6 18v-7M10 18v-7M14 18v-7M18 18v-7M12 2 3 7h18z"/>',
    "🧾": '<path d="M4 2v20l2-1 2 1 2-1 2 1 2-1 2 1 2-1 2 1V2l-2 1-2-1-2 1-2-1-2 1-2-1-2 1z"/><path d="M16 8h-6a2 2 0 1 0 0 4h4a2 2 0 1 1 0 4H8M12 17.5v-11"/>',
    "⚙": '<path d="M21 4h-7M10 4H3M21 12h-9M8 12H3M21 20h-5M12 20H3M14 2v4M8 10v4M16 18v4"/>',
    "💼": '<rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/>',
    "📅": '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
    "🗓": '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18M8 14h.01M12 14h.01M16 14h.01M8 18h.01M12 18h.01"/>',
    "⚠": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3M12 9v4M12 17h.01"/>',
    "📌": '<path d="M12 17v5M9 10.76a2 2 0 0 1-1.11 1.79l-1.78.9A2 2 0 0 0 5 15.24V16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-.76a2 2 0 0 0-1.11-1.79l-1.78-.9A2 2 0 0 1 15 10.76V7a1 1 0 0 1 1-1 2 2 0 0 0 0-4H8a2 2 0 0 0 0 4 1 1 0 0 1 1 1z"/>',
    "🌙": '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>',
    "🧮": '<rect x="4" y="2" width="16" height="20" rx="2"/><path d="M8 6h8M16 14v4M16 10h.01M12 10h.01M8 10h.01M12 14h.01M8 14h.01M12 18h.01M8 18h.01"/>',
    "✅": '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
    "🔍": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    "📭": '<path d="M22 12h-6l-2 3h-4l-2-3H2"/><path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>',
    "📒": '<path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H19a1 1 0 0 1 1 1v18a1 1 0 0 1-1 1H6.5a1 1 0 0 1 0-5H20"/>',
    "📈": '<path d="M16 7h6v6M22 7l-8.5 8.5-5-5L2 17"/>',
    "📥": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M7 10l5 5 5-5M12 15V3"/>',
    "📤": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M17 8l-5-5-5 5M12 3v12"/>',
    "💳": '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/>',
}


USAR_ICONOS_LINEA = False  # los emojis a color gustaron más que los iconos de línea


def ico(simbolo: str) -> str:
    """Devuelve el icono de línea que corresponde a un emoji; si no hay equivalente, el mismo texto."""
    trazos = _SVG.get(simbolo.replace("\ufe0f", "")) if USAR_ICONOS_LINEA else None
    if not trazos:
        return simbolo
    return ('<svg class="svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true">{trazos}</svg>')


def con_iconos(html: str) -> str:
    """Cambia, dentro de un texto HTML, cada emoji conocido por su icono de línea."""
    if not USAR_ICONOS_LINEA:
        return html
    for emoji in _SVG:
        html = html.replace(emoji + "\ufe0f", emoji).replace(emoji, ico(emoji))
    return html


SECCIONES = {
    "Control de cartera": ("🏠", "#B8F53A"), "Registrar cobro": ("💵", "#B8F53A"), "Préstamos": ("💰", "#B8F53A"), "Clientes": ("👥", "#B8F53A"),
    "Resultados": ("📊", "#6CC4E8"), "Cuentas por cobrar": ("🧾", "#6CC4E8"), 
    "Caja": ("🏦", "#F2B84B"), "Recibos": ("🧾", "#F2B84B"), "Configuración": ("⚙️", "#9A9AA0"),
}


def encabezado(titulo: str, subtitulo: str = "") -> None:
    sub = f"<p>{esc(subtitulo)}</p>" if subtitulo else ""
    icono, color = SECCIONES.get(titulo, ("💼", ACENTO))
    clase = "m3k-cab cont" if titulo in SECCIONES_CONTABILIDAD else "m3k-cab ctrl" if titulo in SECCIONES_CONTROL else "m3k-cab app" if titulo in SECCIONES_APLICACION else "m3k-cab"
    st.markdown(f'<div class="{clase}" style="--sec:{color}"><div class="ico">{ico(icono)}</div><div><div class="marca">M3K · Préstamos personales</div>'
                f"<h1>{esc(titulo)}</h1>{sub}</div></div>", unsafe_allow_html=True)


def chip(texto: str, tono: str = "neutro") -> Raw:
    return Raw(f'<span class="m3k-chip" style="--c:{TONOS.get(tono, TONOS["neutro"])}">{esc(texto)}</span>')


ESTADOS_PRESTAMO = {
    "vigente": ("Al día", "ok"), "vencido": ("Vencido", "malo"), "cancelado": ("Cancelado", "info"), "anulado": ("Anulado", "neutro"),
}
ESTADOS_CUOTA = {
    "pagada": ("Pagada", "ok"), "parcial": ("Pago parcial", "aviso"), "pendiente": ("Pendiente", "neutro"), "vencida": ("Vencida", "malo"),
}


def chip_prestamo(estado: str) -> Raw:
    return chip(*ESTADOS_PRESTAMO.get(estado, (estado, "neutro")))


def chip_cuota(estado: str) -> Raw:
    return chip(*ESTADOS_CUOTA.get(estado, (estado, "neutro")))


def chip_cuadre(cuadra: bool) -> Raw:
    return chip("Cuadra", "ok") if cuadra else chip("No cuadra", "malo")


ICONOS_KPI = (("hoy", "📅"), ("vencido", "⚠️"), ("atraso", "⚠️"), ("calle", "💰"), ("prestado", "💰"), ("caja", "🏦"), ("disponible", "🏦"), ("liquidez", "🏦"),
              ("ganancia", "📈"), ("cobrad", "💵"), ("cobrar", "💵"), ("cuota", "🗓️"), ("saldo", "🧮"), ("cliente", "👥"), ("entrado", "📥"),
              ("salido", "📤"), ("crédito", "💳"), ("capital", "🏛️"), ("interés", "📈"), ("total", "🧮"))


def _icono_kpi(etiqueta: str, icono: str | None = None) -> str:
    if icono:
        return ico(icono)
    e = etiqueta.lower()
    return ico(next((i for clave, i in ICONOS_KPI if clave in e), "📌"))


def kpis(items: list[dict]) -> None:
    """items: dicts con etiqueta, valor, nota (opcional), tono (ok/aviso/malo/info) y heroe (opcional)."""
    tarjetas = []
    for it in items:
        tono = TONOS.get(it.get("tono", ""), BORDE)
        clase = "m3k-kpi heroe" if it.get("heroe") else "m3k-kpi"
        nota = f'<div class="nota">{esc(it["nota"])}</div>' if it.get("nota") else ""
        delta = f'<div class="dl {esc(it["delta"][1])}">{esc(it["delta"][0])}</div>' if it.get("delta") else ""
        if it.get("anillo") is not None:  # anillo de avance (0-100 %) en lugar del icono; se dibuja con animación
            pct = max(0.0, min(100.0, float(it["anillo"])))
            adorno = (f'<div class="ic anillo" role="img" aria-label="{pct:.0f} %"><svg viewBox="0 0 60 60"><circle class="fo" cx="30" cy="30" r="24"/>'
                      f'<circle class="ar" cx="30" cy="30" r="24" style="--p:{pct:.1f}"/></svg><b>{pct:.0f}%</b></div>')
        else:
            adorno = f'<div class="ic">{_icono_kpi(it["etiqueta"], it.get("icono"))}</div>'
        # el icono (o el anillo) va en la misma fila que el título, nunca encima de la cifra
        tarjetas.append(f'<div class="{clase}" style="--tono:{tono}"><div class="cab"><div class="e">{esc(it["etiqueta"])}</div>{adorno}</div>'
                        f'<div class="v">{esc(it["valor"])}</div>{delta}{nota}</div>')
    st.markdown(f'<div class="m3k-kpis">{"".join(tarjetas)}</div>', unsafe_allow_html=True)


def tabla(columnas: list[str], filas: list, numericas: tuple[int, ...] = (), etiqueta: str = "", pie: list | None = None,
          sin_corte: tuple[int, ...] = (), apilar: bool = False) -> None:
    """Tabla HTML con cabecera fija, desplazamiento propio y fila de totales opcional.

    Cada fila es una lista de celdas, o un dict {"celdas": [...], "clase": "cab"|"sub"} para filas de agrupación.
    Si una fila trae menos celdas que columnas, su última celda ocupa el resto del ancho (útil para títulos de asiento).
    Las celdas se escapan salvo que sean `Raw`. Una celda que empieza con dos espacios se muestra con sangría.
    `sin_corte` lista las columnas cuyo texto nunca se parte en dos líneas (fechas, números, cuentas).
    `apilar` hace que en pantallas pequeñas cada fila se vea como una tarjeta con sus datos etiquetados.
    """
    def celda(i: int, valor, ancho: int = 1) -> str:
        clases = []
        if i in numericas:
            clases.append("n")
        if i in sin_corte and ancho == 1:  # los títulos que ocupan varias columnas sí deben poder partirse
            clases.append("nw")
        texto = esc(valor)
        if isinstance(valor, str) and valor.startswith("  ") and not isinstance(valor, Raw):
            clases.append("sangria")
            texto = esc(valor.strip())
        span = f' colspan="{ancho}"' if ancho > 1 else ""
        etiqueta_col = f' data-label="{html.escape(columnas[i])}"' if i < len(columnas) else ""
        return f'<td class="{" ".join(clases)}"{span}{etiqueta_col}>{texto}</td>'

    cab = "".join(f'<th class="{"n" if i in numericas else ""}">{esc(c)}</th>' for i, c in enumerate(columnas))
    cuerpo = []
    for fila in filas:
        celdas, clase = (fila["celdas"], fila.get("clase", "")) if isinstance(fila, dict) else (fila, "")
        resto = len(columnas) - len(celdas) + 1
        partes = [celda(i, c, resto if i == len(celdas) - 1 else 1) for i, c in enumerate(celdas)]
        cuerpo.append(f'<tr class="{clase}">' + "".join(partes) + "</tr>")
    tfoot = ""
    if pie:
        tfoot = "<tfoot><tr>" + "".join(f'<td class="{"n" if i in numericas else ""}" data-label="{html.escape(columnas[i])}">{esc(c)}</td>' for i, c in enumerate(pie)) + "</tr></tfoot>"
    aria = f' aria-label="{html.escape(etiqueta)}"' if etiqueta else ""
    st.markdown(f'<div class="m3k-scroll" role="region" tabindex="0"{aria}><table class="m3k-tabla{" apilar" if apilar else ""}">'
                f'<thead><tr>{cab}</tr></thead><tbody>{"".join(cuerpo)}</tbody>{tfoot}</table></div>', unsafe_allow_html=True)


def barra(avance: float) -> Raw:
    ancho = max(0, min(100, round(avance * 100)))
    return Raw(f'<div class="m3k-barra" role="img" aria-label="{ancho} % cobrado"><i style="width:{ancho}%"></i></div>')


def vacio(titulo: str, ayuda: str, icono: str = "📭") -> None:
    st.markdown(f'<div class="m3k-vacio"><div class="gran">{ico(icono)}</div><b>{esc(titulo)}</b>{esc(ayuda)}</div>', unsafe_allow_html=True)


def verificaciones(items: list[tuple[str, bool, str]]) -> None:
    """Lista de comprobaciones: (descripción, cumple, detalle). Cada una con texto «Cuadra» / «No cuadra»."""
    filas = "".join(f'<div class="m3k-verif"><span>{esc(d)}<br><small style="color:{TEXTO_SUAVE}">{esc(det)}</small></span>'
                    f'<span>{chip_cuadre(ok)}</span></div>' for d, ok, det in items)
    st.markdown(f'<div style="margin:.3rem 0 1rem">{filas}</div>', unsafe_allow_html=True)


def mensaje_pendiente() -> None:
    """Muestra (una vez) el aviso guardado antes de un rerun, p. ej. «Cobro registrado»."""
    msg = st.session_state.pop("_flash", None)
    if msg:
        tipo, texto = msg
        {"ok": st.success, "error": st.error, "aviso": st.warning}.get(tipo, st.info)(texto)
        if tipo == "ok":  # marca invisible: la animación del botón sabe así que el guardado salió bien
            n = st.session_state.get("_n_ok", 0) + 1
            st.session_state["_n_ok"] = n
            st.markdown(f'<i class="m3k-ok" style="display:none">{n}|{esc(texto)}</i>', unsafe_allow_html=True)


def avisar(tipo: str, texto: str) -> None:
    st.session_state["_flash"] = (tipo, texto)


def hoy_txt(hoy_: date) -> str:
    dias = ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")
    return f"{dias[hoy_.weekday()].capitalize()} {hoy_.strftime('%d/%m/%Y')}"


def _logo_html() -> str:
    """Logo M3K con los bordes difuminados para que se funda con el fondo; si falta el archivo se usa la ficha con el icono."""
    import base64
    from pathlib import Path
    ruta = Path(__file__).parent / "assets" / "logo_m3k.png"
    try:
        datos = base64.b64encode(ruta.read_bytes()).decode()
    except OSError:
        return '<div class="logo">💰</div>'
    return f'<img class="logo-img" alt="M3K" src="data:image/png;base64,{datos}">'


def saludo_del_dia() -> str:
    """«Buenos días» / «Buenas tardes» / «Buenas noches» según la hora de Lima."""
    hora = datetime.now(calc.LIMA).hour
    return "Buenos días" if hora < 12 else "Buenas tardes" if hora < 19 else "Buenas noches"


def acceso_cabecera() -> None:
    """Marca y saludo de bienvenida, sobre el formulario de la clave."""
    # en el acceso la franja de arriba es transparente: así no corta el resplandor del logo (en el resto de la app es sólida)
    st.markdown('<style>html body .stApp [data-testid="stHeader"] { background:transparent !important; }</style>', unsafe_allow_html=True)
    foto = foto_src("acceso_fondo.jpg")
    if foto:  # foto de billetes de fondo, con un velo azul medianoche para que la clave se lea bien
        st.markdown(
            '<style>html body .stApp [data-testid="stMain"] { background:transparent !important; }'
            'html body .stApp [data-testid="stAppViewContainer"] { background:'
            'radial-gradient(ellipse 46% 70% at 50% 45%, rgba(12,19,34,.94) 0%, rgba(12,19,34,.82) 55%, rgba(12,19,34,.45) 100%),'
            f'linear-gradient(180deg, rgba(12,19,34,.25), rgba(12,19,34,.75)), url({foto}) center / cover no-repeat fixed, #0C1322 !important; }}'
            '@media (max-width: 640px) { html body .stApp [data-testid="stAppViewContainer"] { background:'
            'linear-gradient(180deg, rgba(12,19,34,.30) 0, rgba(12,19,34,.70) 150px, #0C1322 250px),'
            f'url({foto}) center top / auto 260px no-repeat scroll, #0C1322 !important; }} }}</style>',
            unsafe_allow_html=True)
    st.markdown(f'<div class="m3k-login">{_logo_html()}<div class="marca">M3K · PRÉSTAMOS</div>'
                f'<h1>{saludo_del_dia()}, <span>Monthy</span></h1>'
                '<p>Monthy Paifa Del Aguila · M3K Préstamos<br>Acceso privado. Ingresa tu clave.</p>'
                '<div class="pasos"><div><span>💵</span>Cobros del día</div><div><span>📒</span>Cartera y clientes</div>'
                '<div><span>🧾</span>Recibos</div></div></div>', unsafe_allow_html=True)


def tarjeta_caja(liquidez: float, respaldo: bool) -> None:
    """Tarjeta de liquidez al pie de la barra lateral, con el estado del respaldo."""
    estado = "Respaldo en Google Drive activo" if respaldo else "Sin respaldo: datos solo en este equipo"
    st.markdown(f'<div class="m3k-liq"><div class="et">Liquidez en caja</div><div class="val num">{soles(liquidez)}</div>'
                f'<div class="est"><span class="pt{"" if respaldo else " off"}"></span>{estado}</div></div>', unsafe_allow_html=True)


def barra_movil(paginas: dict) -> None:
    """Barra de navegación inferior (solo se ve en el celular, el CSS la oculta en pantallas grandes)."""
    # iconos a color (los mismos de las cabeceras de cada pantalla)
    principales = (("inicio", "Inicio", "🏠"), ("prestamos", "Créditos", "💰"), ("clientes", "Clientes", "👥"))
    mas = (("caja", "Caja", "🏦"),
           ("recibos", "Recibos", "🧾"), ("config", "Configuración", "⚙️"))
    with st.container(key="barra_movil"):
        columnas = st.columns(4)
        for col, (clave, etiqueta, icono) in zip(columnas, principales):
            with col:
                st.page_link(paginas[clave], label=etiqueta, icon=icono)
        with columnas[3]:
            with st.popover("Más", icon="🗂️", use_container_width=True):
                for clave, etiqueta, icono in mas:
                    st.page_link(paginas[clave], label=etiqueta, icon=icono, use_container_width=True)
                if st.button("Cerrar sesión", icon=":material/logout:", key="salir_movil", use_container_width=True):
                    st.session_state.clear()
                    st.rerun()


def ocultar_barra_lateral() -> None:
    """Sin sesión no se muestra el menú: Streamlit conserva en pantalla el de la sesión anterior si la app se detiene antes de definirlo."""
    st.markdown("<style>[data-testid='stSidebar'], [data-testid='stSidebarCollapsedControl'], [data-testid='collapsedControl'], "
                "[data-testid='stSidebarNav'] {display:none !important;}</style>", unsafe_allow_html=True)
