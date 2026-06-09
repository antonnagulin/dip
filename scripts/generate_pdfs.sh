#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PDF_DIR="${ROOT_DIR}/docs/pdf"
CHROME_BIN="${CHROME_BIN:-google-chrome}"

mkdir -p "${PDF_DIR}"

render_pdf() {
  local html_file="$1"
  local pdf_file="$2"
  "${CHROME_BIN}" \
    --headless=new \
    --disable-gpu \
    --no-pdf-header-footer \
    --print-to-pdf="${pdf_file}" \
    "file://${html_file}"
}

render_pdf "${PDF_DIR}/er_diagram.html" "${PDF_DIR}/ER-диаграмма.pdf"
render_pdf "${PDF_DIR}/algorithm_flowchart.html" "${PDF_DIR}/Блок-схема алгоритма.pdf"
render_pdf "${PDF_DIR}/er_plantuml.html" "${PDF_DIR}/ER-диаграмма (UML).pdf"

echo "PDF files generated in ${PDF_DIR}"
