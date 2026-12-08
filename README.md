# ambx — Ambient Access

**Framework para avaliação da acessibilidade urbana de curta distância sob perturbações ambientais.**

> Dissertação de Mestrado — Análise multifatorial da acessibilidade a pontos de interesse urbanos, considerando tempos de acesso, morfologia, eventos climáticos atípicos e fatores socioeconômicos.

---

## Visão Geral

O **ambx** (*Ambient Access*) é um framework em Python que modela e analisa como perturbações ambientais e climáticas (inundações, chuvas intensas, escorregamentos) afetam a acessibilidade urbana — e como esses impactos se distribuem desigualmente entre diferentes perfis socioeconômicos da população.

A abordagem metodológica consiste em comparar quantitativamente dois cenários da rede de deslocamento:

1. **Cenário Típico** — condições normais de mobilidade, onde o custo de cada aresta é apenas o comprimento do trecho.
2. **Cenário Condicionado** — a rede tem seus custos penalizados por camadas ambientais (rasters de temperatura, polígonos de alagamento, etc.), simulando a degradação da mobilidade.

A diferença entre os indicadores de acessibilidade nos dois cenários revela **onde**, **quanto** e **para quem** a acessibilidade é perdida.

---

## Estrutura do Projeto

```
dissertacao/
├── app/
│   └── prototype.py            # Protótipo interativo (Streamlit)
├── scripts/
│   └── ambx/                   # Biblioteca principal
│       ├── __init__.py          # Versão 0.1.0
│       ├── grid.py              # Geração de malha territorial
│       ├── utils.py             # Utilitários geoespaciais (CRS UTM)
│       ├── demographics.py      # Dados censitários e interpolação areal
│       ├── network.py           # Grafo viário e snapping
│       ├── pois.py              # Coleta de Pontos de Interesse
│       ├── environment.py       # Camadas ambientais (raster / vetorial)
│       ├── penalties.py         # Penalização ambiental de arestas
│       ├── routing.py           # Roteamento A* com paralelismo
│       └── indicators.py        # Indicadores PTh, Gini e F15
│   └── etl/
│       ├── download_censo_2022.py
│       └── download_area_verde_curitiba.py
├── notebooks/
│   ├── ambx_tests_porto_alegre.ipynb  # Testes e experimentos (POA)
│   ├── analysis/                       # Análises socioespaciais da dissertação
│   └── qualifying/
│       ├── generate_simulated_flood_areas..ipynb
│       └── generate_simulated_scenarios.ipynb
├── data/
│   ├── raw/
│       ├── curitiba/            # Insumos brutos de Curitiba
│       └── porto_alegre/        # Insumos brutos de Porto Alegre
│   └── processed/
│       ├── censo_2022/           # Censo consolidado em GeoParquet
│       └── curitiba/             # Camadas derivadas e convertidas
├── cache/                      # Cache de requisições OSM (JSON)
├── docs/
│   ├── latex/
│   │   ├── dissertation/       # Dissertação (LaTeX)
│   │   └── qualifying/         # Documento de qualificação (LaTeX)
│   └── project/                # Decisões, avaliação e próximos passos
│       ├── main.tex
│       ├── main.pdf
│       ├── refs.bib
│       ├── figs/
│       ├── files/
│       ├── sections/
│       │   ├── 1.introduction.tex
│       │   ├── 2.fundamentals.tex
│       │   ├── 3.methodology.tex
│       │   ├── 4.planning.tex
│       │   ├── 5.results.tex
│       │   └── apendices.tex
│       └── sections_old/
├── requirements.txt
└── README.md
```

---

## Organização dos dados

- `data/raw/`: arquivos originais ou recebidos diretamente das fontes;
- `data/processed/`: produtos derivados pelos ETLs, consolidados ou convertidos;
- `results/`: matrizes, indicadores, comparações e figuras do workflow;
- `scripts/etl/cache_*`: caches locais usados para reconstruir produtos processados.

## Fluxo Metodológico

```mermaid
flowchart LR
    A[1. Modelagem Territorial] --> B[2. Cenários e Perturbações]
    B --> C[3. Análise Comparativa]
    C --> D[4. Análise de Desigualdade]

    A1[Malha de Análise] --> A
    A2[POIs] --> A
    A3[Rede Viária] --> A
    A4[Condicionantes Ambientais] --> A
    A5[Dados Socioeconômicos] --> A

    B1[Cenário Típico] --> B
    B2[Cenário Condicionado] --> B

    C1["ΔPT_h (perda de acesso)"] --> C
    C2[Mapas de Impacto] --> C
    C3[Testes Estatísticos] --> C

    D1[Regressão Linear] --> D
    D2[Agrupamento Socio-espacial] --> D
```

### Etapas

1. **Modelagem Territorial** — O espaço urbano é representado como um sistema discreto com: malha de análise (hexagonal ou quadrada), rede viária como grafo, pontos de interesse categorizados e dados socioeconômicos compatibilizados.
2. **Cenários e Perturbações** — Aplicação de funções de penalização ambiental sobre os custos das arestas. Cálculo de indicadores (PTh, Índice G, F15) para ambos os cenários.
3. **Análise Comparativa** — Quantificação das perdas de acessibilidade (Δ absoluto e relativo), mapeamento espacial dos impactos e validação estatística.
4. **Análise de Desigualdade** — Cruzamento das perdas com dados de renda, escolaridade e densidade populacional via regressão e agrupamento socio-espacial.

### Indicadores

| Indicador | Descrição |
|-----------|-----------|
| **PTh** (*Proximity Time*) | Tempo médio para alcançar os *k* POIs mais próximos de cada categoria, por célula da malha |
| **Índice G** | Coeficiente de Gini da distribuição de acessibilidade entre territórios ou grupos |
| **F15** | Fração da população residente em zonas onde PTh ≤ 15 minutos |

---

## Instalação

```bash
# Clone o repositório
git clone https://github.com/izidoromth/dissertacao.git
cd dissertacao

# Crie e ative o ambiente virtual
python -m venv .venv
source .venv/bin/activate

# Instale as dependências
pip install -r requirements.txt
```

Para instalar a biblioteca `ambx` em modo editável e poder usar `import ambx`
sem configurar `PYTHONPATH`:

```bash
python -m pip install -e .
```

### Dependências principais

- Python ≥ 3.10
- [osmnx](https://github.com/gboeing/osmnx) — acesso ao OpenStreetMap
- [geopandas](https://geopandas.org/) — manipulação de dados geoespaciais
- [shapely](https://shapely.readthedocs.io/) — operações geométricas
- [networkx](https://networkx.org/) — grafos e algoritmos de caminho mínimo
- [pandas](https://pandas.org/) — manipulação de dados tabulares
- [numpy](https://numpy.org/) — computação numérica
- [streamlit](https://streamlit.io/) — protótipo interativo
- [folium](https://python-visualization.github.io/folium/) — mapas interativos Leaflet
- [scikit-learn](https://scikit-learn.org/) — aprendizado de máquina
- [scipy](https://scipy.org/) — computação científica

> **Fora do escopo:** os módulos `comparison` e `inequality` deixaram de fazer parte
> da biblioteca `ambx`. A lib entrega os blocos para **cálculo de tempos típicos e
> condicionados** (`indicators`, `penalties`, `routing`), e as análises comparativa e
> de desigualdade socioeconômica ficam a cargo do usuário, que pode implementá-las
> com as ferramentas de sua preferência.

---

## Uso

### Protótipo Interativo (Streamlit)

```bash
streamlit run app/prototype.py
```

O protótipo oferece duas visões:

1. **Preparação de Dados** — vizualização da malha territorial, rede viária, POIs e snapping.
2. **Tempos Médios (A\*)** — cálculo da matriz origem-destino com A* paralelizado e mapa de calor por tempo de acesso.

### Como biblioteca Python

```python
from ambx.grid import generate_grid, GridFormat
from ambx.pois import get_pois

# Gerar malha hexagonal de 500m para uma cidade
grid = generate_grid("Curitiba, Parana, Brazil",
                     grid_format=GridFormat.HEXAGON,
                     cell_size=500)

# Coletar pontos de interesse
pois = get_pois("Curitiba, Parana, Brazil", buffer=2000)
```

---

## Status da Implementação — `ambx`

| Módulo | Status | Descrição |
|--------|:------:|-----------|
| `grid` | ✅ | Geração de malha territorial (hexagonal e quadrada), recorte por contorno administrativo, reprojeção UTM→WGS84 |
| `utils` | ✅ | Determinação do CRS UTM adequado à localização |
| `network` | ✅ | Construção do grafo viário a partir do OSM, projeção para CRS métrico, vinculação (snapping) dos centróides da malha à rede |
| `pois` | ✅ | Coleta e categorização de Pontos de Interesse do OSM (saúde, educação, transporte, alimentação), com buffer para conurbações |
| `routing` | ✅ | Roteamento A* com heurística euclidiana admissível, paralelismo via `multiprocessing.Pool`, matriz origem-destino |
| `environment` | ✅ | Carregamento de camadas ambientais vetoriais (Shapefile, GeoJSON, GeoPackage) e raster (GeoTIFF) com recorte espacial, reamostragem e reprojeção. Container ``EnvironmentLayers`` unificado. Funções: ``load_vector``, ``load_vector_from_gdf``, ``load_raster``, ``build_environment`` |
| `demographics` | ✅ | Carga de setores censitários (GeoParquet), filtro por município, interpolação areal (`area_weighted` / `density_weighted`) de variáveis do Censo 2022 para a malha regular. Funções: ``load_tracts``, ``filter_by_area``, ``interpolate_to_grid`` |
| `penalties` | ✅ | Funções de penalização ambiental sobre arestas: `PenaltyRule`, `apply_vector_penalty`, `apply_raster_penalty`, `compose_penalties`. Suporte a raster, vetorial, interdição total e composição cumulativa de múltiplas camadas |
| `indicators` | ✅ | Cálculo dos indicadores PTh, Índice G (Gini) e F15 para cada cenário. Funções: `compute_pth`, `compute_pth_wide`, `compute_gini`, `compute_f15`, `compute_all_indicators` |
| ~~`comparison`~~ | ➖ | ~~Análise comparativa entre cenário típico e condicionado~~ — **fora do escopo** |
| ~~`inequality`~~ | ➖ | ~~Análise de desigualdade socioeconômica~~ — **fora do escopo** |

**Progresso:** 9 / 9 módulos concluídos (100% — os módulos `comparison` e `inequality` saíram do escopo da lib)

### Escopo da biblioteca

A `ambx` é responsável por **modelar a rede e calcular os tempos de acesso típicos e condicionados**
(malha, POIs, rede, roteamento, penalidades e indicadores). A análise **comparativa** entre cenários
(Δ absoluto/relativo, testes estatísticos, mapas de impacto) e a análise de **desigualdade socioeconômica**
(regressão, agrupamento socioespacial) deixaram de fazer parte do escopo da lib: por serem análises
fortemente dependentes da pergunta de pesquisa e do desenho experimental de cada estudo, são deixadas
**para o usuário**, que pode implementá-las com as ferramentas de sua preferência a partir dos blocos
fornecidos pela lib (ex.: `compute_all_indicators` para obter `PTh`/`Gini`/`F15` de cada cenário e,
então, comparar ou cruzar com dados socioeconômicos).

> **Fora do escopo:** as análises `comparison` e `inequality` não serão implementadas como
> módulos da lib. Elas demandam decisões metodológicas específicas de cada estudo (testes
> estatísticos, modelagem de regressão, agrupamentos) que não fazem parte do núcleo da
> `ambx`. A lib já entrega os blocos para calcular **tempos típicos e condicionados**
> (`routing` + `penalties` + `indicators`); a partir desses resultados (ex.: `PTh`, `Índice G`
> e `F15` para cada cenário), cada usuário conduz as análises comparativa e de desigualdade
> com as ferramentas de sua preferência (`statsmodels`, `esda`/PySAL, `scikit-learn`, etc.).

---

## Referências

- Bruno, M. et al. (2024). *The 15-minute city for all? – Measuring individual and temporal variations in walking accessibility*. Journal of Transport Geography.
- Hansen, W. G. (1959). *How accessibility shapes land use*. Journal of the American Institute of Planners.
- Geurs, K. T. & van Wee, B. (2004). *Accessibility evaluation of land-use and transport strategies*. Journal of Transport Geography.
- Cook, S. et al. (2022). *More than walking and cycling: What is 'active travel'?* Transport Policy.
- Lista completa em [`docs/latex/dissertation/refs.bib`](docs/latex/dissertation/refs.bib).

---

## Licença

A biblioteca ambx (`scripts/ambx/`) é licenciada sob a [GNU Affero General Public License, versão 3](LICENSE) (`AGPL-3.0-only`). Esta licença se aplica ao código da biblioteca.
