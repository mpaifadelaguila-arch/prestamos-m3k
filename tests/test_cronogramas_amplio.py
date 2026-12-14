"""Revisión amplia de cronogramas: cualquier fecha de entrega, monto y modalidad cumple las reglas del negocio."""

from datetime import date, timedelta

import calculos as calc

CASOS = [("diario", None, False), ("semanal", None, False)] + [("mensual", m, f) for m in (1, 2, 3) for f in (False, True)]


def test_cronogramas_cumplen_las_reglas_en_todo_el_ano():
    for k in range(0, 400):
        f0 = date(2026, 1, 1) + timedelta(days=k)
        for monto in (100, 333, 500, 1000, 123.45):
            for mod, meses, fin in CASOS:
                cu = calc.generar_cronograma(monto, 20, mod, f0, None, meses, fin)
                vence = [calc.fecha(q["vence"]) for q in cu]
                etiqueta = f"{mod} {meses} {fin} {f0} {monto}"
                assert all(a < b for a, b in zip(vence, vence[1:])), etiqueta
                assert all(v > f0 and v.weekday() != 6 for v in vence), etiqueta
                total_c = sum(calc.a_centimos(q["monto"]) for q in cu)
                if mod in ("diario", "semanal"):
                    assert total_c == calc.a_centimos(calc.total_a_pagar(monto, 20)), etiqueta
                else:
                    assert sum(calc.a_centimos(q["capital"]) for q in cu) == calc.a_centimos(monto), etiqueta
                    if not fin:
                        assert total_c == calc.a_centimos(calc.total_a_pagar(monto, 20, meses)), etiqueta
