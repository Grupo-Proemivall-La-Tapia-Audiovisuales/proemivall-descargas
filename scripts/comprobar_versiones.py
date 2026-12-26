#!/usr/bin/env python3
"""versiones.json con la forma que esperan TODOS sus lectores.

Lo leen el panel de salud (`manifiesto_valido()` y `PROPIAS_PC` de
proemivall-salud/salud/versiones.py), que lo sirve a las apps, y las propias apps (`UpdateWatch` de
umcontrol, umagent, ingestactrl y streamctrl; `checkUpdates` de stage; `UpdateChecker` de
ShuttleReplay): `apps.<clave>.version`, `descarga` y `notas`. Un fichero roto no avisa a nadie de
nada; una clave que falta deja a esa app sin aviso para siempre. Exige además el estándar común
(proemivall-comprobaciones/docs/VERSIONES.md): SemVer X.Y.Z sin «v» (StreamCtrl, con dos cifras
desde antes del estándar), fecha ISO, enlace https al repo de la organización y, si apunta a una
release, la misma versión.

Uso: python3 scripts/comprobar_versiones.py [versiones.json]. Sale con 1 si algo no cuadra. Solo
biblioteca estándar.
"""

from __future__ import annotations

import datetime as dt
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ORG = "Grupo-Proemivall-La-Tapia-Audiovisuales"
CAMPOS = ("version", "publicada", "descarga", "notas")
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
DOS_CIFRAS = re.compile(r"^\d+\.\d+$")
# Excepción documentada en VERSIONES.md: StreamCtrl numera con dos cifras (13.12) desde antes
# del estándar
CON_DOS_CIFRAS = {"streamctrl"}
CLAVE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
# Clave → quién la lee. Si una desaparece, esa app deja de avisar de versiones nuevas sin que
# nadie lo note.
LECTORES = {
    "umcontrol": "umcontrol (core/updates.py)",
    "umagent": "umcontrol/agent (updates.py)",
    "ingestactrl": "ingestactrl (app/updates.py)",
    "streamctrl": "streamctrl (updates.py)",
    "stage": "stage (server.js)",
    "shuttlereplay": "ShuttleReplay (UpdateChecker.cs) y salud (PROPIAS_PC)",
    "fieldcast": "salud (PROPIAS_PC)",
}


def revisar(datos: object, hoy: dt.date | None = None) -> list[str]:
    """Lista de problemas (vacía si está bien). Pura: no lee ficheros ni red."""
    hoy = hoy or dt.date.today()
    if not isinstance(datos, dict):
        return ["la raíz no es un objeto"]
    fallos = []
    if datos.get("esquema") != 1:
        fallos.append("«esquema» tiene que ser 1 (los lectores no saben leer otro)")
    apps = datos.get("apps")
    if not isinstance(apps, dict) or not apps:
        return [*fallos, "falta «apps» o está vacío"]
    for clave, quien in LECTORES.items():
        if clave not in apps:
            fallos.append(f"falta la app «{clave}»: la lee {quien}")
    for clave, app in apps.items():
        donde = f"apps.{clave}"
        if not CLAVE.match(clave):
            fallos.append(f"{donde}: la clave va en minúsculas, cifras y guiones")
        if not isinstance(app, dict):
            fallos.append(f"{donde}: no es un objeto")
            continue
        for campo in CAMPOS:
            if not isinstance(app.get(campo), str) or not app[campo].strip():
                fallos.append(f"{donde}.{campo}: falta o no es un texto")
        version = app.get("version")
        if isinstance(version, str):
            vale = SEMVER.match(version) or (clave in CON_DOS_CIFRAS and DOS_CIFRAS.match(version))
            if not vale:
                fallos.append(
                    f"{donde}.version «{version}»: tiene que ser SemVer X.Y.Z, sin «v» ni sufijos"
                )
        publicada = app.get("publicada")
        if isinstance(publicada, str):
            try:
                dia = dt.date.fromisoformat(publicada)
                if not re.match(r"^\d{4}-\d{2}-\d{2}$", publicada):
                    raise ValueError
                if dia > hoy + dt.timedelta(days=1):
                    fallos.append(f"{donde}.publicada {publicada}: en el futuro")
            except ValueError:
                fallos.append(
                    f"{donde}.publicada «{publicada}»: tiene que ser una fecha AAAA-MM-DD"
                )
        descarga = app.get("descarga")
        if isinstance(descarga, str):
            url = urlparse(descarga)
            if url.scheme != "https":
                fallos.append(f"{donde}.descarga: tiene que ser https")
            elif url.netloc != "github.com" or not url.path.startswith(f"/{ORG}/"):
                fallos.append(f"{donde}.descarga: tiene que apuntar a un repo de github.com/{ORG}")
            etiqueta = re.search(r"/releases/tag/([^/?#]+)", url.path)
            if (
                etiqueta
                and isinstance(version, str)
                and not etiqueta.group(1).endswith("v" + version)
            ):
                fallos.append(
                    f"{donde}.descarga: la release «{etiqueta.group(1)}» no es la versión {version}"
                )
        notas = app.get("notas")
        if isinstance(notas, str) and "\n" in notas:
            fallos.append(f"{donde}.notas: una sola línea (las apps la enseñan tal cual)")
    return fallos


def main() -> int:
    ruta = Path(sys.argv[1] if len(sys.argv) > 1 else "versiones.json")
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"{ruta}: no se puede leer como JSON ({e})")
        return 1
    fallos = revisar(datos)
    for f in fallos:
        print(f"{ruta}: {f}")
    if fallos:
        print(
            f"\nversiones.json: {len(fallos)} problema(s). Los lectores, en la cabecera del guion."
        )
        return 1
    print(f"ok  versiones.json ({len(datos['apps'])} apps)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
