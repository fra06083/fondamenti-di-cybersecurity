#!/usr/bin/env bash
# Compila tutti i file LaTeX delle prove con Tectonic.
# Uso: ./scripts/build.sh [percorso/tectonic]
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TECTONIC="${1:-${TECTONIC:-tectonic}}"

if ! command -v "$TECTONIC" >/dev/null 2>&1 && [ ! -x "$TECTONIC" ]; then
  echo "Errore: tectonic non trovato. Installalo oppure passa il percorso come primo argomento." >&2
  echo "Esempio: ./scripts/build.sh /tmp/opencode/bin/tectonic" >&2
  exit 1
fi

shopt -s nullglob
files=("$ROOT"/prove/scritti/*/testo.tex "$ROOT"/prove/scritti/*/soluzione.tex)

if [ "${#files[@]}" -eq 0 ]; then
  echo "Nessun file .tex trovato." >&2
  exit 1
fi

for tex in "${files[@]}"; do
  dir="$(dirname "$tex")"
  echo "==> Compilazione: ${tex#$ROOT/}"
  (cd "$dir" && "$TECTONIC" -X compile "$(basename "$tex")" --outdir . --keep-logs)
done

if [ -f "$ROOT/laboratorio/laboratorio.tex" ]; then
  echo "==> Compilazione: laboratorio/laboratorio.tex"
  (cd "$ROOT/laboratorio" && "$TECTONIC" -X compile laboratorio.tex --outdir . --keep-logs)
fi

# Facoltativo: raccolte PDF uniche se pdfunite è disponibile.
if command -v pdfunite >/dev/null 2>&1; then
  testi=()
  soluzioni=()
  completa=()
  if [ -f "$ROOT/laboratorio/laboratorio.pdf" ]; then
    completa+=("$ROOT/laboratorio/laboratorio.pdf")
  fi
  for d in "$ROOT"/prove/scritti/*/; do
    if [ -f "$d/testo.pdf" ]; then
      testi+=("$d/testo.pdf")
      completa+=("$d/testo.pdf")
    fi
    if [ -f "$d/soluzione.pdf" ]; then
      soluzioni+=("$d/soluzione.pdf")
      completa+=("$d/soluzione.pdf")
    fi
  done
  if [ "${#testi[@]}" -gt 0 ]; then
    pdfunite "${testi[@]}" "$ROOT/prove/raccolta-testi.pdf"
  fi
  if [ "${#soluzioni[@]}" -gt 0 ]; then
    pdfunite "${soluzioni[@]}" "$ROOT/prove/raccolta-soluzioni.pdf"
  fi
  if [ "${#completa[@]}" -gt 0 ]; then
    pdfunite "${completa[@]}" "$ROOT/prove/raccolta-completa.pdf"
  fi
  echo "==> Create raccolte PDF (se pdfunite è disponibile)."
fi
