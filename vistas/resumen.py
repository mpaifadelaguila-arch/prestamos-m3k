"""Resultados: una sola pantalla con lo justo para entender cómo va el negocio, y el cierre del mes al final."""

import streamlit as st

import calculos as calc
import datos
import estilos as ui
from vistas import cierre, reportes


def mostrar() -> None:
    db = datos.cargar()
    hoy = calc.hoy()
    ui.encabezado("Resultados", "Cómo va tu negocio: lo que cobraste, lo que ganaste, lo que prestaste y lo que te deben")
    if not (db["prestamos"] or db["movimientos"] or db["config"]["capital_base"]):
        ui.vacio("Aún no hay información", "Registra un crédito, un cobro o un aporte de capital.", "📊")
        return
    reportes.de_un_vistazo(db, hoy)
    st.subheader("Por periodo", anchor=False)
    reportes.cuerpo(db, hoy)
    st.divider()
    with st.expander("Cierre del mes", icon=":material/lock:"):
        cierre.seccion(db, hoy)
