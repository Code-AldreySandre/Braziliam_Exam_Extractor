import logging
import re
from pathlib import Path
from typing import Dict, List, Optional
import fitz
import json


from poscomp.extrator.models import Questao, Tabela, normalizar_espacos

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

    def _get_questao_bbox(self, pagina: fitz.Page, start_match: re.Match, end_match: Optional[re.Match] = None) -> Optional[List[float]]:
        """Calcula o BBox de uma questão usando as coordenadas do texto."""
        try:
            start_pos = start_match.start()
            end_pos_num = start_match.end()
            start_rect = pagina.search_for(pagina.get_text("text")[start_pos:end_pos_num])
            if start_rect:
                start_rect = [start_rect[0]] 
            if not start_rect:
                return None
            
            x0, y0, _, _ = start_rect[0]

            if end_match:
                end_pos = end_match.start()
            else:
                end_pos = len(pagina.get_text("text"))

            questao_text = pagina.get_text("text")[start_pos:end_pos]
            full_rects = pagina.search_for(questao_text)
            
            if not full_rects:
                x1 = pagina.rect.width
                y1 = pagina.rect.height
                return [x0, y0, x1, y1]
            
            full_bbox = fitz.Rect()

            for rect in full_rects:
                full_bbox.include_rect(rect)
            
            return list(full_bbox)

        except Exception as e:
            LOGGER.warning(f"Erro ao calcular BBox da questão: {e}")
            return None

    def _extrair_tabelas_da_pagina(self, pagina: fitz.Page, pagina_num: int) -> List[Tabela]:
        """Extrai tabelas de uma página usando PyMuPDF."""
        tabelas = []

        try:
            table_finder = pagina.find_tables()
            tables = list(table_finder)

            LOGGER.debug(
                f"Buscando tabelas na página {pagina_num}: {len(tables)} encontrada(s)")

            for table in tables:
                try:
                    table_data = table.extract()
                    table_data = [[cell.strip() if cell and isinstance(cell, str) else "" for cell in row]
                                  for row in table_data if any(cell for cell in row if cell)]

                    if not table_data:
                        continue
                    headers = None
                    if len(table_data) > 1:
                        primeira_linha = table_data[0]
            
                        if any(not cell.replace('.', '').replace('-', '').isdigit()
                               for cell in primeira_linha if cell):
                            headers = primeira_linha
                            table_data = table_data[1:]

                    bbox = list(table.bbox) 

                    tabela = Tabela(
                        page_num=pagina_num,
                        bbox=bbox,
                        data=table_data,
                        headers=headers
                    )
                    tabelas.append(tabela)

                    LOGGER.debug(
                        f"Tabela extraída na página {pagina_num}: {len(table_data)} linhas x {len(table_data[0]) if table_data else 0} colunas")

                except Exception as e:
                    LOGGER.warning(
                        f"Erro ao extrair tabela da página {pagina_num}: {e}")
                    continue

        except Exception as e:
            LOGGER.debug(
                f"Nenhuma tabela encontrada na página {pagina_num}: {e}")

        return tabelas

    def _encontrar_questao_mais_proxima(self, bbox_alvo: List[float], questoes_pag: List[Questao]) -> Optional[Questao]:
        """Encontra a questão mais próxima de um BBox alvo (tabela ou imagem)."""
        if not questoes_pag:
            return None

        bbox_alvo_rect = fitz.Rect(bbox_alvo)
        min_dist = float('inf')
        questao_mais_proxima = None

        for questao in questoes_pag:
            if not questao.bbox:
                continue

            questao_rect = fitz.Rect(questao.bbox)
            dist_vertical = abs(bbox_alvo_rect.y0 - questao_rect.y0)

            if questao_rect.contains(bbox_alvo_rect):
                dist_vertical = 0
            if dist_vertical < min_dist:
                min_dist = dist_vertical
                questao_mais_proxima = questao
            
        return questao_mais_proxima

    def _associar_tabelas_a_questoes(self, questoes: List[Questao]) -> None:
        """Associa tabelas às questões baseado na proximidade na página."""
        questoes_por_pagina: Dict[int, List[Questao]] = {}
        for q in questoes:
            questoes_por_pagina.setdefault(q.page_num, []).append(q)

        for i, pagina in enumerate(self._doc):
            pagina_num = i + 1

            if pagina_num not in questoes_por_pagina:
                continue

            tabelas = self._extrair_tabelas_da_pagina(pagina, pagina_num)
            if not tabelas:
                continue

            questoes_pag = sorted(
                questoes_por_pagina[pagina_num], key=lambda q: q.numero)

            for tabela in tabelas:
                questao_mais_proxima = self._encontrar_questao_mais_proxima(
                    tabela.bbox, questoes_pag)

                if questao_mais_proxima:
                    questao_mais_proxima.tabelas.append(tabela)
                    LOGGER.debug(
                        f"Tabela associada à questão {questao_mais_proxima.numero} (BBox: {tabela.bbox})")

    def extrair_questoes_com_paginas(self) -> List[Questao]:
        questoes: List[Questao] = []

        for i, texto in enumerate(self.texto_paginas):
            pagina_num = i + 1
            pagina = self._doc[i]
            matches = list(self._questao_pattern.finditer(texto))
            if not matches:
                continue

            for idx, match in enumerate(matches):
                try:
                    groups = match.groups()
                    if len(groups) == 3:
                        _full, num_str, texto_questao = groups
                    else: 
                        num_str, texto_questao = groups

                    numero = int(num_str)
                    partes = re.split(r"\n[A-E]\)", texto_questao, maxsplit=1)
                    enunciado = partes[0].strip(
                    ) if partes else texto_questao.strip()
                except ValueError as e:
                    LOGGER.warning(
                        f"Erro ao extrair questão: {e}. Grupos capturados: {match.groups()}")
                    continue

                alternativas = self._parse_alternativas(texto_questao)
                next_match = matches[idx + 1] if idx + 1 < len(matches) else None
                bbox = self._get_questao_bbox(pagina, match, next_match)
                questao = Questao(numero=numero, enunciado=enunciado,
                                  alternativas=alternativas, page_num=pagina_num, bbox=bbox)
                questao.subject = self._define_nicho(numero)

                questoes.append(questao)

        
        self._associar_tabelas_a_questoes(questoes)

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
            questoes_pag = sorted(
                questoes_por_pagina[pagina_num], key=lambda q: q.numero)
            imgs_processadas = set()

            for img_index, img in enumerate(imagens, start=1):
                xref = img[0]
                bbox = pagina.get_image_bbox(img)
                if not bbox:
                    continue

                img_key = f"{xref}_{bbox}"
                if img_key in imgs_processadas:
                    continue
                imgs_processadas.add(img_key)

                base_im = self._doc.extract_image(xref)
                image_bytes = base_im["image"]
                image_ext = base_im.get("ext", "png")

                bbox_list = list(bbox)
                questao = self._encontrar_questao_mais_proxima(
                    bbox_list, questoes_pag)

                if questao:
                    img_name = f"{self.prova_nome}_questao_{questao.numero:02d}_img_{len(questao.images)+1}.{image_ext}"
                    img_path = self.output_img_folder / img_name
                    img_path.write_bytes(image_bytes)
                    questao.images.append(str(img_path))
                    LOGGER.debug(
                        f"Imagem {img_name} associada à questão {questao.numero} (BBox: {bbox_list})")
                    try:
                        if not getattr(questao, 'image_description', None):
                            questao.image_description = ""
                    except Exception:
                        questao.image_description = ""

    def salvar_questoes_json(self, questoes: List[Questao], output_json: Optional[str] = None) -> Path:
        output = Path(output_json) if output_json else Path(
            f"questoes_{self.prova_nome}.json")
        with output.open("w", encoding="utf-8") as f:
            json.dump([q.to_dict() for q in questoes],
                      f, indent=4, ensure_ascii=False)
        LOGGER.info("Questões salvas no arquivo %s", output)
        return output
