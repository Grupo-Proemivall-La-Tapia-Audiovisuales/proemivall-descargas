# Descargas — Grupo Proemivall

Versiones publicadas de las aplicaciones internas de Grupo Proemivall
(La Tapia Audiovisuales, S.L.). El código fuente de cada una vive en su repositorio
privado; aquí solo está el aviso de versiones (y los instaladores antiguos de ShuttleReplay
0.5.0 y UMControl 1.2.x). Las versiones nuevas llevan el instalador en la release de su propio
repo privado.

## `versiones.json`

Las aplicaciones lo usan al arrancar y cada 6 horas para **avisar** de que hay una versión
nueva. **Nunca se actualizan solas**: en un directo, un reinicio inesperado es un problema.

**Las aplicaciones no lo leen de GitHub** (desde el 26 dic 2026, para no depender de un repo
público): el panel de salud lo lee con su token de solo lectura y deja una copia que sirve dentro
de nuestra red (ver «Versiones publicadas para las aplicaciones» en el README de
`proemivall-salud`):

- VM (IngestaCtrl, Stage, StreamCtrl): `http://192.168.1.130:8088/datos/versiones-publicadas.json`
- PC del carro (UMControl, umagent, ShuttleReplay): `http://<IP de Tailscale del proxy>:9320/versiones.json`

Para mirarlo desde el Mac (vale con el repo público o privado):

```
gh api repos/Grupo-Proemivall-La-Tapia-Audiovisuales/proemivall-descargas/contents/versiones.json -H 'Accept: application/vnd.github.raw'
```

Formato: `apps.<nombre>.version` (números separados por puntos, sin `v`), `publicada`,
`descarga` (enlace) y `notas` (una línea). El panel solo acepta la lista si cada app tiene una
`version` con números: un fichero roto no se propaga (las apps se quedan con la última buena).

## Al publicar una versión nueva de cualquier aplicación

1. Subir el número de versión en el código de la aplicación.
2. Si es un programa que se instala en un PC, el instalador va en la release `vX.Y.Z` de su
   propio repo privado (como UMControl desde el 29 oct 2026), no aquí.
3. Actualizar su entrada en `versiones.json` (`version`, `publicada`, `descarga`, `notas`).

Si no se hace el paso 3, nadie se entera de la versión nueva. El panel lo recoge en ≤ 30 min.
