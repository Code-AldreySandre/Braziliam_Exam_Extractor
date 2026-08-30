"""Script principal para execução dos extractors.

Ponto de entrada que utiliza a CLI modular definida em poscomp.extrator.cli.
Redirecionamos para o módulo de CLI para manter consistência com a estrutura
do projeto.
"""
from poscomp.exames.enade import EnadeExtractor
from poscomp.exames.enem import EnemExtractor
from poscomp.exames.poscomp import PoscompExtractor
from poscomp.extrator.cli import run_from_cli
import sys
from pathlib import Path

ROOT = Path(__file__).parent.resolve()
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

if __name__ == "__main__":
    run_from_cli()
