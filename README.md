# Extrator de Provas

Este projeto tem como objetivo automatizar a extração de questões e imagens de provas (POSCOMP, ENADE, ENEM), a partir de arquivos PDF. A ferramenta organiza o conteúdo de forma estruturada, facilitando o reaproveitamento para fins educacionais e análise.

## Funcionalidades

- Leitura de arquivos PDF de diferentes provas (POSCOMP, ENADE, ENEM)
- Extração automática das questões com suas respectivas alternativas
- Detecção e associação de imagens às questões correspondentes
- Classificação das questões por área (quando aplicável):
  - Matemática (POSCOMP)
  - Fundamentos da Computação (POSCOMP)
  - Tecnologia da Computação (POSCOMP)
- Geração de arquivos JSON organizados por exame e ano

### Ajustes e melhorias

O projeto ainda está em desenvolvimento e as próximas atualizações serão voltadas para as seguintes tarefas:

- [ ] Implementação do regex para as provas do ENEM

## Tecnologias Utilizadas

- Python 3
- Bibliotecas:
  - PyMuPDF (fitz) – leitura e análise de PDFs
  - re – uso de expressões regulares para identificação de padrões
  - pathlib, json – manipulação de arquivos e dados estruturados

## Estrutura do Projeto

```
.
├── provas/                    # PDFs das provas (entrada)
│   ├── poscomp/
│   │   └── 2022/
│   │       └── caderno_2022.pdf
│   ├── enade/
│   │   └── 2021/
│   │       └── caderno_2021.pdf
│   └── enem/
│       └── 2023/
│           └── caderno_2023.pdf
├── output/                    # Saída organizada por exame/ano
│   ├── poscomp/
│   │   └── 2022/
│   │       ├── imgs/         # Imagens extraídas
│   │       └── questoes.json # Questões em formato JSON
│   └── enade/
│       └── 2021/
│           ├── imgs/
│           └── questoes.json
└── poscomp/                  # Código fonte
    ├── exames/              # Implementação por tipo de prova
    │   ├── poscomp.py
    │   ├── enade.py
    │   └── enem.py
    └── extrator/            # Core do extrator
        ├── base.py         # Classe base de extração
        ├── cli.py         # Interface de linha de comando
        ├── config.py      # Configurações (caminhos, etc)
        ├── io.py         # Utilitários de I/O
        └── models.py     # Modelos de dados

```

## Como executar o projeto

### 1. Clone o repositório

```bash
git clone https://github.com/Code-AldreySandre/Extrator_de_Prova_Poscomp.git
cd Extrator_de_Prova_Poscomp
```

### 2. (Opcional) Crie e ative um ambiente virtual

```bash
python -m venv .venv
source .venv/bin/activate  # No Linux/macOS
.venv\Scripts\activate     # No Windows
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Organize os PDFs

Coloque os PDFs das provas na estrutura correta:
```bash
mkdir -p provas/{poscomp,enade,enem}/2023
# Exemplo: copie o PDF da POSCOMP 2023 para:
cp caderno_2023.pdf provas/poscomp/2023/caderno_2023.pdf
```

### 5. Execute a extração

#### Extrair uma prova específica:
```bash
# Exemplo para POSCOMP 2023
python extrator_poscomp.py --exam poscomp --prova 2023

# Exemplo para ENADE 2021 com log detalhado
python extrator_poscomp.py --exam enade --prova 2021 --verbose

# Exemplo especificando pasta de imagens personalizada
python extrator_poscomp.py --exam enem --prova 2023 --out-imgs ./minhas_imagens
```

#### Extrair todas as provas disponíveis:
```bash
# Extrair todas as provas de todos os exames
python extrator_poscomp.py extract-all --verbose

# Extrair todas as provas de um exame específico
python extrator_poscomp.py extract-all --exam poscomp --verbose

# Continuar processamento mesmo se uma prova falhar
python extrator_poscomp.py extract-all --continue-on-error --verbose
```

#### Listar provas disponíveis:
```bash
# Listar todas as provas
python extrator_poscomp.py list

# Listar provas de um exame específico
python extrator_poscomp.py list --exam enade
```

## Configuração

As configurações do projeto estão centralizadas em `poscomp/extrator/config.py`:

- `OUTPUT_DIR`: Pasta raiz onde serão salvos os JSONs e imagens (padrão: "./output")
- `PROVAS_DIR`: Pasta onde devem estar os PDFs das provas (padrão: "./provas")
- `JSON_PREFIX`: Prefixo dos arquivos JSON (padrão: "questoes")

Para alterar os caminhos padrão, edite as constantes em `config.py`:

```python
# Diretórios base
BASE_DIR = Path(__file__).parent.parent.parent
PROVAS_DIR = BASE_DIR / "provas"
OUTPUT_DIR = BASE_DIR / "output"  # Pasta onde serão salvos os JSONs
IMAGES_DIR = BASE_DIR / "output/imgs"  # Pasta onde serão salvas as imagens
```

## Estrutura de Saída

O extrator organiza os arquivos por exame e ano:

1. **JSONs**: `output/{exam}/{prova}/questoes_{prova}.json`
   - Exemplo: `output/enade/2021/questoes_2021.json`

2. **Imagens**: `output/{exam}/{prova}/imgs/`
   - Exemplo: `output/poscomp/2023/imgs/questao_1_img_1.png`

## Contribuindo

1. Faça um fork do projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## Licença

Este projeto está licenciado sob a MIT License - veja o arquivo [LICENSE](LICENSE) para detalhes.
python_extractor.py
```
## Agradecimentos
Este projeto foi inspirado em iniciativas similares de extração de provas educacionais. Em especial:

- [ENEM_PDF_PARSER](https://github.com/caue-paiva/ENEM_PDF_PARSER) – Projeto de Caue Paiva para extração de questões do ENEM.
  
- Agradeço também ao [Laboratório de Inteligência de Dados (LID) da UFPA](https://ufpa.br/orgaos/laboratorio-de-inteligencia-de-dados/) pela oportunidade de crescimento acadêmico e incentivo à pesquisa aplicada em Ciência da Computação.