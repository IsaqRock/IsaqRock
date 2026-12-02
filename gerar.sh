#!/bin/sh
cd "$(dirname "$0")"
python3 gerar_stack.py && python3 gerar.py && echo "Pronto! Arquivos em upload-github/"
