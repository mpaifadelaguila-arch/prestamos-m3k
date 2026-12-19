import compartir
import recibo_imagen

D = {"titulo": "Recibo de cobro", "folio": "M3K-P-00005", "anulado": False, "motivo": "", "cronograma": None,
     "bloque1": [("Fecha", "Sáb 21/11/2026"), ("Cliente", "Ana Torres Quispe")],
     "bloque2": [("TOTAL COBRADO", "S/ 75.00", True), ("Saldo del crédito tras este cobro", "S/ 225.00", False)]}


def test_telefono_peru_y_internacional():
    assert compartir.telefono_wa("900 000 111") == "51900000111"
    assert compartir.telefono_wa("+51 900 000 222") == "51900000222"
    assert compartir.telefono_wa("") is None and compartir.telefono_wa("123") is None


def test_mensaje_y_enlace():
    m = compartir.mensaje(D, "ANA TORRES QUISPE")
    assert "Ana" in m and "S/ 75.00" in m and "M3K-P-00005" in m
    assert compartir.enlace_chat("900000111", m).startswith("https://wa.me/51900000111?text=")
    assert compartir.enlace_chat(None, m) is None


def test_imagen_png_valida_y_anulado():
    assert recibo_imagen.generar(D)[:8] == b"\x89PNG\r\n\x1a\n"
    assert recibo_imagen.generar(dict(D, anulado=True, motivo="error de monto"))[:4] == b"\x89PNG"


def test_recibo_de_prestamo_cancelado():
    c = dict(D, cancelado=True, bloque2=D["bloque2"] + [("Estado del crédito", "CANCELADO", True)])
    assert "CANCELADO" in compartir.mensaje(c, "ANA TORRES") and "Saldo del crédito" not in compartir.mensaje(c, "ANA")
    assert recibo_imagen.generar(c)[:4] == b"\x89PNG"
    assert len(recibo_imagen.generar(c)) != len(recibo_imagen.generar(D))


def test_recordatorio_de_pago():
    v = compartir.recordatorio("ANA TORRES QUISPE", "S/ 180.00", True, 3)
    assert v.startswith("Hola Ana,") and "S/ 180.00" in v and "vencido" in v and "0003" in v
    h = compartir.recordatorio("", "S/ 75.00", False)
    assert h.startswith("Hola,") and "hoy" in h and "préstamo" not in h


def test_recordatorio_vencido_con_atraso():
    v = compartir.recordatorio("Ana", "S/ 360.00", True, 3, atraso=5, cuotas_vencidas=2)
    assert "2 cuotas" in v and "5 días de atraso" in v and "¿a qué hora" in v
    assert "1 día de atraso" in compartir.recordatorio("Ana", "S/ 1.00", True, None, 1, 1)
