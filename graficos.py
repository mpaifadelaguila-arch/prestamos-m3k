"""Gráficos en HTML, SVG y CSS puros: se ven igual en cualquier despliegue, no necesitan librerías y se animan con CSS.

Cada función devuelve un texto HTML de una sola línea (Markdown trata las líneas en blanco como fin de bloque).
Las animaciones están en estilos.py y se desactivan solas si el sistema pide «reducir movimiento».
"""

from __future__ import annotations

import math
from datetime import date

import estilos as ui

DIAS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
# de «al día» (verde) a «muy atrasado» (rojo)
COLORES_GRAVEDAD = ["#7EDC6A", "#E6D24A", "#F2B84B", "#FF9A5C", "#FF7A6B", "#FF5A4A"]


def _una_linea(html: str) -> str:
    return "".join(linea.strip() for linea in html.splitlines())


def _corto(valor: float) -> str:
    """S/ 1,250 -> «1.3 mil»; los montos chicos se muestran completos."""
    if abs(valor) >= 10000:
        return f"{valor / 1000:.0f} mil"
    if abs(valor) >= 1000:
        return f"{valor / 1000:.1f} mil"
    return f"{valor:,.0f}"


def _dm(dia) -> str:
    return f"{dia.day} {MESES[dia.month - 1]}"


def panel(titulo: str, cuerpo: str, pie: str = "", tono: str = "") -> str:
    """Tarjeta de gráfico. `tono` (ok, info, malo, aviso, proy) le da un acento de color arriba y en el título."""
    pie_html = f'<div class="pie">{ui.esc(pie)}</div>' if pie else ""
    clase = f" tp-{tono}" if tono else ""
    return _una_linea(f'<div class="m3k-panel{clase}"><div class="t">{ui.esc(titulo)}</div>{cuerpo}{pie_html}</div>')


def avance(cobrado: float, esperado: float, mes: str = "", detalle: str | None = None) -> str:
    """Barra de avance: «S/ 360 cobrados de S/ 540 que vencen en noviembre» (o con el `detalle` que se indique)."""
    detalle = detalle if detalle is not None else f"que vencen en {mes}"
    pct = 0 if not esperado else min(100.0, cobrado / esperado * 100)
    return _una_linea(f'''
      <div class="m3k-avance">
        <div class="cab"><div><b class="num">{ui.soles(cobrado)}</b> cobrados de <span class="num">{ui.soles(esperado)}</span> {ui.esc(detalle)}</div>
        <strong class="num">{pct:.0f} %</strong></div>
        <div class="pista" role="img" aria-label="{pct:.0f} % cobrado"><i style="width:{pct:.1f}%"></i></div>
      </div>''')


def proximos_dias(dias: list[dict], hoy) -> str:
    """Una tarjeta por día de trabajo con lo que vence; la altura de la barrita compara un día con otro."""
    mayor = max((d["monto"] for d in dias), default=0)
    tarjetas = []
    for i, d in enumerate(dias):
        if d["fecha"] == hoy:
            rotulo = "Hoy"
        elif (d["fecha"] - hoy).days == 1:
            rotulo = "Mañana"
        else:
            rotulo = DIAS[d["fecha"].weekday()].capitalize()
        clase = "m3k-dia" + (" hoy" if d["fecha"] == hoy else "") + ("" if d["monto"] else " vacio")
        nivel = (d["monto"] / mayor * 100) if mayor else 0
        if d["cuotas"]:
            filas = "".join(f'<div class="q"><span>{ui.esc(x["cliente"])}</span><b class="num">{ui.soles(x["monto"])}</b></div>' for x in d.get("detalle", []))
            detalle = f'{d["cuotas"]} cuota(s)' + (f'<div class="qs">{filas}</div>' if filas else "")
        else:
            detalle = "Sin cobros"
        tarjetas.append(
            f'<div class="{clase}" style="animation-delay:{i * 0.06:.2f}s"><div class="d">{ui.esc(rotulo)} · {_dm(d["fecha"])}</div>'
            f'<div class="m num">{ui.soles(d["monto"]) if d["monto"] else "—"}</div><div class="n">{detalle}</div>'
            f'<div class="nivel"><i style="width:{nivel:.0f}%"></i></div></div>')
    return f'<div class="m3k-dias">{"".join(tarjetas)}</div>'


def semanas(datos: list[dict]) -> str:
    """Barras por semana: lo que vencía (gris) frente a lo ya cobrado (verde)."""
    mayor = max((s["esperado"] for s in datos), default=0) or 1
    pos_actual = next((k for k, s in enumerate(datos) if s["actual"]), len(datos))
    cols = []
    for i, s in enumerate(datos):
        falta = round(s["esperado"] - s["cobrado"], 2)
        if not s["esperado"]:
            texto = '<span class="val">Sin cuotas</span>'
        elif i > pos_actual:  # semanas que aún no llegan
            texto = f'<span class="val">Por cobrar</span><span class="val num"><b>{ui.soles(s["esperado"])}</b></span>'
        elif falta > 0.004:
            texto = (f'<span class="val">Cobrado <b class="num">{ui.soles(s["cobrado"])}</b></span>'
                     f'<span class="val f num">Faltan {ui.soles(falta)}</span>')
        else:
            texto = f'<span class="val">Cobrado <b class="num">{ui.soles(s["cobrado"])}</b></span><span class="val ok">Completo</span>'
        h_esp = max(3, s["esperado"] / mayor * 100) if s["esperado"] else 0
        h_cob = max(3, s["cobrado"] / mayor * 100) if s["cobrado"] else 0
        titulo = f'Semana del {_dm(s["desde"])}: vencían {ui.soles(s["esperado"])}, cobrado {ui.soles(s["cobrado"])}'
        cols.append(
            f'<div class="c{" act" if s["actual"] else ""}" title="{ui.esc(titulo)}"><div class="barras">'
            f'<i class="esp" style="height:{h_esp:.0f}%;animation-delay:{i * 0.07:.2f}s"></i>'
            f'<i class="cob" style="height:{h_cob:.0f}%;animation-delay:{i * 0.07 + 0.12:.2f}s"></i></div>'
            f'<span class="rot">{"Esta semana" if s["actual"] else "Sem. " + _dm(s["desde"])}</span>{texto}</div>')
    leyenda = '<div class="leyenda"><span><i class="esp"></i>Lo que vencía</span><span><i class="cob"></i>Lo ya cobrado</span></div>'
    return f'<div class="m3k-sem" style="grid-template-columns:repeat({max(1, len(datos))},minmax(0,1fr))">{"".join(cols)}</div>{leyenda}'


def dona(segmentos: list[dict], centro: str, centro_sub: str) -> str:
    """Anillo con la cartera por antigüedad, más la lista de cada tramo con su monto y porcentaje."""
    total = sum(s["monto"] for s in segmentos) or 1
    r = 46
    c = 2 * math.pi * r
    aros, acum, items = [], 0.0, []
    for i, s in enumerate(segmentos):
        largo = s["monto"] / total * c
        color = s.get("color") or COLORES_GRAVEDAD[min(s.get("gravedad", 0), len(COLORES_GRAVEDAD) - 1)]
        aros.append(f'<circle class="seg" cx="60" cy="60" r="{r}" fill="none" stroke="{color}" stroke-width="16" transform="rotate(-90 60 60)" '
                    f'style="stroke-dasharray:{largo:.2f} {c - largo:.2f};stroke-dashoffset:{-acum:.2f};--c:{c:.2f};animation-delay:{i * 0.12:.2f}s"/>')
        acum += largo
        etiqueta = s.get("etiqueta") or (s["nombre"] if s.get("gravedad", 0) == 0 else f'Atraso {s["nombre"]}')
        items.append(f'<li><i style="background:{color}"></i><span>{ui.esc(etiqueta)}</span><b class="num" style="white-space:nowrap">{ui.soles(s["monto"])}</b>'
                     f'<em>{s["monto"] / total * 100:.0f} %</em></li>')
    svg = (f'<svg viewBox="0 0 120 120" width="150" height="150" role="img" aria-label="Cartera por antigüedad">'
           f'<circle cx="60" cy="60" r="{r}" fill="none" stroke="#2A2A2D" stroke-width="16"/>{"".join(aros)}'
           f'<text x="60" y="58" text-anchor="middle" class="dc">{ui.esc(centro)}</text>'
           f'<text x="60" y="73" text-anchor="middle" class="ds">{ui.esc(centro_sub)}</text></svg>')
    return f'<div class="m3k-dona">{svg}<ul>{"".join(items)}</ul></div>'


def linea(serie: list[tuple]) -> str:
    """Línea del saldo de caja día a día. Sin ejes ni números sueltos: se leen los extremos debajo."""
    valores = [v for _, v in serie]
    menor, mayor = min(valores), max(valores)
    rango = (mayor - menor) or 1
    n = max(1, len(serie) - 1)
    pts = [(i / n * 600, 125 - (v - menor) / rango * 105 if mayor != menor else 70) for i, (_, v) in enumerate(serie)]
    trazo = " ".join(f'{"M" if i == 0 else "L"}{x:.1f} {y:.1f}' for i, (x, y) in enumerate(pts))
    area = f"{trazo} L600 140 L0 140 Z"
    rejilla = "".join(f'<line x1="0" x2="600" y1="{y}" y2="{y}" stroke="#2A2A2D" stroke-width="1" vector-effect="non-scaling-stroke"/>' for y in (20, 70, 125))
    svg = (f'<svg class="lin" viewBox="0 0 600 140" preserveAspectRatio="none" role="img" aria-label="Saldo de caja de los últimos días">{rejilla}'
           f'<g class="revela"><path d="{area}" fill="#B8F53A" fill-opacity=".10"/>'
           f'<path d="{trazo}" fill="none" stroke="#B8F53A" stroke-width="2.2" stroke-linejoin="round" vector-effect="non-scaling-stroke"/></g></svg>')
    ini, fin = serie[0], serie[-1]
    pie = (f'<div class="extremos"><span>{_dm(ini[0])}<b class="num">{ui.soles(ini[1])}</b></span>'
           f'<span class="mm">Mín {ui.soles(menor)} · Máx {ui.soles(mayor)}</span>'
           f'<span class="der">Hoy<b class="num">{ui.soles(fin[1])}</b></span></div>')
    return f"{svg}{pie}"


def reparto(partes: list[tuple[str, float, str]]) -> str:
    """Una sola barra dividida en partes (nombre, monto, color), con la lista de cada parte debajo."""
    total = sum(m for _, m, _ in partes) or 1
    trozos = "".join(f'<i style="width:{m / total * 100:.2f}%;background:{c}" title="{ui.esc(n)}"></i>' for n, m, c in partes if m)
    leyenda = "".join(
        f'<li><i style="background:{c}"></i><span>{ui.esc(n)}</span><b class="num">{ui.soles(m)}</b><em>{m / total * 100:.0f} %</em></li>' for n, m, c in partes)
    return f'<div class="m3k-reparto"><div class="barra" role="img" aria-label="Reparto de lo cobrado">{trozos}</div><ul>{leyenda}</ul></div>'


def columnas(datos: list[tuple[str, float, bool]], vacio_txt: str = "") -> str:
    """Una columna por periodo (rótulo, monto, resaltada). El monto va sobre la columna, así una sola barra no parece un bloque sin sentido."""
    mayor = max((v for _, v, _ in datos), default=0) or 1
    cols = []
    for i, (rotulo, valor, resaltar) in enumerate(datos):
        alto = max(3, valor / mayor * 100) if valor else 0
        cols.append(
            f'<div class="c{" act" if resaltar else ""}" title="{ui.esc(rotulo)}: {ui.soles(valor)}"><div class="barras">'
            f'{f'<div class="col" style="height:{alto:.0f}%"><span class="val num">{_corto(valor)}</span><i class="cob" style="animation-delay:{i * 0.06:.2f}s"></i></div>' if valor else ""}'
            f'</div><span class="rot">{ui.esc(rotulo)}</span></div>')
    return f'<div class="m3k-sem una" style="grid-template-columns:repeat({max(1, len(datos))},minmax(0,1fr))">{"".join(cols)}</div>'


def pares(datos: list[tuple[str, float, float, bool]]) -> str:
    """Dos barras por mes: lo prestado (azul) y lo cobrado (verde), con su monto encima y una leyenda."""
    mayor = max((max(a, b) for _, a, b, _ in datos), default=0) or 1
    cols = []
    for i, (rotulo, prestado, cobrado, resaltar) in enumerate(datos):
        def barra(v: float, clase: str) -> str:
            alto = max(4, v / mayor * 100) if v else 0
            return (f'<div class="bp {clase}" style="height:{alto:.0f}%"><span class="num">{_corto(v)}</span></div>' if v else f'<div class="bp {clase} cero"><span class="num">0</span></div>')
        cols.append(f'<div class="mes{" act" if resaltar else ""}" title="{ui.esc(rotulo)}: prestaste {ui.soles(prestado)}, te volvió {ui.soles(cobrado)}">'
                    f'<div class="par">{barra(prestado, "pre")}{barra(cobrado, "cob")}</div><span class="rot">{ui.esc(rotulo)}</span></div>')
    leyenda = (f'<div class="leyenda"><span><i style="background:{ui.TONOS["info"]}"></i>Prestaste</span>'
               f'<span><i style="background:{ui.TONOS["ok"]}"></i>Te volvió (cobros)</span></div>')
    return f'<div class="m3k-pares" style="grid-template-columns:repeat({max(1, len(datos))},minmax(0,1fr))">{"".join(cols)}</div>{leyenda}'


def cascada(filas: list[tuple[str, float, str]]) -> str:
    """Cómo se formó un saldo: filas (nombre, monto, tipo) con tipo «mas», «menos» o «total»; la longitud de cada barra compara los montos."""
    mayor = max((abs(m) for _, m, _ in filas), default=0) or 1
    colores = {"mas": ui.TONOS["ok"], "menos": ui.TONOS["aviso"], "total": ui.TONOS["info"]}
    out = []
    for i, (nombre, monto, tipo) in enumerate(filas):
        ancho = max(1.5, abs(monto) / mayor * 100) if monto else 0
        signo = {"mas": "+ ", "menos": "− ", "total": ""}[tipo]
        out.append(
            f'<div class="fila {tipo}"><span class="n">{ui.esc(nombre)}</span>'
            f'<div class="pista"><i style="width:{ancho:.1f}%;background:{colores[tipo]};animation-delay:{i * 0.07:.2f}s"></i></div>'
            f'<b class="num">{signo}{ui.soles(abs(monto))}</b></div>')
    return f'<div class="m3k-cascada">{"".join(out)}</div>'


def comparar(filas: list[tuple[str, float, float]]) -> str:
    """Una barra por grupo (nombre, logrado, meta): cuánto de la meta ya se logró, con «S/ logrado de S/ meta» al lado."""
    out = []
    for i, (nombre, logrado, meta) in enumerate(filas):
        pct = 0 if meta <= 0 else min(100.0, max(0.0, logrado / meta * 100))
        out.append(
            f'<div class="fila"><span class="n">{ui.esc(nombre)}</span>'
            f'<div class="pista"><i style="width:{pct:.1f}%;background:{ui.TONOS["ok"]};animation-delay:{i * 0.07:.2f}s"></i></div>'
            f'<b class="num" style="white-space:nowrap">{ui.soles(logrado)} <small style="font-weight:400;color:{ui.TEXTO_SUAVE}">de {ui.soles(meta)} · {pct:.0f} %</small></b></div>')
    return f'<div class="m3k-cascada">{"".join(out)}</div>'


def lineas(meses: list[str], real: list[float], proyectada: list[float], fin_mes: str = "", vencido: float = 0.0) -> str:
    """Dos curvas acumuladas mes a mes: la ganancia real (llena) y la proyectada (punteada), con los valores finales debajo."""
    if len(meses) < 2:
        return '<div class="m3k-aldia"><span>Se necesitan al menos dos meses con movimiento para dibujar la curva.</span></div>'
    mayor = max(max(real), max(proyectada), 1.0)
    n = len(meses) - 1

    def trazo(valores: list[float]) -> str:
        return " ".join(f'{"M" if i == 0 else "L"}{i / n * 600:.1f} {128 - v / mayor * 108:.1f}' for i, v in enumerate(valores))
    rejilla = "".join(f'<line x1="0" x2="600" y1="{y}" y2="{y}" stroke="#2A2A2D" stroke-width="1" vector-effect="non-scaling-stroke"/>' for y in (20, 74, 128))
    svg = (f'<svg class="lin" viewBox="0 0 600 140" preserveAspectRatio="none" role="img" aria-label="Ganancia real y proyectada acumuladas">{rejilla}'
           f'<g class="revela"><path d="{trazo(real)} L600 140 L0 140 Z" fill="{ui.TONOS["ok"]}" fill-opacity=".10"/>'
           f'<path d="{trazo(proyectada)}" fill="none" stroke="{ui.TONOS["info"]}" stroke-width="2" stroke-dasharray="6 5" vector-effect="non-scaling-stroke"/>'
           f'<path d="{trazo(real)}" fill="none" stroke="{ui.TONOS["ok"]}" stroke-width="2.4" stroke-linejoin="round" vector-effect="non-scaling-stroke"/></g></svg>')
    rotulos = "".join(f"<span>{ui.esc(m)}</span>" for m in meses)
    # montos en el eje vertical, para saber cuánto vale cada altura
    ejey = "".join(f'<span class="y" style="top:{y / 140 * 100:.1f}%">{ui.soles(v)}</span>' for y, v in ((20, mayor), (74, mayor / 2), (128, 0)))
    leyenda = (f'<div class="leyenda"><span><i style="background:{ui.TONOS["ok"]}"></i>Ganado</span>'
               f'<span><i style="background:{ui.TONOS["info"]}"></i>Previsto</span></div>')
    ganado, previsto = real[-1], proyectada[-1]
    pct = (ganado / previsto * 100) if previsto else 0
    resumen = (f'<div class="m3k-lin-res">Ganaste <b class="num">{ui.soles(ganado)}</b> de <b class="num">{ui.soles(previsto)}</b> (<b>{pct:.0f} %</b>)</div>')
    if vencido > 0.004:
        veredicto = ui.chip(f"Atención: {ui.soles(vencido)} vencidos", "malo")
    else:
        veredicto = ui.chip("Al día: nadie atrasado", "ok")
    return f'<div class="m3k-lin">{svg}{ejey}</div><div class="m3k-ejex">{rotulos}</div>{leyenda}{resumen}<div style="margin-top:.4rem">{veredicto}</div>'


def anillo(pct: float, color: str, centro: str, sub: str = "", tam: int = 150) -> str:
    """Medidor circular: un anillo que se llena hasta `pct` (0 a 100) con el número en el centro."""
    pct = max(0.0, min(100.0, pct))
    return (f'<div class="m3k-anillo" style="--p:{pct:.1f};--c:{color};--t:{tam}px" role="img" aria-label="{ui.esc(centro)} {ui.esc(sub)}">'
            f'<div class="n"><b class="num">{ui.esc(centro)}</b><small>{ui.esc(sub)}</small></div></div>')


def pastel(partes: list[tuple[str, float, str]], centro: str, sub: str = "") -> str:
    """Anillo dividido en partes (nombre, monto, color) con su lista al lado."""
    total = sum(m for _, m, _ in partes) or 1
    acum, tramos = 0.0, []
    for _, m, c in partes:
        if m:
            tramos.append(f"{c} {acum:.2f}% {acum + m / total * 100:.2f}%")
            acum += m / total * 100
    fondo = f"conic-gradient({', '.join(tramos)})" if tramos else "#252a3a"
    lista = "".join(f'<li><i style="background:{c}"></i><span>{ui.esc(n)}</span><b class="num">{ui.soles(m)}</b><em>{m / total * 100:.0f} %</em></li>' for n, m, c in partes)
    return (f'<div class="m3k-pastel"><div class="m3k-anillo" style="background:{fondo};--t:120px"><div class="n"><b class="num">{ui.esc(centro)}</b><small>{ui.esc(sub)}</small></div></div>'
            f'<ul class="m3k-reparto-lista">{lista}</ul></div>')


def ranking(filas: list[dict]) -> str:
    """Clientes que más te deben: lista con un punto de semáforo, el nombre, la nota de atraso y el monto (sin barras)."""
    if not filas:
        return '<div class="m3k-aldia"><span>Nadie te debe en este momento.</span></div>'
    color = {"verde": ui.TONOS["ok"], "amarillo": ui.TONOS["aviso"], "rojo": ui.TONOS["malo"]}
    out = []
    mayor = max((f["debe"] for f in filas), default=0) or 1
    for i, f in enumerate(filas):
        nota = ("Al día" if f["semaforo"] == "verde" else f'{f["cuotas_vencidas"]} cuota(s) · {f["atraso_max"]} d de atraso')
        c = color[f["semaforo"]]
        out.append(
            f'<li><span class="pos">{i + 1}</span><i class="sem" style="background:{c};box-shadow:0 0 8px {c}"></i>'
            f'<span class="n" title="{ui.esc(f["cliente"])}">{ui.esc(f["cliente"])}<small style="color:{c}">{ui.esc(nota)}</small></span>'
            f'<b class="num">{ui.soles(f["debe"])}</b>'
            f'<span class="barra"><i style="width:{max(4.0, f["debe"] / mayor * 100):.0f}%;background:linear-gradient(90deg,{c},#B8F53A);--d:{i * 0.12:.2f}s"></i></span></li>')
    return f'<ol class="m3k-top">{"".join(out)}</ol>'


def rentabilidad(filas: list[dict]) -> str:
    """Por modalidad: una ficha con lo ganado por cada S/ 100 prestados y un anillo con la parte del capital que ya volvió."""
    if not filas:
        return '<div class="m3k-aldia"><span>Aún no hay créditos para comparar.</span></div>'
    fichas = []
    for f in filas:
        fichas.append(
            f'<div class="ficha"><div class="m3k-anillo mini" style="--p:{max(0, min(100, f["volvio_pct"] * 100)):.1f};--c:{ui.TONOS["ok"]};--t:62px">'
            f'<div class="n"><b class="num">{f["volvio_pct"] * 100:.0f}%</b></div></div>'
            f'<div class="d"><span class="nom">{ui.esc(f["nombre"])}</span><b class="num">{ui.soles(f["ganancia_total"])} <em>ganados</em></b>'
            f'<small>de {ui.soles(f["invertido_total"])} prestados = {f["por_cada_100"]:.1f} % · {f["creditos_total"]} crédito(s)</small></div></div>')
    return f'<div class="m3k-fichas">{"".join(fichas)}</div>'


MESES_LARGO = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "setiembre", "octubre", "noviembre", "diciembre"]


def calendario(anio: int, mes: int, dias: dict, hoy) -> str:
    """Calendario del mes (lunes a domingo). Cada día muestra las cuotas que VENCEN ese día y su estado:
    verde = ya pagada (sin importar cuándo se pagó), rojo = vencida sin pagar, gris = aún no vence."""
    import calendar
    cab = "".join(f'<div class="cab">{d}</div>' for d in DIAS)
    celdas = []
    for semana in calendar.Calendar(firstweekday=0).monthdayscalendar(anio, mes):
        for k, d in enumerate(semana):
            if d == 0:
                celdas.append('<div class="dia vacio"></div>')
                continue
            info = {"esperado": 0, "cobrado": 0, "pendiente": 0, "por_vencer": 0, **dias.get(d, {})}
            pagada_todo = info["esperado"] > 0 and info["pendiente"] == 0 and info["por_vencer"] == 0
            alfa = 0.0 if not info["esperado"] else (0.55 if pagada_todo else 0.12 + 0.3 * info["cobrado"] / info["esperado"] if info["cobrado"] else 0.0)
            fondo = f"background:rgba(126,220,106,{alfa:.2f});" if alfa else ""
            hoy_cls = " hoy" if (anio, mes, d) == (hoy.year, hoy.month, hoy.day) else ""
            falta = (date(anio, mes, d) - hoy).days
            if info["por_vencer"] and 0 <= falta <= 7:  # vence esta semana: se destaca para cobrar pronto
                hoy_cls += " pronto"
            dom = " dom" if k == 6 else ""
            lineas = ""
            if info["cobrado"]:
                lineas += f'<span class="l cob num"><i>Pagado </i>{_corto(info["cobrado"])}</span>'
            if info["pendiente"]:
                lineas += f'<span class="l atr num"><i>Atrasado </i>{_corto(info["pendiente"])}</span>'
            if info["por_vencer"]:
                lineas += f'<span class="l {"pro" if falta <= 7 and falta >= 0 else "ven"} num"><i>Por pagar </i>{_corto(info["por_vencer"])}</span>'
            lado = " izq" if k <= 1 else (" der" if k >= 5 else "")
            tip = ""
            if info["esperado"]:
                tip = (f'<span class="tip{lado}"><strong>Cuotas que vencen el {d} de {MESES_LARGO[mes - 1]}</strong>'
                       f'<em>Total de las cuotas</em><u class="num">{ui.soles(info["esperado"])}</u>'
                       f'<em class="v">Ya pagado</em><u class="num v">{ui.soles(info["cobrado"])}</u>'
                       + (f'<em class="r">Atrasado (venció y no se pagó)</em><u class="num r">{ui.soles(info["pendiente"])}</u>' if info["pendiente"] else "")
                       + (f'<em>Por pagar (aún no vence)</em><u class="num">{ui.soles(info["por_vencer"])}</u>' if info["por_vencer"] else "") + '</span>')
            celdas.append(f'<div class="dia{hoy_cls}{dom}" style="{fondo}"><b>{d}</b>{lineas}{tip}</div>')
    tot = {c: sum(d.get(c, 0) for d in dias.values()) for c in ("esperado", "cobrado", "pendiente", "por_vencer")}
    resumen = (f'<div class="m3k-calres"><span>Cuotas del mes<b class="num">{ui.soles(tot["esperado"])}</b></span>'
               f'<span class="v">Ya pagado<b class="num">{ui.soles(tot["cobrado"])}</b></span>'
               f'<span class="r">Atrasado<b class="num">{ui.soles(tot["pendiente"])}</b></span>'
               f'<span>Por pagar<b class="num">{ui.soles(tot["por_vencer"])}</b></span></div>')
    prox = ""
    if (anio, mes) >= (hoy.year, hoy.month):  # siguiente día con cuotas por vencer (hoy o más adelante)
        sig = next((d for d in sorted(dias) if dias[d].get("por_vencer") and date(anio, mes, d) >= hoy), None)
        if sig:
            n = (date(anio, mes, sig) - hoy).days
            cuando = "hoy" if n == 0 else "mañana" if n == 1 else f"en {n} días"
            fd = date(anio, mes, sig)
            prox = (f'<div class="m3k-prox"><span>📅 Próximo cobro</span><b>{DIAS[fd.weekday()]} {sig} {MESES[mes - 1]} · '
                    f'<span class="num">{ui.soles(dias[sig]["por_vencer"])}</span></b><em>{cuando}</em></div>')
        else:
            prox = '<div class="m3k-prox"><span>📅 Próximo cobro</span><b>No quedan cuotas por vencer este mes</b></div>'
    leyenda = ('<div class="leyenda"><span><i style="background:rgba(126,220,106,.7)"></i>Pagada</span>'
               '<span class="p7"><i style="background:#7C6CF0"></i>Vence en 7 días</span>'
               '<span class="r">Venció y no se pagó</span><span>Más adelante</span></div>')
    return f'{resumen}{prox}<div class="m3k-cal">{cab}{"".join(celdas)}</div>{leyenda}'


def alertas(lista: list[dict]) -> str:
    """Franja de avisos para actuar hoy; si no hay ninguno, un mensaje de que todo está en orden."""
    if not lista:
        return '<div class="m3k-alertas"><span class="al ok">✓ Todo en orden: nada urgente hoy</span></div>'
    iconos = {"malo": "⚠️", "aviso": "🔔", "info": "📅"}
    return '<div class="m3k-alertas">' + "".join(f'<span class="al {a["tono"]}">{iconos.get(a["tono"], "•")} {ui.esc(a["texto"])}</span>' for a in lista) + "</div>"


def cuotas(lista: list[dict]) -> str:
    """Una tarjeta por cuota (n, vence, monto, pagado, estado, atraso), con el color de su estado y lo pagado como barra."""
    tarjetas = []
    for i, c in enumerate(lista):
        nombre, tono = ui.ESTADOS_CUOTA.get(c["estado"], (c["estado"], "neutro"))
        color = ui.TONOS[tono]
        pct = min(100.0, c["pagado"] / c["monto"] * 100) if c["monto"] else 0
        if c["estado"] == "vencida" and c.get("atraso"):
            nota = f'{c["atraso"]} días de atraso'
        elif c["estado"] == "parcial":
            nota = f'Pagado {ui.soles(c["pagado"])}'
        else:
            nota = nombre
        tarjetas.append(
            f'<div class="m3k-dia" style="border-top:3px solid {color};animation-delay:{min(i * 0.025, 0.5):.2f}s"><div class="d">Cuota {c["n"]}</div>'
            f'<div class="m num">{ui.soles(c["monto"])}</div><div class="n">{ui.esc(ui.fecha_dia(c["vence"]))}</div>'
            f'<div class="n" style="color:{color};font-weight:600">{ui.esc(nota)}</div>'
            f'<div class="nivel"><i style="width:{pct:.0f}%;background:{color}"></i></div></div>')
    return f'<div class="m3k-dias cuotas">{"".join(tarjetas)}</div>'


def todo_al_dia(total: float) -> str:
    """Reemplaza a la dona cuando no hay nada atrasado: un anillo de un solo color no aporta información."""
    return (f'<div class="m3k-aldia"><b class="num">{ui.soles(total)}</b>'
            f'<span>es lo que te deben en total y <strong>nada está vencido</strong>.</span></div>')
