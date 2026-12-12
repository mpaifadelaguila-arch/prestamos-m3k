"""Dos equipos abiertos a la vez: un guardado no debe borrar lo que el otro equipo guardó antes."""
import pytest
import streamlit

import datos
import drive_json


class _Rerun(Exception):
    pass


@pytest.fixture
def entorno(monkeypatch, tmp_path):
    estado = {}
    subidas = []
    remoto = {"version": "5", "contenido": datos.a_bytes(datos.ejemplo())}
    monkeypatch.setattr(streamlit, "session_state", estado)
    monkeypatch.setattr(streamlit, "rerun", lambda: (_ for _ in ()).throw(_Rerun()))
    monkeypatch.setattr(streamlit, "toast", lambda *a, **k: estado.setdefault("_toasts", []).append(a[0]))
    monkeypatch.setattr(datos, "RUTA", tmp_path / "prestamos.json")
    monkeypatch.setattr(drive_json, "configurado", lambda: True)
    monkeypatch.setattr(drive_json, "version", lambda: remoto["version"])
    monkeypatch.setattr(drive_json, "descargar", lambda: (remoto["contenido"], None))

    def subir(contenido):
        subidas.append(contenido)
        remoto["contenido"] = contenido
        remoto["version"] = str(int(remoto["version"]) + 1)
        return None
    monkeypatch.setattr(drive_json, "subir", subir)
    return estado, subidas, remoto


def test_guardado_normal_sube_y_recuerda_la_version(entorno):
    estado, subidas, remoto = entorno
    db = datos.cargar()
    assert estado["_drive_version"] == "5"
    db["config"]["capital_base"] = 1.0
    datos.guardar(db)
    assert len(subidas) == 1 and estado["_drive_version"] == "6"


def test_si_otro_equipo_guardo_no_se_pisa_su_cambio(entorno):
    estado, subidas, remoto = entorno
    db = datos.cargar()
    otro = datos.desde_bytes(remoto["contenido"])
    otro["config"]["capital_base"] = 9999.0  # el celular guardó un cambio
    remoto["contenido"], remoto["version"] = datos.a_bytes(otro), "6"
    db["config"]["capital_base"] = 1.0  # y la computadora, con datos viejos, intenta guardar
    with pytest.raises(_Rerun):
        datos.guardar(db)
    assert subidas == []
    assert estado["_db"]["config"]["capital_base"] == 9999.0
    assert estado["_flash"][0] == "aviso"


def test_trae_los_cambios_del_otro_equipo_al_volver_a_leer(entorno):
    estado, _, remoto = entorno
    datos.cargar()
    otro = datos.desde_bytes(remoto["contenido"])
    otro["config"]["capital_base"] = 777.0
    remoto["contenido"], remoto["version"] = datos.a_bytes(otro), "9"
    estado["_drive_revisado"] = 0  # ya pasó el tiempo entre revisiones
    assert datos.cargar()["config"]["capital_base"] == 777.0
    assert estado["_toasts"]
