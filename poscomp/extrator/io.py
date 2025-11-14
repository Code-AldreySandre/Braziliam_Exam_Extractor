"""Helpers de I/O e utilitários de caminho para o extrator.

Este módulo contém funções pequenas e testáveis usadas pela CLI e pelos
extractors: garantir diretórios, resolver caminhos padrão de PDFs por prova
e escrita segura de JSON.
"""
from pathlib import Path
from typing import Optional, List, Tuple
import json

from . import config


def ensure_dir(path: Path) -> Path:
    """Garante que o diretório exista e retorna o Path."""
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def resolve_default_pdf(prova: str, exam: str) -> Path:
    """Resolve o caminho padrão do PDF a partir do tipo de exame e ano/prova.

    Convenção atual (padrão do repositório): provas/{exam}/{prova}/caderno_{prova}.pdf
    O parâmetro `exam` é aceito para organizar PDFs em pastas por tipo de exame
    (p. ex. diferentes pastas para ENEM/ENADE/POSCOMP).
    """
    prova = str(prova)
    exam = str(exam).lower()
    return config.PROVAS_DIR / exam / prova / f"caderno_{prova}.pdf"


def safe_write_json(path: Path, data, encoding: str = config.JSON_ENCODING,
                    ensure_ascii: bool = config.JSON_ENSURE_ASCII,
                    indent: int = config.JSON_INDENT) -> Path:
    """Escreve um objeto JSON de forma segura e retorna o Path escrito."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding=encoding) as f:
        json.dump(data, f, ensure_ascii=ensure_ascii, indent=indent)
    return path


def default_output_json_name(prova: str) -> str:
    """Gera o nome padrão para o arquivo JSON de saída.

    Args:
        prova: O identificador da prova (geralmente o ano)

    Returns:
        O caminho padrão para o arquivo JSON no diretório configurado
    """
    # Mantém compatibilidade: retorna o caminho padrão para JSON com base em prova e exam
    # Nota: preferir usar `default_output_json_name_for(exam, prova)` com ambos os parâmetros.
    ensure_dir(config.OUTPUT_DIR)
    return str(config.OUTPUT_DIR / f"{config.JSON_PREFIX}_{prova}.json")


def get_output_dir(exam: str, prova: str) -> Path:
    """Retorna o diretório de saída para um exame/ano e garante que exista.

    Exemplo: output/enade/2021
    """
    path = config.OUTPUT_DIR / str(exam).lower() / str(prova)
    ensure_dir(path)
    return path


def get_images_dir(exam: str, prova: str) -> Path:
    """Retorna o diretório de imagens para um exame/ano e garante que exista.

    Exemplo: output/enade/2021/imgs
    """
    path = get_output_dir(exam, prova) / "imgs"
    ensure_dir(path)
    return path


def default_output_json_name_for(exam: str, prova: str) -> str:
    """Gera o caminho padrão para o arquivo JSON de saída usando exame e prova.

    Args:
        exam: nome do exame (poscomp/enem/enade)
        prova: identificador/ano da prova

    Returns:
        Caminho completo para o arquivo JSON no diretório configurado
    """
    out_dir = get_output_dir(exam, prova)
    return str(out_dir / f"{config.JSON_PREFIX}_{prova}.json")


def discover_all_pdfs() -> List[Tuple[str, str, Path]]:
    """Descobre todos os PDFs disponíveis na estrutura de diretórios.

    Returns:
        Lista de tuplas (exam, prova, pdf_path) para todos os PDFs encontrados
    """
    pdfs = []

    if not config.PROVAS_DIR.exists():
        return pdfs

    for exam_dir in config.PROVAS_DIR.iterdir():
        if not exam_dir.is_dir():
            continue

        exam = exam_dir.name.lower()

        for prova_dir in exam_dir.iterdir():
            if not prova_dir.is_dir():
                continue

            prova = prova_dir.name
            pdf_path = prova_dir / f"caderno_{prova}.pdf"

            if pdf_path.exists():
                pdfs.append((exam, prova, pdf_path))

    return sorted(pdfs)  # Ordena por exam, depois por prova


def get_available_exams() -> List[str]:
    """Retorna lista de exames disponíveis baseado nos diretórios existentes."""
    if not config.PROVAS_DIR.exists():
        return []

    return [d.name.lower() for d in config.PROVAS_DIR.iterdir() if d.is_dir()]


def get_available_provas_for_exam(exam: str) -> List[str]:
    """Retorna lista de anos/provas disponíveis para um exame específico."""
    exam_dir = config.PROVAS_DIR / exam.lower()
    if not exam_dir.exists():
        return []

    provas = []
    for prova_dir in exam_dir.iterdir():
        if not prova_dir.is_dir():
            continue

        prova = prova_dir.name
        pdf_path = prova_dir / f"caderno_{prova}.pdf"

        if pdf_path.exists():
            provas.append(prova)

    return sorted(provas)
    # nota: retorno extra removido (inacessível e referenciava variável inexistente)
