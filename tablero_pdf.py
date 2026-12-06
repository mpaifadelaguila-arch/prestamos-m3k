"""PDF del tablero de Resultados (A4 horizontal): cifras principales y las tablas del periodo, listo para guardar o enviar."""

import html
import io


def generar(titulo: str, filtro: str, cifras: list[tuple[str, str, str]], tablas: list[tuple[str, list[str], list[list[str]]]], avisos: list[str]) -> bytes:
    """`cifras`: (etiqueta, valor, nota). `tablas`: (título, encabezados, filas). `avisos`: textos de las alertas de hoy."""
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    verde, gris, fondo = colors.HexColor("#1F6B4F"), colors.HexColor("#5A6B62"), colors.HexColor("#E8EEEA")
    base = ParagraphStyle("base", fontName="Helvetica", fontSize=9, leading=12)
    esc = lambda t: html.escape(str(t))
    ancho = landscape(A4)[0] - 24 * mm

    elementos = [Paragraph("M3K · PRÉSTAMOS PERSONALES", ParagraphStyle("m", parent=base, fontSize=8, textColor=verde, fontName="Helvetica-Bold")),
                 Paragraph(esc(titulo), ParagraphStyle("t", parent=base, fontName="Helvetica-Bold", fontSize=18, leading=22, textColor=verde)),
                 Paragraph(esc(filtro), ParagraphStyle("f", parent=base, textColor=gris)), Spacer(1, 6)]

    if cifras:
        celdas = [[Paragraph(f'<font size="7" color="#5A6B62">{esc(e).upper()}</font><br/><b><font size="13">{esc(v)}</font></b><br/><font size="7" color="#5A6B62">{esc(n)}</font>', base)
                   for e, v, n in cifras]]
        t = Table(celdas, colWidths=[ancho / len(cifras)] * len(cifras))
        t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#9AA79F")), ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#C9D3CD")),
                               ("BACKGROUND", (0, 0), (-1, -1), fondo), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                               ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
        elementos += [t, Spacer(1, 8)]

    if avisos:
        elementos += [Paragraph("<b>Avisos de hoy:</b> " + esc(" · ".join(avisos)), base), Spacer(1, 8)]

    for nombre, cab, filas in tablas:
        if not filas:
            continue
        datos = [cab] + [[str(c) for c in f] for f in filas]
        tabla = Table(datos, colWidths=[ancho / len(cab)] * len(cab), repeatRows=1)
        tabla.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "Helvetica"), ("FONTSIZE", (0, 0), (-1, -1), 8.5), ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                                   ("BACKGROUND", (0, 0), (-1, 0), fondo), ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9AA79F")),
                                   ("ALIGN", (1, 0), (-1, -1), "RIGHT"), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
        elementos.append(KeepTogether([Paragraph(f"<b>{esc(nombre)}</b>", ParagraphStyle("h", parent=base, fontSize=10, leading=14, textColor=verde)), Spacer(1, 3), tabla, Spacer(1, 10)]))

    buffer = io.BytesIO()
    SimpleDocTemplate(buffer, pagesize=landscape(A4), leftMargin=12 * mm, rightMargin=12 * mm, topMargin=10 * mm, bottomMargin=10 * mm,
                      title=titulo, author="M3K Préstamos").build(elementos)
    return buffer.getvalue()
