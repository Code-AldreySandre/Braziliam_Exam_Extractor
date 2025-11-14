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

# Garantir que o diretório raiz do projeto esteja no sys.path quando
# o script for executado diretamente (ex: `python extrator_poscomp.py`).
# Isso evita erros de import como "No module named 'poscomp.extrator.models'"
# quando o package não é resolvido automaticamente.
ROOT = Path(__file__).parent.resolve()
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Import da CLI modular

# Expõe os extractors no namespace do módulo para compatibilidade

if __name__ == "__main__":
    run_from_cli()
