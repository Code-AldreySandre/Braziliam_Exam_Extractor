from typing import Dict

from poscomp.extrator.base import BaseExtractor


class PoscompExtractor(BaseExtractor):
    def __init__(self, pdf_path: str, prova_nome: str, output_img_folder: str = "imgs"):
        questao_re = r"(?:^|\n)(QUESTÃO\s+(\d{1,2})\s*[–-]\s*)((?:(?!QUESTÃO\s+\d{1,2}\s*[–-]).)*)"
        alternativa_re = r"\n([A-E])\)\s*(.*?)\s*(?=\n[A-E]\)|$)"
        nicho_map: Dict[range, str] = {
            range(1, 21): "MAT",
            range(21, 51): "FumComp",
            range(51, 71): "TecComp",
        }
        super().__init__(pdf_path, prova_nome, output_img_folder,
                         questao_re, alternativa_re, nicho_map)
