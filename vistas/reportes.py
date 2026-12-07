"""Resultados del periodo: cobrado, ganancia, prestado, lo que te deben, la caja, las semanas y las modalidades."""

from datetime import date, timedelta

import pandas as pd
import streamlit as st

import calculos as calc
import estilos as ui
import graficos as g

PERIODOS = ["Este mes", "Mes anterior", "Últimos 30 días", "Este año", "Todo", "Personalizado"]


def _rango(nombre: str, hoy: date) -> tuple[date, date]:
    primero = hoy.replace(day=1)
    if nombre == "Este mes":
        return primero, hoy
    if nombre == "Mes anterior":
        fin = primero - timedelta(days=1)
        return fin.replace(day=1), fin
    if nombre == "Últimos 30 días":
        return hoy - timedelta(days=29), hoy
    if nombre == "Este año":
        return date(hoy.year, 1, 1), hoy
    if nombre == "Todo":
        return date(2000, 1, 1), hoy
    c1, c2 = st.columns(2)
    return c1.date_input("Desde", value=primero, format="DD/MM/YYYY"), c2.date_input("Hasta", value=hoy, format="DD/MM/YYYY")


def de_un_vistazo(db: dict, hoy: date) -> None:
    """Desde que empezaste, en 4 cifras: tu capital, lo que prestaste, lo que cobraste y lo que ganaste (cuadran entre sí)."""
    evals = calc.evaluar_cartera(db, hoy)
    ind = calc.indicadores(db, evals, hoy)
    caja = calc.resumen_caja(db)
    vivos = [p for p in db["prestamos"] if not p.get("anulado")]
    movs = [m for m in db["movimientos"] if not m.get("anulado")]
    retiros = round(sum(m["monto"] for m in movs if m["tipo"] == "retiro"), 2)
    gastos = round(sum(m["monto"] for m in movs if m["tipo"] in ("gasto", "servicio")), 2)
    puesto = round(caja["capital_base"] + caja["aportes"], 2)
    capital_vuelto = round(sum(evals[p["id"]]["capital_recuperado"] for p in vivos), 2)
    ganado = float(ind["ganancia_realizada"])
    ganancia = round(ganado - gastos, 2)
    capital_hoy = round(float(caja["liquidez"]) + float(ind["capital_en_calle"]), 2)
    interes_falta = round(float(ind["por_cobrar"]) - float(ind["capital_en_calle"]), 2)

    st.subheader("Desde que empezaste", anchor=False)
    ui.kpis([
        {"etiqueta": "Tu capital hoy", "valor": ui.soles(capital_hoy), "heroe": True, "tono": "ok", "icono": "💼",
         "nota": f"{ui.soles(caja['liquidez'])} en caja + {ui.soles(ind['capital_en_calle'])} prestado"},
        {"etiqueta": "Prestaste", "valor": ui.soles(caja["desembolsado"]), "tono": "info", "icono": "📤",
         "nota": f"{len(vivos)} préstamo(s) · aún en la calle {ui.soles(ind['capital_en_calle'])}"},
        {"etiqueta": "Cobraste", "valor": ui.soles(caja["cobrado"]), "tono": "ok", "icono": "📥",
         "nota": f"{ui.soles(capital_vuelto)} de capital que volvió + {ui.soles(ganado)} de ganancia"},
        {"etiqueta": "Ganancia", "valor": ui.soles(ganancia), "tono": "ok" if ganancia >= 0 else "malo", "icono": "📈",
         "nota": "Intereses y mora ya cobrados" + (f", menos {ui.soles(gastos)} de gastos" if gastos else "")
                 + (f" · falta cobrar {ui.soles(interes_falta)}" if interes_falta > 0 else "")},
    ])
    cuenta = f"Pusiste {ui.soles(puesto)}"
    if retiros:
        cuenta += f" − retiraste {ui.soles(retiros)}"
    cuenta += f" {'+' if ganancia >= 0 else '−'} ganaste {ui.soles(abs(ganancia))} = **tu capital hoy, {ui.soles(capital_hoy)}**."
    st.caption(cuenta.replace("$", "\\$"))


def cuerpo(db: dict, hoy: date) -> None:
    """Lo justo para entender cómo va el negocio: 4 cifras, de dónde sale la ganancia, la caja, las semanas y las modalidades."""
    import contabilidad as cont

    periodo = st.selectbox("Periodo", PERIODOS, key="periodo_cobranza")
    desde, hasta = _rango(periodo, hoy)
    if desde > hasta:
        st.error("La fecha «Desde» no puede ser posterior a «Hasta».")
        return

    prestamos = {p["id"]: p for p in db["prestamos"]}
    filas = []
    capitales = calc.capital_por_pago(db)
    for p in db["pagos"]:
        f = calc.fecha(p["fecha"])
        if p.get("anulado") or not (desde <= f <= hasta):
            continue
        pr = prestamos.get(p["prestamo_id"])
        if not pr:
            continue
        capital = capitales.get(p["id"], 0.0)
        filas.append({"fecha": f, "modalidad": pr["modalidad"], "cuota": p["monto_cuota"], "mora": p.get("monto_mora", 0.0),
                      "capital": round(capital, 2), "interes": round(p["monto_cuota"] - capital, 2)})
    df = pd.DataFrame(filas, columns=["fecha", "modalidad", "cuota", "mora", "capital", "interes"])
    desembolsos = [p for p in db["prestamos"] if not p.get("anulado") and desde <= calc.fecha(p["fecha_desembolso"]) <= hasta]

    flujo = cont.flujo_caja(cont.asientos(db, hoy, hoy), max(desde, date(2000, 1, 1)), hasta)
    mov = flujo["movimientos"]
    gastos = -float(mov["gasto"])
    cobrado = float(df["cuota"].sum() + df["mora"].sum())
    capital = float(df["capital"].sum())
    ganado = float(df["interes"].sum() + df["mora"].sum())
    ganancia = ganado - gastos
    prestado = sum(p["monto"] for p in desembolsos)
    ind = calc.indicadores(db, calc.evaluar_cartera(db, hoy), hoy)

    ui.kpis([
        {"etiqueta": "Cobrado", "valor": ui.soles(cobrado), "heroe": True, "tono": "ok", "nota": f"{len(df)} cobro(s) en el periodo"},
        {"etiqueta": "Ganancia", "valor": ui.soles(ganancia), "tono": "ok" if ganancia >= 0 else "malo",
         "nota": "Intereses y mora cobrados" + (f", menos {ui.soles(gastos)} de gastos" if gastos else "")},
        {"etiqueta": "Prestado", "valor": ui.soles(prestado), "tono": "info", "nota": f"{len(desembolsos)} crédito(s) nuevo(s)"},
        {"etiqueta": "Te deben hoy", "valor": ui.soles(ind["por_cobrar"]), "tono": "malo" if ind["vencido"] > 0 else "info", "icono": "🧮",
         "nota": f"{ui.soles(ind['vencido'])} ya atrasado" if ind["vencido"] > 0 else "Nadie atrasado"},
    ])

    if not df.empty:
        st.markdown(g.panel("De lo que cobraste, ¿cuánto es ganancia?", g.reparto([
            ("Capital que vuelve (lo que prestaste)", capital, ui.TONOS["info"]),
            ("Ganancia (intereses y mora)", ganado, ui.TONOS["ok"])]),
            "El capital vuelve a tu caja para prestarlo otra vez; la ganancia es lo que realmente ganaste."), unsafe_allow_html=True)

    izq, der = st.columns([3, 2])
    if df.empty:
        with izq:
            ui.vacio("Sin cobros en este periodo", "Prueba con otro periodo o registra cobros desde «Cobranza» en Inicio.", "💵")
    else:
        semanal = (df["cuota"] + df["mora"]).groupby(df["fecha"].map(lambda f: f - timedelta(days=f.weekday()))).sum()
        lunes_fin = hasta - timedelta(days=hasta.weekday())
        lunes_ini = max(min(semanal.index), lunes_fin - timedelta(weeks=11))  # como máximo las últimas 12 semanas
        semanas, d = [], lunes_ini
        while d <= lunes_fin:
            semanas.append((f"{d.day}/{d.month}", round(float(semanal.get(d, 0.0)), 2), d == hoy - timedelta(days=hoy.weekday())))
            d += timedelta(weeks=1)
        izq.markdown(g.panel("¿Cuánto cobras cada semana?", g.columnas(semanas), "Cada columna es una semana; la fecha es su lunes."
                             + (" Se muestran las últimas 12." if len(semanal) > 12 else "")), unsafe_allow_html=True)
    entro = float(mov["cobro"] + mov["aporte"])
    salio = -float(mov["desembolso"] + mov["retiro"] + mov["gasto"])
    detalle_entro = [f"cobros {ui.soles(mov['cobro'])}"] + ([f"aportes {ui.soles(mov['aporte'])}"] if mov["aporte"] else [])
    detalle_salio = [f"préstamos {ui.soles(-mov['desembolso'])}"] + ([f"retiros {ui.soles(-mov['retiro'])}"] if mov["retiro"] else [])         + ([f"gastos {ui.soles(gastos)}"] if gastos else [])
    der.markdown(g.panel("¿Cómo se movió tu caja?", g.cascada([
        ("Tenías al inicio", float(flujo["inicial"]), "total"), ("Entró", entro, "mas"), ("Salió", salio, "menos"),
        ("Tienes al final", float(flujo["final"]), "total")]),
        f"Entró: {', '.join(detalle_entro)}. Salió: {', '.join(detalle_salio)}."), unsafe_allow_html=True)

    _quien_debe(db, hoy)

    st.subheader("¿Qué modalidad te rinde más?", anchor=False)
    tarjetas = []
    en_uso = {p["modalidad"] for p in db["prestamos"]}
    for i, (clave, datos_m) in enumerate((k, v) for k, v in calc.MODALIDADES.items() if not v.get("oculta") or k in en_uso):
        nuevos = [p for p in desembolsos if p["modalidad"] == clave]
        sub = df[df["modalidad"] == clave]
        tarjetas.append(
            f'<div class="m3k-dia{"" if (nuevos or len(sub)) else " vacio"}" style="animation-delay:{i * 0.07:.2f}s"><div class="d">{ui.esc(datos_m["nombre"])}</div>'
            f'<div class="m num">{ui.soles(float(sub["interes"].sum() + sub["mora"].sum()))}</div><div class="n">de ganancia · cobrado {ui.soles(float(sub["cuota"].sum() + sub["mora"].sum()))}</div>'
            f'<div class="n" style="margin-top:.35rem">{len(nuevos)} crédito(s) nuevo(s) · {ui.soles(sum(p["monto"] for p in nuevos))} prestados</div></div>')
    st.markdown(f'<div class="m3k-dias">{"".join(tarjetas)}</div>', unsafe_allow_html=True)


def _quien_debe(db: dict, hoy: date) -> None:
    """Lo que debe cada cliente hoy (sumando todos sus préstamos), con lo atrasado en rojo; primero los más atrasados."""
    import contabilidad as cont

    cxc = cont.cuentas_por_cobrar(db, calc.evaluar_cartera(db, hoy), hoy)
    filas = sorted((f for f in cxc["filas"] if f["por_cobrar"]), key=lambda f: (-f["vencido"], -f["por_cobrar"]))
    st.subheader("¿Quién te debe?", anchor=False)
    if not filas:
        st.caption("Nadie te debe en este momento.")
        return

    def atraso(c) -> ui.Raw:
        return ui.Raw(f'<span style="color:var(--malo);font-weight:600">{ui.esc(ui.monto(cont.importe(c)))}</span>') if c else ui.Raw("–")

    t = cxc["total"]
    ui.tabla(["Cliente", "Debe en total", "Atrasado"],
             [[f["cliente"], ui.monto(cont.importe(f["por_cobrar"])), atraso(f["vencido"])] for f in filas],
             numericas=(1, 2), sin_corte=(0,), etiqueta="Quién te debe", apilar=True,
             pie=["Total", ui.monto(cont.importe(t["por_cobrar"])), ui.monto(cont.importe(t["vencido"]))])
    st.caption("Suma todos los préstamos de cada cliente, a la fecha de hoy. «Atrasado» son las cuotas vencidas que aún no paga.")
