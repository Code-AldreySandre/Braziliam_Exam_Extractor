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

from .io import (resolve_default_pdf, ensure_dir, default_output_json_name_for,
                 get_images_dir, safe_write_json, discover_all_pdfs,
                 get_available_exams, get_available_provas_for_exam)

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


def run_list_command(args):
    """Lista todas as provas disponíveis."""
    available_pdfs = discover_all_pdfs()

    if args.exam:
        available_pdfs = [(e, p, path)
                          for e, p, path in available_pdfs if e == args.exam.lower()]

    if not available_pdfs:
        if args.exam:
            print(f"Nenhuma prova encontrada para {args.exam}")
        else:
            print("Nenhuma prova encontrada")
        return

    print("Provas disponíveis:")
    current_exam = None
    for exam, prova, pdf_path in available_pdfs:
        if exam != current_exam:
            print(f"\n{exam.upper()}:")
            current_exam = exam
        print(f"  - {prova} ({pdf_path})")


def run_extract_command(args):
    """Executa extração de uma prova específica."""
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
        LOGGER.info("Extração concluída: %d questões extraídas", len(questoes))
    finally:
        try:
            extractor.close()
        except Exception:
            LOGGER.debug("Erro ao fechar extractor (ignorado)")


def run_extract_all_command(args):
    """Executa extração de todas as provas disponíveis."""
    available_pdfs = discover_all_pdfs()

    if args.exam:
        available_pdfs = [(e, p, path)
                          for e, p, path in available_pdfs if e == args.exam.lower()]

    if not available_pdfs:
        if args.exam:
            LOGGER.error(f"Nenhuma prova encontrada para {args.exam}")
        else:
            LOGGER.error("Nenhuma prova encontrada")
        return

    LOGGER.info("Encontradas %d provas para processar", len(available_pdfs))

    extractors = _import_extractors()
    success_count = 0
    error_count = 0

    for exam, prova, pdf_path in available_pdfs:
        try:
            LOGGER.info("Processando: %s %s", exam.upper(), prova)

            extractor_cls = extractors.get(exam)
            if extractor_cls is None:
                LOGGER.error("Extractor não encontrado para %s", exam)
                error_count += 1
                if not args.continue_on_error:
                    break
                continue

            out_imgs = get_images_dir(exam, prova)
            out_json = default_output_json_name_for(exam, prova)

            extractor = extractor_cls(
                pdf_path=str(pdf_path), prova_nome=prova, output_img_folder=str(out_imgs))

            try:
                questoes = extractor.extrair_questoes_com_paginas()
                extractor.extrair_e_salvar_imagens(questoes)
                extractor.salvar_questoes_json(questoes, out_json)
                LOGGER.info("✓ %s %s: %d questões extraídas",
                            exam.upper(), prova, len(questoes))
                success_count += 1
            finally:
                try:
                    extractor.close()
                except Exception:
                    pass

        except Exception as e:
            LOGGER.error("✗ Erro ao processar %s %s: %s",
                         exam.upper(), prova, e)
            error_count += 1
            if not args.continue_on_error:
                break

    LOGGER.info("Processamento concluído: %d sucessos, %d erros",
                success_count, error_count)


def run_from_cli(argv=None):
    parser = argparse.ArgumentParser(
        description="Executa um extractor de prova (POSCOMP/ENEM/ENADE).")

    subparsers = parser.add_subparsers(
        dest='command', help='Comandos disponíveis')

    # Comando padrão: extrair uma prova específica
    extract_parser = subparsers.add_parser(
        'extract', help='Extrair uma prova específica')
    extract_parser.add_argument("--exam", choices=["poscomp", "enem", "enade"], default="poscomp",
                                help="Tipo de prova a extrair")
    extract_parser.add_argument("--prova", default="2022",
                                help="Ano da prova (ex: 2022)")
    extract_parser.add_argument("--pdf", default=None,
                                help="Caminho para o arquivo PDF (opcional)")
    extract_parser.add_argument("--out-imgs", default=None,
                                help="Pasta de saída para imagens (se não informada, usa padrão por exame/ano)")
    extract_parser.add_argument("--out-json", default=None,
                                help="Arquivo JSON de saída (opcional)")
    extract_parser.add_argument("--verbose", action="store_true",
                                help="Ativa logs detalhados")

    # Comando para extrair tudo
    batch_parser = subparsers.add_parser(
        'extract-all', help='Extrair todas as provas disponíveis')
    batch_parser.add_argument("--exam", default=None,
                              help="Filtrar por exame específico (opcional)")
    batch_parser.add_argument("--verbose", action="store_true",
                              help="Ativa logs detalhados")
    batch_parser.add_argument("--continue-on-error", action="store_true",
                              help="Continua processamento mesmo se uma prova falhar")

    # Comando para listar provas disponíveis
    list_parser = subparsers.add_parser(
        'list', help='Listar provas disponíveis')
    list_parser.add_argument("--exam", default=None,
                             help="Filtrar por exame específico (opcional)")

    # Para compatibilidade com versão anterior (sem subcomandos)
    # Se não há subcomando, assume 'extract'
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

    # Se não há comando, assume extract (compatibilidade)
    if not hasattr(args, 'command') or args.command is None:
        args.command = 'extract'

    if args.command == 'list':
        run_list_command(args)
    elif args.command == 'extract-all':
        run_extract_all_command(args)
    else:  # 'extract' ou compatibilidade
        run_extract_command(args)

    # Observação: anteriormente havia um bloco redundante aqui que re-importava
    # os extractors e recalculava pdf_path — removido porque era duplicado e
    # poderia causar efeitos colaterais após o dispatch do comando.
if __name__ == "__main__":
    run_from_cli()
