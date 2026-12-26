"""Pruebas de scripts/comprobar_versiones.py con datos inventados (python -m unittest)."""

from __future__ import annotations

import copy
import datetime as dt
import json
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
from comprobar_versiones import LECTORES, ORG, revisar  # noqa: E402

HOY = dt.date(2026, 12, 26)


def bueno() -> dict:
    apps = {
        clave: {
            "version": "13.12" if clave == "streamctrl" else "1.2.3",
            "publicada": "2026-12-01",
            "descarga": f"https://github.com/{ORG}/{clave}/releases/tag/v"
            + ("13.12" if clave == "streamctrl" else "1.2.3"),
            "notas": "Una línea.",
        }
        for clave in LECTORES
    }
    return {"esquema": 1, "nota": "x", "apps": apps}


class Revisar(unittest.TestCase):
    def test_bueno(self) -> None:
        self.assertEqual(revisar(bueno(), HOY), [])

    def test_el_del_repo(self) -> None:
        datos = json.loads((RAIZ / "versiones.json").read_text(encoding="utf-8"))
        self.assertEqual(revisar(datos), [])

    def mal(self, cambio, texto: str) -> None:
        d = copy.deepcopy(bueno())
        cambio(d)
        fallos = revisar(d, HOY)
        self.assertTrue(any(texto in f for f in fallos), fallos)

    def test_version_no_semver(self) -> None:
        self.mal(lambda d: d["apps"]["stage"].update(version="v1.2.3"), "SemVer")
        self.mal(lambda d: d["apps"]["stage"].update(version="1.2"), "SemVer")
        self.mal(lambda d: d["apps"]["stage"].update(version="1.2.3-beta"), "SemVer")

    def test_falta_una_app_que_se_lee(self) -> None:
        self.mal(lambda d: d["apps"].pop("umagent"), "falta la app «umagent»")

    def test_falta_un_campo(self) -> None:
        self.mal(lambda d: d["apps"]["stage"].pop("descarga"), "stage.descarga")

    def test_url_http_o_ajena(self) -> None:
        self.mal(lambda d: d["apps"]["stage"].update(descarga="http://github.com/x"), "https")
        self.mal(
            lambda d: d["apps"]["stage"].update(descarga="https://ejemplo.invalid/x"), "github.com"
        )

    def test_release_de_otra_version(self) -> None:
        self.mal(
            lambda d: d["apps"]["stage"].update(
                descarga=f"https://github.com/{ORG}/stage/releases/tag/v1.2.2"
            ),
            "no es la versión",
        )

    def test_fecha(self) -> None:
        self.mal(lambda d: d["apps"]["stage"].update(publicada="26/12/2026"), "AAAA-MM-DD")
        self.mal(lambda d: d["apps"]["stage"].update(publicada="2027-03-01"), "futuro")

    def test_esquema_y_notas(self) -> None:
        self.mal(lambda d: d.update(esquema=2), "esquema")
        self.mal(lambda d: d["apps"]["stage"].update(notas="a\nb"), "una sola línea")


if __name__ == "__main__":
    unittest.main()
