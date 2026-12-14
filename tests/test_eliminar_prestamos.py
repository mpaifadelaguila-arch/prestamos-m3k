from datetime import date, timedelta

import calculos as calc
import datos
import operaciones as ops


def _db_con_tres():
    hoy = calc.hoy()
    db = datos.vacio()
    c = ops.crear_cliente(db, "Cliente Uno", "11111111")
    ops.cambiar_capital_base(db, 10000, "prueba")
    ps = [ops.crear_prestamo(db, c["id"], 100 * (i + 1), 20, "semanal", hoy, hoy_=hoy) for i in range(3)]
    return db, ps, hoy


def test_eliminar_anulado_renumera_sin_huecos():
    db, ps, hoy = _db_con_tres()
    ops.anular_prestamo(db, ps[1]["id"], "error", hoy_=hoy)
    assert ops.eliminar_anulados(db) == 1
    assert [p["numero"] for p in db["prestamos"]] == [1, 2]
    assert [p["monto"] for p in db["prestamos"]] == [100, 300]
    assert db["contadores"]["prestamo"] == 2
    assert not any("0002" in a["detalle"] and a["accion"] == "Crédito anulado" for a in db["auditoria"])
    nuevo = ops.crear_prestamo(db, db["clientes"][0]["id"], 50, 20, "semanal", hoy, hoy_=hoy)
    assert nuevo["numero"] == 3


def test_eliminar_prestamo_con_cobro_vigente_se_rechaza():
    db, ps, hoy = _db_con_tres()
    ops.registrar_pago(db, ps[0]["id"], hoy, 10, hoy_=hoy)
    try:
        ops.eliminar_prestamo(db, ps[0]["id"])
    except ValueError:
        pass
    else:
        raise AssertionError("debía rechazar")
    assert len(db["prestamos"]) == 3


def test_eliminar_no_cambia_caja():
    db, ps, hoy = _db_con_tres()
    ops.anular_prestamo(db, ps[2]["id"], "error", hoy_=hoy)
    antes = calc.resumen_caja(db)["liquidez"]
    ops.eliminar_anulados(db)
    assert calc.resumen_caja(db)["liquidez"] == antes
