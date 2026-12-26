# Descargas — Grupo Proemivall

Versiones publicadas de las aplicaciones internas de Grupo Proemivall
(La Tapia Audiovisuales, S.L.). El código fuente de cada una vive en su repositorio
privado; aquí solo está el aviso de versiones (y los instaladores antiguos de ShuttleReplay
0.5.0 y UMControl 1.2.x). Las versiones nuevas llevan el instalador en la release de su propio
repo privado.

Es el único repositorio **público** del grupo. Lo leen las aplicaciones (para avisar de versiones
nuevas) y el panel de salud interno (para saber cuál es la última de cada una).

## Qué hay y en qué está escrito

| Fichero | Qué es |
|---|---|
| `versiones.json` | Aviso de versiones (JSON, sin código) |
| Releases de GitHub | Instaladores de los programas que se instalan en un PC (`<app>-v<versión>`) |
| [SECURITY.md](SECURITY.md) | Cómo avisar de un fallo de seguridad |
| [PENDIENTES.md](PENDIENTES.md) | Lo pendiente de este repo |
| [CLAUDE.md](CLAUDE.md) | Reglas para trabajar en él con Claude |

No hay código que compilar, arrancar ni desplegar: se publica al subir a `main` (lo sirve
`raw.githubusercontent.com`). No lleva número de versión propio ni `CHANGELOG.md`: el historial es el
de los commits («IngestaCtrl 1.5.2», «STAGE 1.3.3»…).

Para comprobar que el JSON es válido antes de subirlo:

```
python3 -m json.tool versiones.json > /dev/null
```

## `versiones.json`

Las aplicaciones lo usan al arrancar y cada 6 horas para **avisar** de que hay una versión
nueva. **Nunca se actualizan solas**: en un directo, un reinicio inesperado es un problema.

**Las aplicaciones no lo leen de GitHub** (desde el 26 dic 2026, para no depender de un repo
público): el panel de salud lo lee con su token de solo lectura y deja una copia que sirve dentro
de nuestra red (ver «Versiones publicadas para las aplicaciones» en el README de
`proemivall-salud`):

- VM (IngestaCtrl, Stage, StreamCtrl): `datos/versiones-publicadas.json` del panel de salud, por la red interna
- PC del carro (UMControl, umagent, ShuttleReplay): `versiones.json` del proxy, solo por Tailscale

(las direcciones exactas, en el `updates.py` de cada aplicación).

Para mirarlo desde el Mac (vale con el repo público o privado):

```
gh api repos/Grupo-Proemivall-La-Tapia-Audiovisuales/proemivall-descargas/contents/versiones.json -H 'Accept: application/vnd.github.raw'
```

Formato: `apps.<nombre>.version` (números separados por puntos, sin `v`), `publicada`,
`descarga` (enlace) y `notas` (una línea). El panel solo acepta la lista si cada app tiene una
`version` con números: un fichero roto no se propaga (las apps se quedan con la última buena).

## Comprobaciones

`make check` antes de cada cambio de `versiones.json` (acaba en «CHECK: SIN PROBLEMAS», 2 s): comprobaciones comunes de
`proemivall-comprobaciones`, secretos (gitleaks), JSON válido y sin cargas de terceros, y `make versiones`: cada app con
los campos que leen el panel de salud y las apps (`version`, `publicada`, `descarga`, `notas`), las claves que lee alguien
(umcontrol, umagent, ingestactrl, streamctrl, stage, shuttlereplay, fieldcast), versión SemVer `X.Y.Z` sin `v` (StreamCtrl
con dos cifras, como dice el estándar), fecha `AAAA-MM-DD`, enlace https a un repo de la organización y, si es una release,
de la misma versión. `make security` va en cada push; `make help` da la lista. Nunca `--no-verify`. Tras fusionar, una
vez: `uvx pre-commit@4.7.0 install`.

## Al publicar una versión nueva de cualquier aplicación

1. Subir el número de versión en el código de la aplicación.
2. Si es un programa que se instala en un PC, el instalador va en la release `vX.Y.Z` de su
   propio repo privado (como UMControl desde el 29 oct 2026), no aquí.
3. Actualizar su entrada en `versiones.json` (`version`, `publicada`, `descarga`, `notas`).

Si no se hace el paso 3, nadie se entera de la versión nueva. El panel lo recoge en ≤ 30 min. Estándar común de versiones (SemVer,
`CHANGELOG.md`, etiqueta `vX.Y.Z`, release): `docs/VERSIONES.md` de `proemivall-comprobaciones`.

## Preparadas, sin publicar todavía

Programas que irán en los cinco PC de producción (Miguel, 26 dic 2026). El panel de salud ya los espera
(`PROPIAS_PC` de `proemivall-salud/salud/versiones.py`) y no los marca «Falta» mientras no tengan entrada aquí.
**No se añaden hasta que exista la release con instalador** (no se anuncia lo que no se puede instalar).

| Clave | Programa | Nombre en Windows (`DisplayName`) | Repo |
|---|---|---|---|
| `proemivall-ocr` | Proemivall OCR | `Proemivall OCR` | `lector-marcadores-ocr` (versión en `pyproject.toml`) |
| `remotectrl` | agente de remotectrl | `remotectrl` | `remotectrl` (versión en `gateway/Directory.Build.props`) |

Entrada de ejemplo, para la primera versión:

```json
"proemivall-ocr": {
  "version": "0.1.0",
  "publicada": "AAAA-MM-DD",
  "descarga": "https://github.com/Grupo-Proemivall-La-Tapia-Audiovisuales/lector-marcadores-ocr/releases/tag/v0.1.0",
  "notas": "Instalador en el repo privado (no se publica aquí). Una línea con lo que trae."
}
```
