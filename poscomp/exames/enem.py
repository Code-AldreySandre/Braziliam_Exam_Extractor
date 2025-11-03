from poscomp.extrator.base import BaseExtractor


class EnemExtractor(BaseExtractor):
    def __init__(self, pdf_path: str, prova_nome: str, output_img_folder: str = "imgs"):
        # Padrões genéricos; pode ser necessário ajustar para variações reais do ENEM
        questao_re = r"(QUESTÃO\s(\d{1,3})\s+[–-]\s+)(.*?)(?=QUESTÃO\s\d{1,3}\s+[–-]|$)"
        alternativa_re = r"\n([A-E])\)\s*(.*?)\s*(?=\n[A-E]\)|$)"
        super().__init__(pdf_path, prova_nome, output_img_folder,
                         questao_re, alternativa_re, nicho_map={})


class EnemExtractor(BaseExtractor):
    def __init__(self, pdf_path: str, prova_nome: str, output_img_folder: str = "imgs"):
        # Padrões genéricos; pode ser necessário ajustar para variações reais do ENEM
        questao_re = r"(QUESTÃO\s(\d{1,3})\s+[–-]\s+)(.*?)(?=QUESTÃO\s\d{1,3}\s+[–-]|$)"
        alternativa_re = r"\n([A-E])\)\s*(.*?)\s*(?=\n[A-E]\)|$)"
        super().__init__(pdf_path, prova_nome, output_img_folder,
                         questao_re, alternativa_re, nicho_map={})
