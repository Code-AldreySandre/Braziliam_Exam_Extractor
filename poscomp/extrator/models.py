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

    # Remove espaços no início e fim
    texto = texto.strip()

    # Substitui múltiplos espaços por um único espaço
    texto = re.sub(r' {2,}', ' ', texto)

    # Substitui múltiplas quebras de linha por no máximo 2
    texto = re.sub(r'\n{3,}', '\n\n', texto)

    # Remove espaços antes de pontuação
    texto = re.sub(r'\s+([.,;:!?)])', r'\1', texto)

    # Remove espaços após parênteses/colchetes de abertura
    texto = re.sub(r'([([])\s+', r'\1', texto)

    return texto


@dataclass
class Tabela:
    """Representa uma tabela extraída do PDF."""
    page_num: int
    bbox: List[float]  # [x0, y0, x1, y1] - coordenadas da tabela
    data: List[List[str]]  # Dados da tabela como matriz
    headers: Optional[List[str]] = None  # Cabeçalhos se detectados

    def to_dict(self) -> Dict[str, Any]:
        # Normaliza dados da tabela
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
    bbox: Optional[List[float]] = None  # [x0, y0, x1, y1] - coordenadas da questão
    images: List[str] = field(default_factory=list)
    tabelas: List[Tabela] = field(default_factory=list)
    subject: Optional[str] = None

    # Descrição textual única da(s) imagens associadas (string vazia por padrão)
    # Formato: single string para a questão (não uma lista).
    image_description: str = ""

    def to_dict(self) -> Dict:
        # Normaliza textos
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
            # Indica se existe descrição textual preenchida para a questão
            "has_image_description": bool(self.image_description and self.image_description.strip()),
            "tabelas": [t.to_dict() for t in self.tabelas],
            "has_tabelas": bool(self.tabelas),
            "subject": self.subject,
            # Nota: campos de extração matemática removidos (implementação instável)
        }
