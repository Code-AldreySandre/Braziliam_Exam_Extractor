"""Heurísticas simples para detectar e converter expressões matemáticas inline
em LaTeX legível por LLMs.

Nota: isso é um protótipo conservador — não substitui OCR matemático (MathPix,
Im2LaTeX). Serve para extrair e normalizar trechos de texto com símbolos
matemáticos já presentes no texto (unicode/math words) em uma forma LaTeX
que LLMs entendem melhor.
"""
import re
from typing import List, Tuple


MATH_KEYWORDS = [
    "sen", "sin", "cos", "tg", "tan", "ln", "log", "sqrt", "frac",
]


def _normalize_unicode_operators(s: str) -> str:
    s = s.replace("−", "-")
    s = s.replace("×", "\\times ")
    s = s.replace("·", "\\cdot ")
    s = s.replace("÷", "\\div ")
    return s


def _convert_sqrt(s: str) -> str:
    # Replace occurrences like √3 or √(x+1) or sqrt(x) -> \sqrt{...}
    s = re.sub(r"√\s*\(([^)]+)\)", r"\\sqrt{\1}", s)
    s = re.sub(r"√\s*([0-9a-zA-Zα-ωΑ-Ω]+)", r"\\sqrt{\1}", s)
    s = re.sub(r"sqrt\s*\(([^)]+)\)", r"\\sqrt{\1}", s, flags=re.IGNORECASE)
    return s


def _convert_trig_and_funcs(s: str) -> str:
    # sen (pt-br) -> \sin, tg -> \tan, etc.
    s = re.sub(r"\bsen\b", r"\\sin", s, flags=re.IGNORECASE)
    s = re.sub(r"\btg\b", r"\\tan", s, flags=re.IGNORECASE)
    s = re.sub(r"\bln\b", r"\\ln", s, flags=re.IGNORECASE)
    s = re.sub(r"\bsqrt\b", r"\\sqrt", s, flags=re.IGNORECASE)
    return s


def _convert_bracketed_vectors(s: str) -> str:
    # Converte colunas/vetores escritos com quebras de linha dentro de [...] em pmatrix
    def repl(match: re.Match) -> str:
        inner = match.group(1).strip()
        # Linhas podem estar separadas por quebras de linha ou por espaços; normaliza
        rows = [r.strip() for r in re.split(r"\n+", inner) if r.strip()]
        rows_latex = " \\\\ ".join(rows)
        return "\\begin{pmatrix}" + rows_latex + "\\end{pmatrix}"

    return re.sub(r"\[([^\]]*\n[^\]]*)\]", repl, s)


def detect_math_spans(text: str) -> List[str]:
    """Detecta trechos de texto que provavelmente contêm expressões matemáticas.

    Estratégia simples:
    - divide o texto em linhas/parágrafos e seleciona linhas que contenham símbolos
      matemáticos (digits + operadores ou palavras como 'sen', 'sqrt', 'ℝ', etc.).
    - retorna as linhas encontradas, sem muita transformação.
    """
    if not text:
        return []

    math_spans = []
    # caracteres que tipicamente indicam expressão matemática
    math_chars = set("0123456789=+-*/^√×÷<>%°.,()[]{}|ℝ→∞∑∫√πθλΔΣ")
    lines = re.split(r"\n+", text)

    for line in lines:
        if any(ch in line for ch in math_chars):
            math_spans.append(line.strip())
            continue

        # procura por palavras-chave matemáticas
        for kw in MATH_KEYWORDS:
            if re.search(rf"\b{kw}\b", line, flags=re.IGNORECASE):
                math_spans.append(line.strip())
                break

    return math_spans


def convert_to_latex(span: str) -> str:
    """Aplica transformações conservadoras para produzir LaTeX legível por LLMs.

    Esta função não tenta resolver álgebra — apenas normaliza operadores,
    converte funções conhecidas e transforma vetores/matrizes simples em pmatrix.
    """
    if not span:
        return ""

    s = span
    s = _normalize_unicode_operators(s)
    s = _convert_bracketed_vectors(s)
    s = _convert_sqrt(s)
    s = _convert_trig_and_funcs(s)

    # Remove espaços duplos
    s = re.sub(r"\s{2,}", " ", s)
    # Substituições rápidas para formatação LaTeX mínima
    s = s.replace("^", "^{")
    # Se inserimos um ^, fechamos no final da expressão (heurística conservadora)
    if "^{" in s and "}" not in s:
        s = s + "}"

    return s.strip()


def extract_math_from_text(text: str) -> Tuple[List[str], List[str]]:
    """Detecta trechos matemáticos e retorna (latex_list, symbols_list).

    - latex_list: lista de expressões convertidas para LaTeX (strings)
    - symbols_list: lista de símbolos unicode detectados (curto)
    """
    spans = detect_math_spans(text)
    latex_list = []
    symbols = set()

    for span in spans:
        latex = convert_to_latex(span)
        if latex:
            latex_list.append(latex)

        # coleta símbolos únicos simples
        for ch in span:
            if ch in "±√×÷∈∉→°∞∑∫πθλΔΣ":
                symbols.add(ch)

    return latex_list, sorted(symbols)
