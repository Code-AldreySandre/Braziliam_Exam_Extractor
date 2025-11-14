import json
import logging
import re
from pathlib import Path
from typing import Dict, List, Optional

import fitz

# Use absolute import to avoid issues when the top-level script is executed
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

    def _extrair_tabelas_da_pagina(self, pagina: fitz.Page, pagina_num: int) -> List[Tabela]:
        """Extrai tabelas de uma página usando PyMuPDF."""
        tabelas = []

        try:
            # Tenta detectar tabelas usando o método find_tables do PyMuPDF
            table_finder = pagina.find_tables()

            # Converte TableFinder para lista (compatível com PyMuPDF 1.23+)
            # TableFinder é iterável mas não tem __iter__, então convertemos diretamente
            tables = list(table_finder)

            LOGGER.debug(
                f"Buscando tabelas na página {pagina_num}: {len(tables)} encontrada(s)")

            for table in tables:
                try:
                    # Extrai os dados da tabela
                    table_data = table.extract()

                    # Remove linhas/colunas vazias (trata None como string vazia)
                    table_data = [[cell.strip() if cell and isinstance(cell, str) else "" for cell in row]
                                  for row in table_data if any(cell for cell in row if cell)]

                    if not table_data:
                        continue

                    # Detecta cabeçalhos (primeira linha se for diferente das outras)
                    headers = None
                    if len(table_data) > 1:
                        primeira_linha = table_data[0]
                        # Se a primeira linha tem texto e as outras têm números, assume cabeçalho
                        if any(not cell.replace('.', '').replace('-', '').isdigit()
                               for cell in primeira_linha if cell):
                            headers = primeira_linha
                            table_data = table_data[1:]

                    bbox = list(table.bbox)  # [x0, y0, x1, y1]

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

            # Associa cada tabela à questão mais próxima
            for tabela in tabelas:
                # Por simplicidade, associa à primeira questão da página
                # Pode ser melhorado usando coordenadas para encontrar a questão mais próxima
                questao_mais_proxima = questoes_pag[0] if questoes_pag else None

                if questao_mais_proxima:
                    questao_mais_proxima.tabelas.append(tabela)
                    LOGGER.debug(
                        f"Tabela associada à questão {questao_mais_proxima.numero}")

    def extrair_questoes_com_paginas(self) -> List[Questao]:
        questoes: List[Questao] = []

        for i, texto in enumerate(self.texto_paginas):
            pagina_num = i + 1
            matches = self._questao_pattern.finditer(texto)
            if not matches:
                continue

            for match in matches:
                try:
                    groups = match.groups()
                    if len(groups) == 3:  # Formato antigo: full, num, texto
                        _full, num_str, texto_questao = groups
                    else:  # Novo formato: num, texto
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

                questao = Questao(numero=numero, enunciado=enunciado,
                                  alternativas=alternativas, page_num=pagina_num)
                questao.subject = self._define_nicho(numero)

                questoes.append(questao)

        # Após extrair todas as questões, associa tabelas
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

            # Ordenar questões por posição na página (assumindo que a ordem no PDF reflete a posição)
            questoes_pag = sorted(
                questoes_por_pagina[pagina_num], key=lambda q: q.numero)
            imgs_processadas = set()

            # Para cada imagem, encontre a questão mais próxima
            for img_index, img in enumerate(imagens, start=1):
                xref = img[0]
                # Retângulo da imagem na página
                bbox = pagina.get_image_bbox(img)
                if not bbox:
                    continue

                # Evita processar a mesma imagem mais de uma vez
                img_key = f"{xref}_{bbox}"
                if img_key in imgs_processadas:
                    continue
                imgs_processadas.add(img_key)

                # Extrai e salva a imagem
                base_im = self._doc.extract_image(xref)
                image_bytes = base_im["image"]
                image_ext = base_im.get("ext", "png")

                # Encontra a questão mais próxima (usando ordem do PDF como heurística)
                # Se há mais de uma questão na página, divide as imagens entre elas
                num_questoes = len(questoes_pag)
                if num_questoes > 0:
                    # Calcula o índice da questão baseado na posição vertical da imagem
                    pos_relativa = (bbox.y0 / pagina.rect.height)  # 0 a 1
                    idx_questao = min(
                        int(pos_relativa * num_questoes), num_questoes - 1)
                    questao = questoes_pag[idx_questao]

                    # Salva a imagem associada à questão
                    img_name = f"{self.prova_nome}_questao_{questao.numero:02d}_img_{len(questao.images)+1}.{image_ext}"
                    img_path = self.output_img_folder / img_name
                    img_path.write_bytes(image_bytes)
                    questao.images.append(str(img_path))
                    LOGGER.debug(
                        f"Imagem {img_name} associada à questão {questao.numero} (y={bbox.y0:.1f})")

                    # Não preencher descrição automática; deixar campo vazio
                    # para ser preenchido manualmente posteriormente.
                    # Usar campo único `image_description` (string) por questão.
                    try:
                        # não sobrescrever se já foi preenchido
                        if not getattr(questao, 'image_description', None):
                            questao.image_description = ""
                    except Exception:
                        # fallback seguro
                        questao.image_description = ""

    def salvar_questoes_json(self, questoes: List[Questao], output_json: Optional[str] = None) -> Path:
        output = Path(output_json) if output_json else Path(
            f"questoes_{self.prova_nome}.json")
        with output.open("w", encoding="utf-8") as f:
            json.dump([q.to_dict() for q in questoes],
                      f, indent=4, ensure_ascii=False)
        LOGGER.info("Questões salvas no arquivo %s", output)
        return output
