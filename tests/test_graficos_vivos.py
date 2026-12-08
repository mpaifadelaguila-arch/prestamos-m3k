"""Los gráficos interactivos del tablero: documentos HTML completos, con sus datos y botones."""

import graficos_vivos as gv

COLORES = {"Efectivo": "#4CD6A0", "Yape": "#9B7BFF", "Plin": "#35C3E8"}


def test_curva_lleva_los_datos_y_los_dos_botones():
    html = gv.curva(["nov 26", "dic 26"], [132.5, 247.5], [175.0, 410.0], "sub")
    assert html.startswith("<!doctype html>") and gv.CDN in html
    assert '["nov 26", "dic 26"]' in html and "[132.5, 247.5]" in html and "[175.0, 410.0]" in html
    assert html.count("<button") == 2 and "Ganado" in html and "Previsto" in html


def test_barras_tienen_cuatro_botones_y_una_curva_sobre_las_barras():
    html = gv.barras(["nov 26", "dic 26"], [2050.0, 0.0], [795.0, 690.0])
    assert html.count("<button") == 4
    assert 'data-v="a" class=on' in html and 'data-v="k" class=on' in html
    assert "[2050.0, 0.0]" in html and "[795.0, 690.0]" in html and "bezierCurveTo" in html


def test_medios_sin_datos_devuelve_vacio_y_con_un_solo_juego_no_pone_botones():
    assert gv.medios({}, {}, COLORES) == ""
    solo = gv.medios({"Efectivo": 945.0, "Yape": 360.0}, {}, COLORES)
    assert "<button" not in solo and "Efectivo" in solo
    ambos = gv.medios({"Efectivo": 945.0}, {"Yape": 1450.0}, COLORES)
    assert ambos.count("<button") == 2 and 'data-v="c" class=on' in ambos


def test_los_textos_no_rompen_el_documento():
    html = gv.curva(["</script><b>"], [1.0], [2.0], 'sub "raro" <i>')
    assert html.count("</script>") == 2  # solo los dos de la plantilla: el texto raro no cierra el script
    assert "&lt;i&gt;" in html
