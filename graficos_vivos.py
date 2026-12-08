"""Gráficos interactivos del tablero (Chart.js): se animan al abrir, muestran el monto al pasar el mouse y tienen botones.

Cada función devuelve un documento HTML completo para `components.html(...)`; no usa Streamlit.
La librería se carga desde internet; si no hay conexión, el cuadro avisa en vez de quedar en blanco.
"""

from __future__ import annotations

import json

CDN = "https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"

ALTO_CURVA = 240
ALTO_MEDIOS = 240
ALTO_BARRAS = 240

_CSS = """
html,body{margin:0;height:100%;background:transparent;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;color:#E8ECF5;font-size:13px}
.card{box-sizing:border-box;height:calc(100% - 2px);display:flex;flex-direction:column;padding:12px 14px;border-radius:14px;
 background:linear-gradient(160deg,#121C36,#0E1730);border:1px solid #22325A;border-top:3px solid var(--c);overflow:hidden}
.hd{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:8px}
.t{font-size:13px;font-weight:600;color:#F2F5FB}.t small{display:block;font-weight:400;font-size:11px;color:#8D9AB8;margin-top:1px}
.bt{display:flex;gap:4px;flex-wrap:wrap}
.bt button{background:#121C36;border:1px solid #26365C;color:#C9D0E0;border-radius:9px;padding:4px 11px;font-size:12px;cursor:pointer;transition:border-color .2s,background .2s;font-family:inherit}
.bt button:hover{border-color:#6CC4E8}
.bt button.on{background:linear-gradient(135deg,#B8F53A,#7EDC6A);border-color:#B8F53A;color:#10200A;font-weight:600}
.cw{position:relative;flex:1;min-height:0}
.aviso{display:none;position:absolute;inset:0;align-items:center;justify-content:center;text-align:center;color:#8D9AB8;padding:0 12px}
"""

_PRELUDIO = """
var reducir=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
function ms(n){return reducir?0:n;}
function fm(v){return 'S/ '+Number(v).toLocaleString('es-PE',{minimumFractionDigits:2,maximumFractionDigits:2});}
function grad(ctx,a,c1,c2){var g=ctx.createLinearGradient(0,a.top,0,a.bottom);g.addColorStop(0,c1);g.addColorStop(1,c2);return g;}
var TIP={backgroundColor:'#070C1A',borderColor:'#3A4D80',borderWidth:1,padding:10,titleColor:'#fff',
 callbacks:{label:function(c){return ' '+c.dataset.label+': '+fm(c.parsed.y!==undefined?c.parsed.y:c.parsed);}}};
var GR={color:'rgba(108,196,232,.08)'};
if(window.Chart){Chart.defaults.color='#8D9AB8';Chart.defaults.font.size=11;}
function botones(id,fn,unico){var el=document.getElementById(id);if(!el)return;el.onclick=function(e){var b=e.target.closest('button');if(!b)return;fn(b,el);};}
"""


def _json(obj) -> str:
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def _esc(t: str) -> str:
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def _pagina(titulo: str, sub: str, color: str, botones: list[tuple[str, str, bool]], aria: str, js: str) -> str:
    bt = "".join(f'<button data-v="{_esc(v)}"{" class=on" if on else ""}>{_esc(txt)}</button>' for v, txt, on in botones)
    bt_html = f'<div class="bt" id="bt">{bt}</div>' if bt else ""
    sub_html = f"<small>{_esc(sub)}</small>" if sub else ""
    return (f'<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>{_CSS}</style></head><body>'
            f'<div class="card" style="--c:{color}"><div class="hd"><div class="t">{_esc(titulo)}{sub_html}</div>{bt_html}</div>'
            f'<div class="cw"><canvas id="c" role="img" aria-label="{_esc(aria)}"></canvas><div class="aviso" id="aviso">No se pudo cargar el gráfico: revisa tu conexión a internet.</div></div></div>'
            f'<script src="{CDN}"></script><script>{_PRELUDIO}'
            f'if(!window.Chart){{document.getElementById("aviso").style.display="flex";}}else{{{js}}}</script></body></html>')


def curva(etiquetas: list[str], real: list[float], proyectada: list[float], sub: str = "") -> str:
    """Ganancia acumulada: real (verde) y proyectada (violeta, punteada), con botones para ver una o las dos."""
    js = f"""
var L={_json(etiquetas)},R={_json(real)},P={_json(proyectada)};
function deg(c1,c2){{return function(c){{var a=c.chart.chartArea;return a?grad(c.chart.ctx,a,c1,c2):'transparent';}};}}
var ch=new Chart(document.getElementById('c'),{{type:'line',data:{{labels:L,datasets:[
 {{label:'Ganado',data:R,borderColor:'#4CD6A0',backgroundColor:deg('rgba(76,214,160,.45)','rgba(76,214,160,0)'),fill:true,tension:.4,borderWidth:3,pointRadius:4,pointBackgroundColor:'#0A1020',pointBorderColor:'#4CD6A0',pointBorderWidth:2,pointHoverRadius:7}},
 {{label:'Previsto',data:P,borderColor:'#9B7BFF',backgroundColor:deg('rgba(155,123,255,.32)','rgba(155,123,255,0)'),fill:true,borderDash:[7,5],tension:.4,borderWidth:2.5,pointRadius:4,pointBackgroundColor:'#0A1020',pointBorderColor:'#9B7BFF',pointBorderWidth:2,pointHoverRadius:7}}]}},
 options:{{responsive:true,maintainAspectRatio:false,layout:{{padding:{{right:14,top:4}}}},animation:{{duration:ms(1300),easing:'easeOutQuart'}},interaction:{{mode:'index',intersect:false}},
 plugins:{{legend:{{display:false}},tooltip:TIP}},scales:{{x:{{grid:GR,offset:true}},y:{{min:0,grid:GR,border:{{display:false}},ticks:{{callback:function(v){{return 'S/ '+Number(v).toLocaleString('es-PE');}}}}}}}}}}}});
botones('bt',function(b){{b.classList.toggle('on');ch.setDatasetVisibility(+b.dataset.v,b.classList.contains('on'));ch.update();}});
"""
    return _pagina("Ganancia acumulada", sub, "#6CC4E8", [("0", "Ganado", True), ("1", "Previsto", True)],
                   "Ganancia ganada y prevista mes a mes", js)


def barras(meses: list[str], prestado: list[float], cobrado: list[float], sub: str = "") -> str:
    """Prestado (azul) y cobrado (verde) por mes, con una curva que une la punta de todas las barras en orden.
    Botones: Ambos / Prestado / Cobrado (uno a la vez) y Curva (se enciende y apaga aparte)."""
    js = f"""
var L={_json(meses)},A={_json(prestado)},B={_json(cobrado)},CURVA=true;
function deg(c1,c2){{return function(c){{var a=c.chart.chartArea;return a?grad(c.chart.ctx,a,c1,c2):c1;}};}}
var curva={{id:'curva',afterDatasetsDraw:function(ch){{
 if(!CURVA)return;var pts=[];
 [0,1].forEach(function(di){{if(!ch.isDatasetVisible(di))return;ch.getDatasetMeta(di).data.forEach(function(b){{pts.push({{x:b.x,y:b.y}});}});}});
 pts.sort(function(a,b){{return a.x-b.x;}});if(pts.length<2)return;
 var c=ch.ctx;c.save();c.beginPath();c.moveTo(pts[0].x,pts[0].y);
 for(var i=1;i<pts.length;i++){{var a=pts[i-1],b=pts[i],mx=(a.x+b.x)/2;c.bezierCurveTo(mx,a.y,mx,b.y,b.x,b.y);}}
 c.lineWidth=3;c.lineJoin='round';c.lineCap='round';c.strokeStyle='#F2B84B';c.shadowColor='rgba(242,184,75,.55)';c.shadowBlur=8;c.stroke();c.shadowBlur=0;
 pts.forEach(function(p){{c.beginPath();c.arc(p.x,p.y,4.5,0,6.2832);c.fillStyle='#0A1020';c.fill();c.lineWidth=2;c.strokeStyle='#F2B84B';c.stroke();}});c.restore();}}}};
var ch=new Chart(document.getElementById('c'),{{type:'bar',plugins:[curva],data:{{labels:L,datasets:[
 {{label:'Prestaste',data:A,backgroundColor:deg('#6CC4E8','rgba(124,108,240,.35)'),borderRadius:7,maxBarThickness:34}},
 {{label:'Te volvió',data:B,backgroundColor:deg('#B8F53A','rgba(46,163,154,.35)'),borderRadius:7,maxBarThickness:34}}]}},
 options:{{responsive:true,maintainAspectRatio:false,layout:{{padding:{{right:12,top:10}}}},animation:{{duration:ms(1200),easing:'easeOutQuart'}},
 plugins:{{legend:{{display:false}},tooltip:TIP}},scales:{{x:{{grid:{{display:false}}}},y:{{grid:GR,border:{{display:false}},ticks:{{callback:function(v){{return 'S/ '+Number(v).toLocaleString('es-PE');}}}}}}}}}}}});
botones('bt',function(b,el){{var v=b.dataset.v;
 if(v==='k'){{b.classList.toggle('on');CURVA=b.classList.contains('on');ch.draw();return;}}
 el.querySelectorAll('button').forEach(function(x){{if(x.dataset.v!=='k')x.classList.toggle('on',x===b);}});
 ch.setDatasetVisibility(0,v!=='c');ch.setDatasetVisibility(1,v!=='p');ch.update();}});
"""
    return _pagina("Prestado y cobrado por mes", sub, "#7EDC6A",
                   [("a", "Ambos", True), ("p", "Prestado", False), ("c", "Cobrado", False), ("k", "Curva", True)],
                   "Dinero prestado y cobrado por mes, con una curva que une la punta de las barras", js)


def medios(cobros: dict[str, float], entregas: dict[str, float], colores: dict[str, str], sub: str = "") -> str:
    """Dona con el total al centro; botones Cobros / Entregas según haya datos. Devuelve '' si no hay nada."""
    juegos = {k: v for k, v in (("c", cobros), ("e", entregas)) if v}
    if not juegos:
        return ""
    orden = {k: sorted(v.items(), key=lambda kv: -kv[1]) for k, v in juegos.items()}
    datos = {k: {"l": [n for n, _ in v], "d": [m for _, m in v]} for k, v in orden.items()}
    nombres = {"c": "Cobros", "e": "Entregas"}
    primero = next(iter(juegos))
    botones_ = [(k, nombres[k], k == primero) for k in juegos] if len(juegos) > 1 else []
    js = f"""
var D={_json(datos)},COL={_json(colores)},ACTUAL={_json(primero)};
function mk(k){{return{{labels:D[k].l,datasets:[{{data:D[k].d,backgroundColor:D[k].l.map(function(n){{return COL[n]||'#9AA6C0';}}),borderColor:'#0E1730',borderWidth:4,hoverOffset:9,borderRadius:6}}]}};}}
var centro={{id:'centro',afterDraw:function(ch){{var c=ch.ctx,a=ch.chartArea,x=(a.left+a.right)/2,y=(a.top+a.bottom)/2,t=ch.data.datasets[0].data.reduce(function(s,v){{return s+v;}},0);
 c.save();c.textAlign='center';c.fillStyle='#fff';c.font='600 17px system-ui,sans-serif';c.fillText('S/ '+t.toLocaleString('es-PE'),x,y+2);
 c.fillStyle='#8D9AB8';c.font='11px system-ui,sans-serif';c.fillText('total',x,y+18);c.restore();}}}};
var ch=new Chart(document.getElementById('c'),{{type:'doughnut',data:mk(ACTUAL),plugins:[centro],options:{{responsive:true,maintainAspectRatio:false,cutout:'70%',animation:{{duration:ms(1200)}},
 plugins:{{legend:{{position:'bottom',labels:{{boxWidth:10,boxHeight:10,color:'#C9D0E0',usePointStyle:true}}}},
 tooltip:{{backgroundColor:'#070C1A',borderColor:'#3A4D80',borderWidth:1,padding:10,callbacks:{{label:function(c){{var t=c.dataset.data.reduce(function(s,v){{return s+v;}},0);return ' '+c.label+': '+fm(c.parsed)+' ('+Math.round(c.parsed/t*100)+' %)';}}}}}}}}}}}});
botones('bt',function(b,el){{el.querySelectorAll('button').forEach(function(x){{x.classList.toggle('on',x===b);}});ch.data=mk(b.dataset.v);ch.update();}});
"""
    return _pagina("Efectivo, Yape y Plin", sub, "#9B7BFF", botones_, "Medios de pago", js)
