from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class Questao:
    """Representa uma questão extraída da prova."""
    numero: int
    enunciado: str
    alternativas: Dict[str, str]
    page_num: int
    images: List[str] = field(default_factory=list)
    subject: Optional[str] = None

    def to_dict(self) -> Dict:
        return {
            "numero": self.numero,
            "enunciado": self.enunciado,
            "alternativas": self.alternativas,
            "page_num": self.page_num,
            "images": self.images,
            "has_images": bool(self.images),
            "subject": self.subject,
        }


@dataclass
class Questao:
    """Representa uma questão extraída da prova."""
    numero: int
    enunciado: str
    alternativas: Dict[str, str]
    page_num: int
    images: List[str] = field(default_factory=list)
    subject: Optional[str] = None

    def to_dict(self) -> Dict:
        return {
            "numero": self.numero,
            "enunciado": self.enunciado,
            "alternativas": self.alternativas,
            "page_num": self.page_num,
            "images": self.images,
            "has_images": bool(self.images),
            "subject": self.subject,
        }
