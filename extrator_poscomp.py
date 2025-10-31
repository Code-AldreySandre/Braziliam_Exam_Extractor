"""Compat shim: expõe os extractors no módulo raiz para compatibilidade.

Este arquivo mantém a compatibilidade com scripts e CLIs antigos que importam
`PoscompExtractor`, `EnemExtractor` e `EnadeExtractor` diretamente de
`extrator_poscomp`. Internamente redirecionamos para as implementações
modulares em `poscomp.extrator`.
"""
from typing import Optional
import logging

try:
    # Import das implementações modulares
    from poscomp.extrator.poscomp import PoscompExtractor  # type: ignore
    from poscomp.extrator.enem import EnemExtractor  # type: ignore
    from poscomp.extrator.enade import EnadeExtractor  # type: ignore
except Exception:
    # Fallback: usuário pode ainda ter versões anteriores que definem as
    # classes neste mesmo módulo. Em caso de falha de import, deixamos que
    # a importação falhe com erro claro.
    raise

LOGGER = logging.getLogger(__name__)
LOG_FORMAT = "%(levelname)s: %(message)s"


def _configure_logging(verbose: bool = False) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(level=level, format=LOG_FORMAT)


def main(prova_nome: str = "2022", output_img_folder: str = "imgs", pdf_path: Optional[str] = None, verbose: bool = False) -> None:
    _configure_logging(verbose)

    if not pdf_path:
        pdf_path = f"Provas/{prova_nome}/caderno_{prova_nome}.pdf"

    extractor = PoscompExtractor(
        pdf_path=pdf_path, prova_nome=prova_nome, output_img_folder=output_img_folder)
    try:
        questoes = extractor.extrair_questoes_com_paginas()
        extractor.extrair_e_salvar_imagens(questoes)
        extractor.salvar_questoes_json(questoes, f"questoes_{prova_nome}.json")
    finally:
        extractor.close()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Extrai questões e imagens de provas Poscomp (PDF).")
    parser.add_argument("--prova", default="2022",
                        help="Ano da prova (ex: 2022)")
    parser.add_argument("--pdf", default=None,
                        help="Caminho para o arquivo PDF (opcional)")
    parser.add_argument("--out-imgs", default="imgs",
                        help="Pasta de saída para imagens")
    parser.add_argument("--verbose", action="store_true",
                        help="Ativa logs detalhados")

    args = parser.parse_args()
    main(prova_nome=args.prova, output_img_folder=args.out_imgs,
         pdf_path=args.pdf, verbose=args.verbose)
