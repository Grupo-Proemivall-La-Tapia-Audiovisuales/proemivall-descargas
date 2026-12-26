#!/usr/bin/env python3
"""«Errores ya cometidos (no repetir)» convertidos en comprobación.

Plantilla de proemivall-comprobaciones: cópiala a `scripts/` y escribe las reglas del repo en
`.comprobaciones/no-repetir.toml`. Cada trampa vivida que se apunta en CLAUDE.md y se puede ver
en el código se convierte en una regla aquí (regla de Walle: cada error, una comprobación).

    [[regla]]
    nombre   = "rsync-sin-delete-secretos"
    patron   = 'rsync\\b[^\\n]*--delete'          # expresión regular (Python), por línea
    salvo    = '--exclude[= ]\\S*secretos'         # opcional: si la línea casa con esto, vale
    ficheros = ["*.sh", "deploy/**"]              # globs; vacío = todos los de texto
    excluir  = ["docs/**"]                         # opcional
    por_que  = "El 22 nov un rsync --delete borró los secretos del panel"

También admite `debe_haber` (patrón que TIENE que aparecer al menos una vez en `ficheros`), para
lo que no puede faltar (p. ej. `X-Robots-Tag: noindex` en cada nginx).

Uso: python3 no_repetir.py [--config .comprobaciones/no-repetir.toml]
Necesita Python 3.11+ (tomllib). Solo biblioteca estándar.
"""

from __future__ import annotations

import argparse
import fnmatch
import re
import subprocess
import sys
import tomllib
from pathlib import Path


def ficheros_git() -> list[str]:
    out = subprocess.run(["git", "ls-files", "-z"], capture_output=True, text=True, check=True)  # noqa: S607 (git del PATH)
    return [f for f in out.stdout.split("\0") if f and Path(f).is_file()]


def casa(ruta: str, globs: list[str]) -> bool:
    return any(fnmatch.fnmatch(ruta, g) or fnmatch.fnmatch(Path(ruta).name, g) for g in globs)


def texto(ruta: str) -> str | None:
    data = Path(ruta).read_bytes()
    if b"\0" in data[:8192]:
        return None
    return data.decode("utf-8", errors="replace")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", type=Path, default=Path(".comprobaciones/no-repetir.toml"))
    args = ap.parse_args()
    if not args.config.exists():
        print(f"Sin reglas ({args.config} no existe).")
        return 0
    reglas = tomllib.loads(args.config.read_text(encoding="utf-8")).get("regla", [])
    todos = ficheros_git()
    fallos = 0
    for r in reglas:
        nombre, por_que = r["nombre"], r.get("por_que", "")
        globs, excluir = r.get("ficheros", []), r.get("excluir", [])
        mios = [f for f in todos if (not globs or casa(f, globs)) and not casa(f, excluir)]
        if "patron" in r:
            patron = re.compile(r["patron"])
            salvo = re.compile(r["salvo"]) if r.get("salvo") else None
            for f in mios:
                t = texto(f)
                if t is None:
                    continue
                for n, linea in enumerate(t.splitlines(), 1):
                    if patron.search(linea) and not (salvo and salvo.search(linea)):
                        print(f"{f}:{n}: [{nombre}] {por_que}")
                        fallos += 1
        if "debe_haber" in r:
            patron = re.compile(r["debe_haber"])
            for f in mios:
                t = texto(f)
                if t is not None and not patron.search(t):
                    print(f"{f}: [{nombre}] falta: {por_que}")
                    fallos += 1
    if fallos:
        print(f"\nNo repetir: {fallos} hallazgo(s). El porqué, en .comprobaciones/no-repetir.toml.")
        return 1
    print(f"ok  no repetir ({len(reglas)} reglas)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
