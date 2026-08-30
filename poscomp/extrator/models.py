from typing import Dict, List, Optional, Any
import re
from dataclasses import dataclass, field


def normalizar_espacos(texto: str) -> str:
    """
    Remove espaços em excesso de um texto.

    - Remove espaços múltiplos consecutivos
    - Remove espaços no início e fim
    - Normaliza quebras de linha múltiplas
    - Preserva a estrutura básica do texto
    """
    if not texto or not isinstance(texto, str):
        return texto

    texto = texto.strip()
    texto = re.sub(r' {2,}', ' ', texto)
    texto = re.sub(r'\n{3,}', '\n\n', texto)
    texto = re.sub(r'\s+([.,;:!?)])', r'\1', texto)
    texto = re.sub(r'([([])\s+', r'\1', texto)

    return texto


@dataclass
class Tabela:
    """Representa uma tabela extraída do PDF."""
    page_num: int
    bbox: List[float]
    data: List[List[str]]
    headers: Optional[List[str]] = None

    def to_dict(self) -> Dict[str, Any]:
        data_limpa = [[normalizar_espacos(cell) if cell else "" for cell in row]
                      for row in self.data]
        headers_limpos = [normalizar_espacos(
            h) if h else "" for h in self.headers] if self.headers else None

        return {
            "page_num": self.page_num,
            "bbox": self.bbox,
            "data": data_limpa,
            "headers": headers_limpos,
            "rows": len(self.data),
            "cols": len(self.data[0]) if self.data else 0
        }


@dataclass
class Questao:
    """Representa uma questão extraída da prova."""
    numero: int
    enunciado: str
    alternativas: Dict[str, str]
    page_num: int
    bbox: Optional[List[float]] = None
    images: List[str] = field(default_factory=list)
    tabelas: List[Tabela] = field(default_factory=list)
    subject: Optional[str] = None
    image_description: str = ""

    def to_dict(self) -> Dict:
        enunciado_limpo = normalizar_espacos(self.enunciado)
        alternativas_limpas = {
            letra: normalizar_espacos(texto)
            for letra, texto in self.alternativas.items()
        }

        return {
            "numero": self.numero,
            "enunciado": enunciado_limpo,
            "alternativas": alternativas_limpas,
            "page_num": self.page_num,
            "bbox": self.bbox,
            "images": self.images,
            "image_description": self.image_description,
            "has_images": bool(self.images),
            "has_image_description": bool(self.image_description and self.image_description.strip()),
            "tabelas": [t.to_dict() for t in self.tabelas],
            "has_tabelas": bool(self.tabelas),
            "subject": self.subject,
        }