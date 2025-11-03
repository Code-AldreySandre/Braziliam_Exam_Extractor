from poscomp.extrator.base import BaseExtractor
from poscomp.extrator.io import ensure_dir
import fitz  # PyMuPDF
from pathlib import Path


class EnadeExtractor(BaseExtractor):
    def __init__(self, pdf_path: str, prova_nome: str, output_img_folder: str = "imgs"):

        # Regex para capturar a questão inteira, com 3 grupos:
        # 1. Cabeçalho completo da questão (QUESTÃO XX)
        # 2. Número da questão
        # 3. Texto da questão
        questao_re = r"(?:^|\n)(?:QUEST[ÃA]O|QuEStãO)\s*(\d{1,3})\s*[-–]*\s*([\s\S]*?)(?=(?:QUEST[ÃA]O|QuEStãO)\s*\d{1,3}|$)"

        # Regex para alternativas A–E que aparece após "É correto apenas" ou similar
        alternativa_re = r"(?:^|\n)\s*([A-E])\s*(.*?)(?=\n[A-E]|$)"

        super().__init__(
            pdf_path,
            prova_nome,
            output_img_folder,
            questao_re,
            alternativa_re
        )

    def extrair_e_salvar_imagens(self, questoes):
        ensure_dir(Path(self.output_img_folder))

        # A lógica de extração de imagens da classe base já é suficiente.
        # Se precisar de uma lógica customizada para o ENADE, pode sobrescrever este método.
        # Por enquanto, chamamos a implementação da classe base.
        super().extrair_e_salvar_imagens(questoes)
