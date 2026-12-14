"""Pruebas de las reglas de negocio con los mismos números que mostraba la app anterior."""

from datetime import date

import pytest

import calculos as calc
import datos
import operaciones as ops

HOY = date(2026, 11, 15)  # domingo


def _db_base():
    db = datos.vacio()
    db["config"]["capital_base"] = 5000.0
    ana = ops.crear_cliente(db, "Ana Torres Quispe", "00000001", "900000001")
    luis = ops.crear_cliente(db, "Luis Ramos Huamán", "00000002")
    return db, ana, luis


def test_total_y_cuotas_coinciden_con_la_app_anterior():
    assert calc.total_a_pagar(600, 20) == 720.0
    assert calc.total_a_pagar(500, 20) == 600.0
    sem = calc.generar_cronograma(600, 20, "semanal", date(2026, 8, 19))
    assert [c["monto"] for c in sem] == [180.0] * 4
    dia = calc.generar_cronograma(1000, 20, "diario", date(2026, 11, 15))
    assert len(dia) == 24 and sum(c["monto"] for c in dia) == 1200.0
    assert len(calc.generar_cronograma(1000, 20, "final", date(2026, 11, 15))) == 1


def test_la_ultima_cuota_absorbe_los_centimos():
    cuotas = calc.generar_cronograma(1000, 20, "semanal", date(2026, 11, 2))  # 1200 / 4 exacto
    assert sum(c["monto"] for c in cuotas) == 1200.0
    cuotas = calc.generar_cronograma(100, 17, "diario", date(2026, 11, 2))  # 117 / 24 no es exacto
    assert round(sum(c["monto"] for c in cuotas), 2) == 117.0


def test_los_domingos_no_cuentan_como_dia_de_cobro():
    assert calc.trasladar_domingo(date(2026, 11, 15)) == date(2026, 11, 16)  # domingo -> lunes
    assert calc.trasladar_domingo(date(2026, 11, 14)) == date(2026, 11, 14)  # sábado igual
    # Diario: 24 cuotas en 24 días de trabajo distintos (lunes a sábado), sin dos cuotas el mismo día.
    dia = calc.generar_cronograma(1000, 20, "diario", date(2026, 11, 1))
    fechas = [calc.fecha(q["vence"]) for q in dia]
    assert len(set(fechas)) == 24 and all(f.weekday() != 6 for f in fechas)
    assert fechas[0] == date(2026, 11, 2) and fechas[-1] == date(2026, 11, 28)  # 4 semanas de lunes a sábado
    # Pago único: día de trabajo 24, igual que la última cuota diaria.
    assert calc.fecha(calc.generar_cronograma(1000, 20, "final", date(2026, 11, 1))[0]["vence"]) == fechas[-1]
    # Semanal desembolsado un domingo: cada vencimiento cae en domingo y pasa al lunes.
    sem = calc.generar_cronograma(400, 20, "semanal", date(2026, 11, 15))
    assert [calc.fecha(q["vence"]) for q in sem] == [date(2026, 11, 23), date(2026, 11, 30), date(2026, 12, 7), date(2026, 12, 14)]


def test_cuadre_de_caja_y_cartera_de_las_capturas():
    """Caja 4,380 = 5,000 - 1,100 desembolsados + 480 cobrados; por cobrar 840; ganancia 220."""
    db, ana, _ = _db_base()
    p1 = ops.crear_prestamo(db, ana["id"], 600, 20, "semanal", date(2026, 8, 19), hoy_=HOY)
    p3 = ops.crear_prestamo(db, ana["id"], 500, 20, "semanal", date(2026, 8, 2), hoy_=HOY)
    ops.registrar_pago(db, p1["id"], "2026-09-03", 180, hoy_=HOY)
    ops.registrar_pago(db, p3["id"], "2026-08-24", 150, hoy_=HOY)
    ops.registrar_pago(db, p3["id"], "2026-09-03", 150, hoy_=HOY)

    assert calc.resumen_caja(db)["liquidez"] == 4380.0
    evals = calc.evaluar_cartera(db, HOY)
    ind = calc.indicadores(db, evals, HOY)
    assert ind["por_cobrar"] == 840.0
    assert ind["vencido"] == 840.0
    assert ind["ganancia_proyectada"] == 220.0
    assert ind["cuotas_vencidas"] == 5
    # El capital en calle ya descuenta lo recuperado (la app anterior mostraba 1,100).
    assert ind["capital_en_calle"] == pytest.approx(1100 - 480 * 1100 / 1320, abs=0.01)
    assert ind["capital_en_calle"] < 1100


def test_estados_de_cuota_y_antiguedad():
    db, ana, _ = _db_base()
    p = ops.crear_prestamo(db, ana["id"], 600, 20, "semanal", date(2026, 10, 1), hoy_=HOY)
    ops.registrar_pago(db, p["id"], "2026-10-07", 100, hoy_=HOY)  # abono parcial a la cuota 1
    ev = calc.evaluar_cartera(db, HOY)[p["id"]]
    assert ev["cuotas"][0]["estado"] == "vencida" and ev["cuotas"][0]["saldo"] == 80.0
    assert ev["estado"] == "vencido" and ev["atraso_max"] > 0
    antig = calc.antiguedad_mora(calc.evaluar_cartera(db, HOY))
    assert sum(f["monto"] for f in antig) == ev["vencido"]


def test_costo_efectivo_pago_unico_y_semanal():
    cuotas = calc.generar_cronograma(1000, 20, "final", date(2026, 11, 2))
    ce = calc.costo_efectivo(1000, cuotas, date(2026, 11, 2))
    dias = (calc.fecha(cuotas[0]["vence"]) - date(2026, 11, 2)).days
    assert ce["tea"] == pytest.approx(1.2 ** (365 / dias) - 1, rel=1e-6)
    semanal = calc.generar_cronograma(1000, 20, "semanal", date(2026, 11, 2))
    # Devolver capital poco a poco encarece el crédito frente al pago único.
    assert calc.costo_efectivo(1000, semanal, date(2026, 11, 2))["tea"] > ce["tea"]
    assert calc.costo_efectivo(1000, calc.generar_cronograma(1000, 0, "final", date(2026, 11, 2)), date(2026, 11, 2))["tea"] == 0


def test_mora_se_cobra_primero_y_no_se_cuenta_como_cuota():
    db, ana, _ = _db_base()
    db["config"]["mora_diaria_pct"] = 1.0
    p = ops.crear_prestamo(db, ana["id"], 1000, 20, "final", date(2026, 10, 1), hoy_=HOY)
    ev = calc.evaluar_cartera(db, HOY)[p["id"]]
    assert ev["mora_pendiente"] > 0
    mora = ev["mora_pendiente"]
    pago = ops.registrar_pago(db, p["id"], HOY, mora + 100, hoy_=HOY)
    assert pago["monto_mora"] == mora and pago["monto_cuota"] == 100.0
    assert calc.evaluar_cartera(db, HOY)[p["id"]]["saldo"] == 1100.0


def test_validaciones_de_cobro():
    db, ana, _ = _db_base()
    p = ops.crear_prestamo(db, ana["id"], 600, 20, "semanal", date(2026, 11, 1), hoy_=HOY)
    with pytest.raises(ValueError, match="mayor a cero"):
        ops.registrar_pago(db, p["id"], HOY, 0, hoy_=HOY)
    with pytest.raises(ValueError, match="supera la deuda"):
        ops.registrar_pago(db, p["id"], HOY, 721, hoy_=HOY)
    with pytest.raises(ValueError, match="futura"):
        ops.registrar_pago(db, p["id"], date(2026, 11, 20), 10, hoy_=HOY)
    with pytest.raises(ValueError, match="anterior al desembolso"):
        ops.registrar_pago(db, p["id"], date(2026, 10, 1), 10, hoy_=HOY)


def test_anular_cobro_recalcula_saldo_y_caja_y_conserva_folio():
    db, ana, _ = _db_base()
    p = ops.crear_prestamo(db, ana["id"], 600, 20, "semanal", date(2026, 11, 1), hoy_=HOY)
    pago = ops.registrar_pago(db, p["id"], HOY, 180, hoy_=HOY)
    assert calc.resumen_caja(db)["liquidez"] == 5000 - 600 + 180
    with pytest.raises(ValueError, match="motivo"):
        ops.anular_pago(db, pago["id"], " ")
    ops.anular_pago(db, pago["id"], "Se registró dos veces", hoy_=HOY)
    assert calc.resumen_caja(db)["liquidez"] == 5000 - 600
    assert calc.evaluar_cartera(db, HOY)[p["id"]]["saldo"] == 720.0
    assert pago["folio"] == "M3K-P-00001"
    assert ops.registrar_pago(db, p["id"], HOY, 180, hoy_=HOY)["folio"] == "M3K-P-00002"


def test_anular_prestamo_solo_sin_cobros():
    db, ana, _ = _db_base()
    p = ops.crear_prestamo(db, ana["id"], 600, 20, "semanal", date(2026, 11, 1), hoy_=HOY)
    pago = ops.registrar_pago(db, p["id"], HOY, 180, hoy_=HOY)
    with pytest.raises(ValueError, match="cobros registrados"):
        ops.anular_prestamo(db, p["id"], "Error de digitación")
    ops.anular_pago(db, pago["id"], "Prueba", hoy_=HOY)
    ops.anular_prestamo(db, p["id"], "Error de digitación", hoy_=HOY)
    assert calc.resumen_caja(db)["liquidez"] == 5000.0


def test_clientes_validaciones_y_eliminacion():
    db, ana, luis = _db_base()
    with pytest.raises(ValueError, match="8 dígitos"):
        ops.crear_cliente(db, "Carlos Pérez", "123")
    with pytest.raises(ValueError, match="Ya existe"):
        ops.crear_cliente(db, "Otra Persona", "00000001")
    ops.crear_prestamo(db, ana["id"], 100, 20, "final", date(2026, 11, 1), hoy_=HOY)
    with pytest.raises(ValueError, match="desactívalo"):
        ops.eliminar_cliente(db, ana["id"])
    ops.eliminar_cliente(db, luis["id"])
    assert len(db["clientes"]) == 1
    ops.cambiar_estado_cliente(db, ana["id"], False)
    with pytest.raises(ValueError, match="cliente activo"):
        ops.crear_prestamo(db, ana["id"], 100, 20, "final", date(2026, 11, 1), hoy_=HOY)


def test_capital_base_exige_motivo_y_queda_en_auditoria():
    db, _, _ = _db_base()
    with pytest.raises(ValueError, match="motivo"):
        ops.cambiar_capital_base(db, 6000, "")
    ops.cambiar_capital_base(db, 6000, "Aporte del socio")
    assert db["config"]["capital_base"] == 6000.0
    assert "Capital base cambiado" in db["auditoria"][-1]["accion"]


def test_movimientos_de_caja_y_historial():
    db, ana, _ = _db_base()
    ops.registrar_movimiento(db, "aporte", 500, HOY, "Aporte", hoy_=HOY)
    ops.registrar_movimiento(db, "gasto", 40, HOY, "Movilidad", hoy_=HOY)
    assert calc.resumen_caja(db)["liquidez"] == 5000 + 500 - 40
    historial = calc.movimientos_caja(db)
    assert {h["tipo"] for h in historial} == {"Aporte de capital", "Gasto"}


def test_respaldo_json_ida_y_vuelta_y_validaciones():
    db = datos.ejemplo(HOY)
    copia = datos.desde_bytes(datos.a_bytes(db))
    assert calc.resumen_caja(copia) == calc.resumen_caja(db)
    with pytest.raises(ValueError, match="no es JSON"):
        datos.desde_bytes(b"esto no es json")
    with pytest.raises(ValueError, match="lista"):
        datos.desde_bytes(b'{"clientes": 5}')


def test_datos_de_ejemplo_son_coherentes():
    db = datos.ejemplo(HOY)
    evals = calc.evaluar_cartera(db, HOY)
    estados = {e["estado"] for e in evals.values()}
    assert estados == {"vencido", "vigente", "cancelado"}
    ind = calc.indicadores(db, evals, HOY)
    assert ind["por_cobrar"] > 0 and ind["vencido"] > 0
    assert all("00000" in c["dni"] for c in db["clientes"])  # nada de datos reales
    assert calc.cola_cobranza(db, evals, HOY)


def test_semanal_es_siempre_de_4_cuotas():
    cuotas = calc.generar_cronograma(400, 20, "semanal", date(2026, 11, 16))
    assert len(cuotas) == 4 and all(q["monto"] == 120.0 for q in cuotas) and sum(q["monto"] for q in cuotas) == 480.0
    assert calc.fecha(cuotas[-1]["vence"]) == date(2026, 12, 14)
    for n in (1, 2, 3, 5, 8):
        with pytest.raises(ValueError, match="4 cuotas"):
            calc.generar_cronograma(200, 20, "semanal", date(2026, 11, 16), n)


def test_mensual_paga_solo_interes_y_el_capital_al_final():
    # S/ 500 al 20 % por mes
    for meses, esperado in ((1, [600.0]), (2, [100.0, 600.0]), (3, [100.0, 100.0, 600.0])):
        c = calc.generar_cronograma(500, 20, "mensual", date(2026, 11, 3), meses=meses)
        assert [q["monto"] for q in c] == esperado
        assert sum(q["monto"] for q in c) == calc.total_a_pagar(500, 20, meses) == 500 + 100 * meses
        assert [q["capital"] for q in c] == [0.0] * (meses - 1) + [500.0]
    c = calc.generar_cronograma(500, 20, "mensual", date(2026, 11, 3), meses=3)
    assert [calc.fecha(q["vence"]) for q in c] == [date(2026, 12, 3), date(2027, 1, 4), date(2027, 2, 3)]  # 3/1/2027 es domingo: pasa al lunes
    for m in (0, 4):
        with pytest.raises(ValueError, match="1 a 3"):
            calc.generar_cronograma(500, 20, "mensual", date(2026, 11, 3), meses=m)


def test_mensual_el_dia_31_y_los_domingos():
    c = calc.generar_cronograma(500, 20, "mensual", date(2026, 1, 31), meses=3)
    assert [calc.fecha(q["vence"]) for q in c] == [date(2026, 2, 28), date(2026, 3, 31), date(2026, 4, 30)]  # el mes corto cae en su último día
    d = calc.generar_cronograma(500, 20, "mensual", date(2026, 10, 15))  # 15/11/2026 es domingo
    assert calc.fecha(d[0]["vence"]) == date(2026, 11, 16)


def test_mensual_el_capital_solo_vuelve_con_la_ultima_cuota():
    db = datos.vacio()
    db["config"]["capital_base"] = 2000.0
    c = ops.crear_cliente(db, "Ana Torres Quispe", "00000001")
    hoy = date(2027, 3, 1)
    pr = ops.crear_prestamo(db, c["id"], 500, 20, "mensual", date(2026, 11, 3), hoy_=date(2026, 11, 3), meses=3)
    assert pr["total"] == 800.0 and pr["meses"] == 3 and len(pr["cuotas"]) == 3
    ops.registrar_pago(db, pr["id"], date(2026, 12, 3), 100, hoy_=hoy)
    ops.registrar_pago(db, pr["id"], date(2027, 1, 3), 100, hoy_=hoy)
    e = calc.evaluar_prestamo(pr, db["pagos"], hoy)
    assert e["capital_recuperado"] == 0 and e["interes_cobrado"] == 200 and e["capital_pendiente"] == 500
    assert calc.indicadores(db, {pr["id"]: e}, hoy)["capital_en_calle"] == 500
    ops.registrar_pago(db, pr["id"], date(2027, 2, 3), 600, hoy_=hoy)
    e = calc.evaluar_prestamo(pr, db["pagos"], hoy)
    assert e["estado"] == "cancelado" and e["capital_recuperado"] == 500 and e["interes_cobrado"] == 300
    assert sorted(calc.capital_por_pago(db).values()) == [0.0, 0.0, 500.0]


def test_mensual_cuadra_en_contabilidad():
    import contabilidad as cont
    db = datos.vacio()
    db["config"]["capital_base"] = 2000.0
    c = ops.crear_cliente(db, "Ana Torres Quispe", "00000001")
    hoy = date(2027, 3, 1)
    pr = ops.crear_prestamo(db, c["id"], 500, 20, "mensual", date(2026, 11, 3), hoy_=date(2026, 11, 3), meses=2)
    ops.registrar_pago(db, pr["id"], date(2026, 12, 3), 100, hoy_=hoy)
    lib = cont.asientos(db, date(2026, 12, 20), date(2026, 12, 20))
    assert cont.balance_general(lib, date(2026, 12, 20))["cuadra"]
    lib = cont.asientos(db, hoy, hoy)
    assert cont.balance_general(lib, hoy)["cuadra"]


def test_mensual_a_fin_de_mes_prorratea_el_primer_tramo():
    # S/ 1,000 al 20 % por mes, entregados el 21/11/2026: 9 días hasta el 30/11 = 9 × 20/30 = 6 % = S/ 60
    c = calc.generar_cronograma(1000, 20, "mensual", date(2026, 11, 21), meses=3, fin_de_mes=True)
    assert [q["monto"] for q in c] == [60.0, 200.0, 200.0, 1200.0]
    assert [q["capital"] for q in c] == [0.0, 0.0, 0.0, 1000.0] and c[0]["dias"] == 9
    # 31/01/2027 y 28/02/2027 son domingo: se cobra el sábado anterior, dentro del mismo mes
    assert [calc.fecha(q["vence"]) for q in c] == [date(2026, 11, 30), date(2026, 12, 31), date(2027, 1, 30), date(2027, 2, 27)]
    for meses, interes in ((1, 260.0), (2, 460.0), (3, 660.0)):
        c = calc.generar_cronograma(1000, 20, "mensual", date(2026, 11, 21), meses=meses, fin_de_mes=True)
        assert sum(q["monto"] for q in c) == 1000 + interes and len(c) == meses + 1
    # entregado el último día del mes: no hay tramo corto
    c = calc.generar_cronograma(1000, 20, "mensual", date(2026, 11, 30), meses=2, fin_de_mes=True)
    assert [q["monto"] for q in c] == [200.0, 1200.0]
    # 22/12: 9 días = 6 %
    assert calc.generar_cronograma(1000, 20, "mensual", date(2026, 12, 22), meses=1, fin_de_mes=True)[0]["monto"] == 60.0


def test_fin_de_mes_antes_del_dia_limite_no_prorratea():
    # entregado el 6/12 (antes del día 20): sin tramo corto; la primera cuota es un mes completo a fin del mes siguiente
    c = calc.generar_cronograma(1000, 20, "mensual", date(2026, 12, 6), meses=2, fin_de_mes=True)
    assert [q["monto"] for q in c] == [200.0, 1200.0] and not any(q.get("dias") for q in c)
    assert [calc.fecha(q["vence"]) for q in c] == [date(2027, 1, 30), date(2027, 2, 27)]
    # el día límite (20) sí prorratea: 11 días
    assert calc.generar_cronograma(1000, 20, "mensual", date(2026, 12, 20), meses=1, fin_de_mes=True)[0]["dias"] == 11


def test_mensual_a_fin_de_mes_se_cobra_y_cuadra():
    import contabilidad as cont
    db = datos.vacio()
    db["config"]["capital_base"] = 3000.0
    c = ops.crear_cliente(db, "Ana Torres Quispe", "00000001")
    hoy = date(2027, 3, 5)
    pr = ops.crear_prestamo(db, c["id"], 1000, 20, "mensual", date(2026, 11, 21), hoy_=date(2026, 11, 21), meses=2, fin_de_mes=True)
    assert pr["fin_de_mes"] and pr["total"] == 1460.0 and len(pr["cuotas"]) == 3
    ops.registrar_pago(db, pr["id"], date(2026, 11, 30), 60, hoy_=hoy)
    ops.registrar_pago(db, pr["id"], date(2026, 12, 31), 200, hoy_=hoy)
    e = calc.evaluar_prestamo(pr, db["pagos"], hoy)
    assert e["capital_recuperado"] == 0 and e["interes_cobrado"] == 260 and e["saldo"] == 1200
    ops.registrar_pago(db, pr["id"], date(2027, 2, 1), 1200, hoy_=hoy)
    assert calc.evaluar_prestamo(pr, db["pagos"], hoy)["estado"] == "cancelado"
    assert cont.balance_general(cont.asientos(db, hoy, hoy), hoy)["cuadra"]


def test_tablero_cifras_y_filtros():
    db, ana, luis = _db_base()
    a = ops.crear_prestamo(db, ana["id"], 600, 20, "semanal", date(2026, 10, 19), n_cuotas=4, hoy_=HOY)  # total 720, cuotas de 180
    b = ops.crear_prestamo(db, luis["id"], 1000, 20, "diario", date(2026, 11, 2), hoy_=HOY)
    ops.registrar_pago(db, a["id"], date(2026, 10, 27), 180, hoy_=HOY)
    ops.registrar_pago(db, a["id"], date(2026, 11, 3), 180, hoy_=HOY)
    evals = calc.evaluar_cartera(db, HOY)

    t = calc.tablero(db, evals, HOY)
    assert t["invertido"] == 1600.0 and t["creditos_nuevos"] == 2
    assert t["cobrado"] == 360.0 and t["cobros"] == 2
    assert t["recuperado"] == 300.0 and t["ganancia_real"] == 60.0  # la mitad de 600/720 es capital
    assert t["ganancia_proyectada"] == 120.0 + 200.0
    assert round(t["recuperado"] + t["ganancia_real"], 2) == t["cobrado"]

    solo_sem = calc.tablero(db, evals, HOY, modalidad="semanal")
    assert solo_sem["invertido"] == 600.0 and solo_sem["ganancia_proyectada"] == 120.0 and solo_sem["cobrado"] == 360.0
    assert calc.tablero(db, evals, HOY, modalidad="diario")["cobrado"] == 0.0

    octubre = calc.tablero(db, evals, HOY, mes=(2026, 10))
    assert octubre["invertido"] == 600.0 and octubre["cobrado"] == 180.0
    assert octubre["ganancia_proyectada"] == 30.0  # solo vence la cuota del 26/10: 180 con 30 de interés
    assert calc.tablero(db, evals, HOY, modalidad="semanal", mes=(2026, 11))["ganancia_proyectada"] == 90.0  # 3 cuotas de noviembre
    noviembre = calc.tablero(db, evals, HOY, mes=(2026, 11))
    assert noviembre["invertido"] == 1000.0 and noviembre["cobrado"] == 180.0
    assert [(s["anio"], s["mes"]) for s in t["serie_mensual"]][-1] == (2026, 11) and len(t["serie_mensual"]) == 6
    assert sum(s["cobrado"] for s in t["serie_mensual"]) == 360.0
    assert {c["modalidad"] for c in t["comparacion"]} == {"semanal", "diario"}
    assert calc.meses_con_movimiento(db, HOY)[:2] == [(2026, 11), (2026, 10)]
    assert t["morosidad"] > 0 and t["vencido"] > 0


def _escenario_tablero():
    db, ana, luis = _db_base()
    a = ops.crear_prestamo(db, ana["id"], 600, 20, "semanal", date(2026, 10, 19), n_cuotas=4, hoy_=HOY)
    b = ops.crear_prestamo(db, luis["id"], 1000, 20, "diario", date(2026, 11, 2), hoy_=HOY)
    ops.registrar_pago(db, a["id"], date(2026, 10, 27), 180, metodo="Yape", hoy_=HOY)
    ops.registrar_pago(db, a["id"], date(2026, 11, 3), 180, hoy_=HOY)
    return db, a, b


def test_tablero_medios_de_pago_y_rentabilidad():
    db, a, b = _escenario_tablero()
    evals = calc.evaluar_cartera(db, HOY)
    t = calc.tablero(db, evals, HOY)
    assert t["medios_cobro"] == {"Yape": 180.0, "Efectivo": 180.0}
    assert t["medios_entrega"] == {"Efectivo": 1600.0}
    assert t["ganancia_total"] == 60.0
    sem = next(c for c in t["comparacion"] if c["modalidad"] == "semanal")
    assert sem["invertido_total"] == 600.0 and sem["por_cada_100"] == 10.0 and sem["volvio_pct"] == 0.5
    assert calc.tablero(db, evals, HOY, mes=(2026, 10))["medios_cobro"] == {"Yape": 180.0}


def test_cobros_esperados_ranking_y_cumplimiento():
    db, a, b = _escenario_tablero()
    evals = calc.evaluar_cartera(db, HOY)
    e = calc.cobros_esperados(db, evals, HOY)
    assert [f["etiqueta"] for f in e["filas"]][:2] == ["Atrasado", "Hoy"]
    assert e["atrasado"] > 0 and round(e["caja_28"] - e["caja_hoy"], 2) == e["entra_28"]
    r = calc.ranking_clientes(db, evals)
    assert r[0]["debe"] >= r[-1]["debe"] and {f["semaforo"] for f in r} <= {"rojo", "amarillo", "verde"}
    assert calc.ranking_clientes(db, evals, modalidad="semanal")[0]["cliente"].startswith("Ana")
    c = calc.cumplimiento(db, evals, HOY, mes=(2026, 10))
    assert c["esperado"] == 180.0 and c["cobrado"] == 180.0 and c["pct"] == 1.0 and c["cuotas_pagadas"] == 1
    todo = calc.cumplimiento(db, evals, HOY)
    assert todo["esperado"] >= todo["cobrado"] and 0 <= todo["pct"] <= 1


def test_alertas_calendario_y_serie_de_ganancia():
    db, a, b = _escenario_tablero()
    evals = calc.evaluar_cartera(db, HOY)
    textos = " ".join(x["texto"] for x in calc.alertas(db, evals, HOY))
    assert "cuota" in textos or textos == ""
    cal = calc.calendario_mes(db, evals, HOY, None, 2026, 11)
    assert cal[2]["esperado"] >= 180.0
    # por día de vencimiento: lo pagado + lo atrasado + lo que aún no vence = lo que vencía
    assert all(round(d["cobrado"] + d["pendiente"] + d["por_vencer"], 2) == d["esperado"] for d in cal.values())
    s = calc.serie_ganancia(db, evals, HOY, None, (2026, 11), n=3)
    assert [(x["anio"], x["mes"]) for x in s] == [(2026, 9), (2026, 10), (2026, 11)] or len(s) <= 3
    assert s[-1]["real"] == 60.0 and s[-1]["proyectada"] >= s[-1]["real"] and s[-1]["real"] >= s[0]["real"]


def test_prestado_por_mes_suma_lo_entregado_y_respeta_el_filtro():
    db = {"prestamos": [
        {"fecha_desembolso": "2026-11-05", "monto": 1000.0, "modalidad": "semanal"},
        {"fecha_desembolso": "2026-11-20", "monto": 450.0, "modalidad": "mensual"},
        {"fecha_desembolso": "2026-12-02", "monto": 600.0, "modalidad": "semanal"},
        {"fecha_desembolso": "2026-12-03", "monto": 999.0, "modalidad": "semanal", "anulado": True},
    ]}
    assert calc.prestado_por_mes(db) == {(2026, 11): 1450.0, (2026, 12): 600.0}
    assert calc.prestado_por_mes(db, "semanal") == {(2026, 11): 1000.0, (2026, 12): 600.0}


# ── validaciones añadidas en la auditoría de dic 2026 ──

def test_validaciones_de_prestamo_y_cobro():
    import pytest

    import datos
    import operaciones as ops
    db = datos.vacio()
    c = ops.crear_cliente(db, "Cliente Prueba", "00000009", "")
    with pytest.raises(ValueError, match="mayor a cero"):
        ops.crear_prestamo(db, c["id"], 0.001, 20, "semanal", "2026-01-05", hoy_="2026-01-05")
    with pytest.raises(ValueError, match="100 %"):
        ops.crear_prestamo(db, c["id"], 100, 150, "semanal", "2026-01-05", hoy_="2026-01-05")
    with pytest.raises(ValueError, match="entrega"):
        ops.crear_prestamo(db, c["id"], 100, 20, "semanal", "2026-01-05", entrega="Cheque", hoy_="2026-01-05")
    p = ops.crear_prestamo(db, c["id"], 100, 20, "semanal", "2026-01-05", hoy_="2026-01-05")
    with pytest.raises(ValueError, match="cobró"):
        ops.registrar_pago(db, p["id"], "2026-01-06", 10, "Tarjeta", hoy_="2026-01-06")
    assert db["contadores"]["prestamo"] == 1 and db["pagos"] == []  # lo rechazado no deja rastro


def test_fin_de_mes_domingo_se_cobra_el_sabado_y_no_pasa_al_mes_siguiente():
    # 31/01/2027 es domingo: la cuota vence el sábado 30, dentro de enero
    c = calc.generar_cronograma(300, 20, "mensual", date(2026, 12, 13), meses=1, fin_de_mes=True)
    assert c[0]["vence"] == "2027-01-30"
    # «mismo día» sigue pasando los domingos al lunes
    assert calc.fechas_vencimiento("mensual", date(2026, 12, 6), meses=1) == [date(2027, 1, 6)]


def test_fin_de_mes_sabado_30_con_domingo_31_no_vence_el_dia_de_la_entrega():
    # entregado el sábado 30/05/2026 (el 31 es domingo): el tramo de 1 día se cobra el lunes 1/06, no el mismo sábado
    c = calc.generar_cronograma(100, 20, "mensual", date(2026, 5, 30), meses=1, fin_de_mes=True)
    assert [q["vence"] for q in c] == ["2026-06-01", "2026-06-30"]
