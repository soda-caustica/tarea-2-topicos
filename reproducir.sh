#!/usr/bin/env bash
# Wrapper de raíz: delega en scripts/reproducir.sh para que el ejecutable
# quede en la raíz del repositorio, como pide el enunciado.
#
# Uso: ./reproducir.sh
# Variables opcionales: TRACE_DIR, TRACE25, TRACE26, TRACE30, OUTDIR, FIGDIR, JOBS.
set -e

cd "$(dirname "$0")"
exec ./scripts/reproducir.sh "$@"
