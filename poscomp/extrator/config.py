"""Configurações globais do extrator.

Este módulo contém as configurações globais do extrator, como caminhos
de saída, formatos de arquivo, etc.
"""
from pathlib import Path

# Diretórios base
BASE_DIR = Path(__file__).parent.parent.parent
PROVAS_DIR = BASE_DIR / "provas"
OUTPUT_DIR = BASE_DIR / "output"  # Pasta onde serão salvos os JSONs
IMAGES_DIR = BASE_DIR / "output/imgs"  # Pasta onde serão salvas as imagens

# Formatos de arquivo
JSON_INDENT = 4
JSON_ENCODING = "utf-8"
JSON_ENSURE_ASCII = False

# Prefixos e sufixos de arquivo
JSON_PREFIX = "questoes"
PDF_PREFIX = "caderno"
