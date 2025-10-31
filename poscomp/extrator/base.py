import json
import logging
import re
from pathlib import Path
from typing import Dict, List, Optional

import fitz

from .models import Questao

LOGGER = logging.getLogger(__name__)


class BaseExtractor:
    """Base para extratores de diferentes provas.

    Subclasses devem prover padrões (regex) e, opcionalmente, um mapa de nichos.
    """

    def __init__(self, pdf_path: str, prova_nome: str, output_img_folder: str = "imgs",
                 questao_pattern: Optional[str] = None, alternativa_pattern: Optional[str] = None,
                 nicho_map: Optional[Dict[range, str]] = None):
        self.pdf_path = Path(pdf_path)
        self.prova_nome = prova_nome
        self.output_img_folder = Path(output_img_folder)
        self.output_img_folder.mkdir(parents=True, exist_ok=True)

        if not questao_pattern or not alternativa_pattern:
            raise ValueError(
                "Subclasses devem fornecer 'questao_pattern' e 'alternativa_pattern'")

        self._questao_pattern = re.compile(
            questao_pattern, re.DOTALL | re.IGNORECASE)
        self._alternativa_pattern = re.compile(alternativa_pattern, re.DOTALL)
        self._nicho_map = nicho_map or {}

        self._doc = fitz.open(str(self.pdf_path))
        self.texto_paginas: List[str] = [
            pagina.get_text("text") for pagina in self._doc]

    def close(self) -> None:
        try:
            self._doc.close()
        except Exception:
            LOGGER.debug("Erro ao fechar o documento (ignorado)")

    def _define_nicho(self, numero_questao: int) -> Optional[str]:
        for r, label in self._nicho_map.items():
            if numero_questao in r:
                return label
        return None

    def _parse_alternativas(self, texto_questao: str) -> Dict[str, str]:
        alternativas: Dict[str, str] = {}
        for letra, texto_alt in self._alternativa_pattern.findall(texto_questao):
            alternativas[letra] = texto_alt.strip()
        return alternativas

    def extrair_questoes_com_paginas(self) -> List[Questao]:
        questoes: List[Questao] = []

        for i, texto in enumerate(self.texto_paginas):
            pagina_num = i + 1
            matches = self._questao_pattern.findall(texto)
            if not matches:
                continue

            for _full, num_str, texto_questao in matches:
                numero = int(num_str)

                partes = re.split(r"\n[A-E]\)", texto_questao, maxsplit=1)
                enunciado = partes[0].strip(
                ) if partes else texto_questao.strip()

                alternativas = self._parse_alternativas(texto_questao)

                questao = Questao(numero=numero, enunciado=enunciado,
                                  alternativas=alternativas, page_num=pagina_num)
                questao.subject = self._define_nicho(numero)
                questoes.append(questao)

        return questoes

    def extrair_e_salvar_imagens(self, questoes: List[Questao]) -> None:
        questoes_por_pagina: Dict[int, List[Questao]] = {}
        for q in questoes:
            questoes_por_pagina.setdefault(q.page_num, []).append(q)

        for i, pagina in enumerate(self._doc):
            pagina_num = i + 1
            imagens = pagina.get_images(full=True)
            if not imagens:
                continue

            if pagina_num not in questoes_por_pagina:
                LOGGER.debug(
                    "Página %d contém imagens, mas não há questões associadas.", pagina_num)
                continue

            for img_index, img in enumerate(imagens, start=1):
                xref = img[0]
                base_im = self._doc.extract_image(xref)
                image_bytes = base_im["image"]
                image_ext = base_im.get("ext", "png")

                for questao in questoes_por_pagina[pagina_num]:
                    img_name = f"{self.prova_nome}_questao_{questao.numero:02d}_img_{img_index}.{image_ext}"
                    img_path = self.output_img_folder / img_name
                    img_path.write_bytes(image_bytes)
                    questao.images.append(str(img_path))

    def salvar_questoes_json(self, questoes: List[Questao], output_json: Optional[str] = None) -> Path:
        output = Path(output_json) if output_json else Path(
            f"questoes_{self.prova_nome}.json")
        with output.open("w", encoding="utf-8") as f:
            json.dump([q.to_dict() for q in questoes],
                      f, indent=4, ensure_ascii=False)
        LOGGER.info("Questões salvas no arquivo %s", output)
        return output


class BaseExtractor:
    """Base para extratores de diferentes provas.

    Subclasses devem prover padrões (regex) e, opcionalmente, um mapa de nichos.
    """

    def __init__(self, pdf_path: str, prova_nome: str, output_img_folder: str = "imgs",
                 questao_pattern: Optional[str] = None, alternativa_pattern: Optional[str] = None,
                 nicho_map: Optional[Dict[range, str]] = None):
        self.pdf_path = Path(pdf_path)
        self.prova_nome = prova_nome
        self.output_img_folder = Path(output_img_folder)
        self.output_img_folder.mkdir(parents=True, exist_ok=True)

        if not questao_pattern or not alternativa_pattern:
            raise ValueError(
                "Subclasses devem fornecer 'questao_pattern' e 'alternativa_pattern'")

        self._questao_pattern = re.compile(
            questao_pattern, re.DOTALL | re.IGNORECASE)
        self._alternativa_pattern = re.compile(alternativa_pattern, re.DOTALL)
        self._nicho_map = nicho_map or {}

        self._doc = fitz.open(str(self.pdf_path))
        self.texto_paginas: List[str] = [
            pagina.get_text("text") for pagina in self._doc]

    def close(self) -> None:
        try:
            self._doc.close()
        except Exception:
            LOGGER.debug("Erro ao fechar o documento (ignorado)")

    def _define_nicho(self, numero_questao: int) -> Optional[str]:
        for r, label in self._nicho_map.items():
            if numero_questao in r:
                return label
        return None

    def _parse_alternativas(self, texto_questao: str) -> Dict[str, str]:
        alternativas: Dict[str, str] = {}
        for letra, texto_alt in self._alternativa_pattern.findall(texto_questao):
            alternativas[letra] = texto_alt.strip()
        return alternativas

    def extrair_questoes_com_paginas(self) -> List[Questao]:
        questoes: List[Questao] = []

        for i, texto in enumerate(self.texto_paginas):
            pagina_num = i + 1
            matches = self._questao_pattern.findall(texto)
            if not matches:
                continue

            for _full, num_str, texto_questao in matches:
                numero = int(num_str)

                partes = re.split(r"\n[A-E]\)", texto_questao, maxsplit=1)
                enunciado = partes[0].strip(
                ) if partes else texto_questao.strip()

                alternativas = self._parse_alternativas(texto_questao)

                questao = Questao(numero=numero, enunciado=enunciado,
                                  alternativas=alternativas, page_num=pagina_num)
                questao.subject = self._define_nicho(numero)
                questoes.append(questao)

        return questoes

    def extrair_e_salvar_imagens(self, questoes: List[Questao]) -> None:
        questoes_por_pagina: Dict[int, List[Questao]] = {}
        for q in questoes:
            questoes_por_pagina.setdefault(q.page_num, []).append(q)

        for i, pagina in enumerate(self._doc):
            pagina_num = i + 1
            imagens = pagina.get_images(full=True)
            if not imagens:
                continue

            if pagina_num not in questoes_por_pagina:
                LOGGER.debug(
                    "Página %d contém imagens, mas não há questões associadas.", pagina_num)
                continue

            for img_index, img in enumerate(imagens, start=1):
                xref = img[0]
                base_im = self._doc.extract_image(xref)
                image_bytes = base_im["image"]
                image_ext = base_im.get("ext", "png")

                for questao in questoes_por_pagina[pagina_num]:
                    img_name = f"{self.prova_nome}_questao_{questao.numero:02d}_img_{img_index}.{image_ext}"
                    img_path = self.output_img_folder / img_name
                    img_path.write_bytes(image_bytes)
                    questao.images.append(str(img_path))

    def salvar_questoes_json(self, questoes: List[Questao], output_json: Optional[str] = None) -> Path:
        output = Path(output_json) if output_json else Path(
            f"questoes_{self.prova_nome}.json")
        with output.open("w", encoding="utf-8") as f:
            json.dump([q.to_dict() for q in questoes],
                      f, indent=4, ensure_ascii=False)
        LOGGER.info("Questões salvas no arquivo %s", output)
        return output
