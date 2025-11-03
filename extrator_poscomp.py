"""Script principal para execução dos extractors.

Ponto de entrada que utiliza a CLI modular definida em poscomp.extrator.cli.
Redirecionamos para o módulo de CLI para manter consistência com a estrutura
do projeto.
"""
# Import da CLI modular
from poscomp.extrator.cli import run_from_cli

# Expõe os extractors no namespace do módulo para compatibilidade
from poscomp.exames.poscomp import PoscompExtractor
from poscomp.exames.enem import EnemExtractor
from poscomp.exames.enade import EnadeExtractor

if __name__ == "__main__":
    run_from_cli()
