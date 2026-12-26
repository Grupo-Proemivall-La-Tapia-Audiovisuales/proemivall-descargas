#!/usr/bin/env python3
"""Sin fuentes, scripts ni estilos de internet en lo que sale al aire o se publica.

Plantilla de proemivall-comprobaciones: cópiala a `scripts/` del repo y llámala desde `make check`.
Por qué: un grafismo que tira de Google Fonts o de un CDN se queda sin letra o sin código en un
recinto sin internet (y en directo no hay segunda oportunidad); una web que carga de terceros
filtra visitas y rompe la CSP.

Uso: python3 sin_recursos_externos.py CARPETA [...] [--permitir DOMINIO ...] [--base FICHERO]
Línea base (trinquete): FICHERO con líneas «ruta dominio» que ya estaban al conectar; no hacen
fallar, y si desaparecen pide quitarlas. Lo nuevo falla siempre.
Mira .html/.htm/.css/.js/.mjs/.svg/.astro/.vue/.jsx/.tsx. Sale con 1 si encuentra algo.
Solo biblioteca estándar.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

EXT = {".html", ".htm", ".css", ".js", ".mjs", ".svg", ".astro", ".vue", ".jsx", ".tsx"}
SALTAR = {"node_modules", "vendor", "dist", ".git", "build", "bin", "obj", ".astro"}
# Lo que el navegador CARGA, no un enlace normal (<a href> sí puede ir fuera)
CARGAS = [
    re.compile(r"<script[^>]+src\s*=\s*[\"'](https?:)?//([^/\"']+)", re.I),
    re.compile(r"<link[^>]+href\s*=\s*[\"'](https?:)?//([^/\"']+)", re.I),
    re.compile(
        r"<(?:img|iframe|video|audio|source)[^>]+src\s*=\s*[\"'](https?:)?//([^/\"']+)", re.I
    ),
    re.compile(r"@import\s+(?:url\()?\s*[\"']?(https?:)?//([^/\"')]+)", re.I),
    re.compile(r"url\(\s*[\"']?(https?:)?//([^/\"')]+)", re.I),
    re.compile(r"\bimport\s*(?:[^;]*?from\s*)?[\"'](https?:)?//([^/\"']+)", re.I),
]
CONOCIDOS_CDN = (
    "fonts.googleapis.com",
    "fonts.gstatic.com",
    "cdnjs.cloudflare.com",
    "cdn.jsdelivr.net",
    "unpkg.com",
    "code.jquery.com",
    "stackpath.bootstrapcdn.com",
    "use.fontawesome.com",
    "kit.fontawesome.com",
    "ajax.googleapis.com",
)


def revisar(raices: list[Path], permitidos: set[str]) -> list[str]:
    out = []
    for raiz in raices:
        ficheros = [raiz] if raiz.is_file() else sorted(raiz.rglob("*"))
        for f in ficheros:
            if not f.is_file() or f.suffix.lower() not in EXT:
                continue
            if any(p in SALTAR for p in f.parts) or f.name.endswith(".min.js"):
                continue
            try:
                texto = f.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            for patron in CARGAS:
                for m in patron.finditer(texto):
                    dominio = m.group(2).split(":")[0].lower()
                    if dominio in permitidos or dominio in {"localhost", "127.0.0.1"}:
                        continue
                    if dominio.startswith("www.w3.org"):  # espacios de nombres de SVG
                        continue
                    linea = texto.count("\n", 0, m.start()) + 1
                    marca = " (CDN o fuentes)" if dominio in CONOCIDOS_CDN else ""
                    out.append(f"{f}:{linea}: carga de {dominio}{marca}\t{f} {dominio}")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("carpetas", nargs="+", type=Path)
    ap.add_argument("--permitir", nargs="*", default=[], help="dominios que sí se pueden cargar")
    ap.add_argument("--base", type=Path, help="fichero de línea base («ruta dominio» por línea)")
    args = ap.parse_args()
    base: set[str] = set()
    if args.base and args.base.exists():
        base = {x.strip() for x in args.base.read_text(encoding="utf-8").splitlines() if x.strip()}
        base = {x for x in base if not x.startswith("#")}
    vistos: set[str] = set()
    hallazgos = []
    for h in revisar(args.carpetas, set(args.permitir)):
        texto, clave = h.split("\t")
        vistos.add(clave)
        if clave not in base:
            hallazgos.append(texto)
    for h in hallazgos:
        print(h)
    sobran = sorted(base - vistos)
    for s in sobran:
        print(f"ya no está (quítalo de la base): {s}")
    if hallazgos or sobran:
        print(f"\nSin recursos externos: {len(hallazgos)} hallazgo(s). Cópialo al repo.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
