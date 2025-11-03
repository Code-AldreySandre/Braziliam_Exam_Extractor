"""CLI para executar os extractors de provas.

Este módulo é um pequeno wrapper que mapeia a opção --exam para a classe
de extractor correspondente e executa o fluxo: extrair questões, salvar
imagens e escrever JSON.

O código faz tentativas de import (compatibilidade com duas estruturas):
- se você mover os extractors para um package `extrator`, a importação será
  compatível; senão o fallback para `extrator_poscomp` (arquivo raiz) também funciona.
"""
import argparse
import logging
from pathlib import Path
from typing import Dict

from .io import resolve_default_pdf, ensure_dir, default_output_json_name_for, get_images_dir, safe_write_json

LOGGER = logging.getLogger(__name__)


def _import_extractors() -> Dict[str, type]:
    """Tenta importar as classes de extractor de diferentes locais.

    Retorna um dicionário mapping de nome (lowercase) -> classe
    """
    mapping = {}
    try:
        # primeira tentativa: package organizado (extrator.poscomp etc.)
        from extrator.poscomp import PoscompExtractor  # type: ignore
        from extrator.enem import EnemExtractor  # type: ignore
        from extrator.enade import EnadeExtractor  # type: ignore

        mapping["poscomp"] = PoscompExtractor
        mapping["enem"] = EnemExtractor
        mapping["enade"] = EnadeExtractor
        return mapping
    except Exception:
        LOGGER.debug(
            "Fallback: importando classes diretamente de extrator_poscomp")

    # fallback para script único `extrator_poscomp.py` na raiz
    try:
        from extrator_poscomp import PoscompExtractor, EnemExtractor, EnadeExtractor  # type: ignore

        mapping["poscomp"] = PoscompExtractor
        mapping["enem"] = EnemExtractor
        mapping["enade"] = EnadeExtractor
        return mapping
    except Exception as exc:
        LOGGER.error(
            "Não foi possível localizar classes de extractor: %s", exc)
        raise


def configure_logging(verbose: bool) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(level=level, format="%(levelname)s: %(message)s")


def run_from_cli(argv=None):
    parser = argparse.ArgumentParser(
        description="Executa um extractor de prova (POSCOMP/ENEM/ENADE).")
    parser.add_argument("--exam", choices=["poscomp", "enem", "enade"], default="poscomp",
                        help="Tipo de prova a extrair")
    parser.add_argument("--prova", default="2022",
                        help="Ano da prova (ex: 2022)")
    parser.add_argument("--pdf", default=None,
                        help="Caminho para o arquivo PDF (opcional)")
    parser.add_argument("--out-imgs", default=None,
                        help="Pasta de saída para imagens (se não informada, usa padrão por exame/ano)")
    parser.add_argument("--out-json", default=None,
                        help="Arquivo JSON de saída (opcional)")
    parser.add_argument("--verbose", action="store_true",
                        help="Ativa logs detalhados")

    args = parser.parse_args(argv)

    configure_logging(args.verbose)

    extractors = _import_extractors()
    extractor_cls = extractors.get(args.exam)
    if extractor_cls is None:
        raise SystemExit(f"Exam '{args.exam}' não suportado")

    pdf_path = args.pdf or str(resolve_default_pdf(args.prova, args.exam))
    # Pasta de imagens: se fornecida usa a fornecida, caso contrário usa o padrão por exame/ano
    if args.out_imgs:
        out_imgs = Path(args.out_imgs)
        ensure_dir(out_imgs)
    else:
        out_imgs = get_images_dir(args.exam, args.prova)

    out_json = args.out_json or default_output_json_name_for(
        args.exam, args.prova)

    LOGGER.info("Iniciando extração: exam=%s prova=%s pdf=%s",
                args.exam, args.prova, pdf_path)

    extractor = extractor_cls(
        pdf_path=pdf_path, prova_nome=args.prova, output_img_folder=str(out_imgs))
    try:
        questoes = extractor.extrair_questoes_com_paginas()
        extractor.extrair_e_salvar_imagens(questoes)
        extractor.salvar_questoes_json(questoes, out_json)
    finally:
        try:
            extractor.close()
        except Exception:
            LOGGER.debug("Erro ao fechar extractor (ignorado)")


if __name__ == "__main__":
    run_from_cli()
