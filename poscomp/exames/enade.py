from poscomp.extrator.base import BaseExtractor
from poscomp.extrator.io import ensure_dir
import fitz 
from pathlib import Path


class EnadeExtractor(BaseExtractor):
    def __init__(self, pdf_path: str, prova_nome: str, output_img_folder: str = "imgs"):
        questao_re = r"(?:^|\n)(?:QUEST[ÃA]O|QuEStãO)\s*(\d{1,3})\s*[-–]*\s*([\s\S]*?)(?=(?:QUEST[ÃA]O|QuEStãO)\s*\d{1,3}|$)"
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
        super().extrair_e_salvar_imagens(questoes)
