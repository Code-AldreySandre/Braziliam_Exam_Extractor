"""Helpers de I/O e utilitários de caminho para o extrator.

Este módulo contém funções pequenas e testáveis usadas pela CLI e pelos
extractors: garantir diretórios, resolver caminhos padrão de PDFs por prova
e escrita segura de JSON.
"""
from pathlib import Path
from typing import Optional
import json


def ensure_dir(path: Path) -> Path:
    """Garante que o diretório exista e retorna o Path."""
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def resolve_default_pdf(prova: str, exam: str) -> Path:
    """Resolve o caminho padrão do PDF a partir do tipo de exame e ano/prova.

    Convenção atual (padrão do repositório): Provas/{prova}/caderno_{prova}.pdf
    O parâmetro `exam` é aceito para futuro suporte (p. ex. diferentes pastas
    para ENEM/ENADE), mas por enquanto apenas usa a convenção acima.
    """
    prova = str(prova)
    # possibilidade de personalizar por exam no futuro
    return Path(f"Provas/{prova}/caderno_{prova}.pdf")


def safe_write_json(path: Path, data, encoding: str = "utf-8", ensure_ascii: bool = False, indent: int = 4) -> Path:
    """Escreve um objeto JSON de forma segura e retorna o Path escrito."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding=encoding) as f:
        json.dump(data, f, ensure_ascii=ensure_ascii, indent=indent)
    return path


def default_output_json_name(prova: str) -> str:
    return f"questoes_{prova}.json"
