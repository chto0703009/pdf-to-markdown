#!/bin/zsh
cd "$(dirname "$0")"
.venv/bin/python pdf2md.py "$@"
