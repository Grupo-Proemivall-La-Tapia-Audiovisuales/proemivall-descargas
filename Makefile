# proemivall-descargas · comprobaciones (plantilla «web-estatica» de proemivall-comprobaciones). Lo que hay en el repo ES
# lo publicado: versiones.json lo leen el panel de salud y las apps para avisar de versiones nuevas, y un fichero roto
# o con una clave de menos deja a una app sin aviso. «make» = la lista.
UVX       ?= uvx
PRECOMMIT ?= $(UVX) pre-commit@4.7.0
# Python 3.11+ para los guiones (tomllib); el python3 del Mac es 3.9
PY3       ?= uv run --no-project python
# --with ruff: sin él, la línea base de ruff sale vacía si ruff no está en el PATH
COMPROBACIONES ?= $(UVX) --with ruff==0.16.9 --from git+https://github.com/Grupo-Proemivall-La-Tapia-Audiovisuales/proemivall-comprobaciones@57b6b434b5c0bdc0e306b3d9c2febabb3ae0eaa1 comprobaciones
PUBLICO ?= .

.PHONY: help lint no-repetir publico versiones test security check base

help:  ## Lista de órdenes
	@grep -E '^[a-z0-9-]+:.*##' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-13s %s\n", $$1, $$2}'

lint:  ## pre-commit sobre todo el repo (secretos, comprobaciones comunes, ruff de los guiones)
	SKIP=end-of-file-fixer,trailing-whitespace,no-commit-to-branch,no-repetir,versiones $(PRECOMMIT) run --all-files --hook-stage pre-commit

no-repetir:  ## Errores ya cometidos convertidos en reglas (.comprobaciones/no-repetir.toml)
	$(PY3) scripts/no_repetir.py

publico:  ## Sin cargas de terceros y JSON válido
	$(PY3) scripts/sin_recursos_externos.py $(PUBLICO)
	@for f in $$(git ls-files '*.json'); do $(PY3) -m json.tool "$$f" >/dev/null || { echo "JSON roto: $$f"; exit 1; }; done
	@echo "ok  público (sin cargas de terceros, JSON válido)"

versiones:  ## versiones.json con lo que esperan sus lectores: campos, SemVer, fecha, https y release de la misma versión
	$(PY3) scripts/comprobar_versiones.py versiones.json

test:  ## Pruebas del comprobador con datos inventados
	$(PY3) -m unittest discover -s tests -q

security:  ## Antes de subir (pre-push): secretos del historial reciente
	gitleaks git --no-banner --redact --log-opts="--since=30.days" .

check: lint no-repetir publico versiones test  ## Todo antes de publicar
	@echo "CHECK: SIN PROBLEMAS"

base:  ## Rehace la línea base (.comprobaciones/base.json)
	$(COMPROBACIONES) base
