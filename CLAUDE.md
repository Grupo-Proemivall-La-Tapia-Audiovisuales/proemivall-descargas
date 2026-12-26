# CLAUDE.md · proemivall-descargas

Aviso de versiones (`versiones.json`) e instaladores de las aplicaciones del grupo. Todo lo que hace
falta saber está en el `README.md`.

## Reglas

- Responder en español y dirigirse a Miguel por su nombre.
- **Repositorio público.** Todo lo que se sube aquí lo ve cualquiera: nada de IP, nombres de
  máquinas, usuarios, rutas internas, claves ni datos de clientes. Tampoco en los mensajes de commit
  ni en las notas de `versiones.json`.
- Nada de secretos. Los accesos viven solo en `~/Proyectos/.env.infra` del Mac de Miguel, nunca aquí.
- Las aplicaciones solo **avisan** de versiones nuevas; nunca se actualizan solas.
- No se anuncia una versión sin su release con instalador (si se instala en un PC). Los instaladores
  de repos privados van en la release de su propio repo, no aquí.
- Antes de subir, `python3 -m json.tool versiones.json > /dev/null`: un JSON roto deja a todas las
  aplicaciones sin aviso.
- Estándar de versiones: `docs/VERSIONES.md` de `proemivall-comprobaciones`.
- **Prohibido GitHub Actions** (desactivado en la organización el 26 dic 2026): despliegues en la VM de despliegues (`runner-webs`) y pruebas en la máquina de pruebas (`walle-ci`) o con pre-commit en local.
- No hacer push ni merge sin orden expresa de Miguel: subir a `main` publica el aviso al momento.
- Lo pendiente, en `PENDIENTES.md`.
