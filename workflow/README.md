# Execução dos estudos de caso

O workflow usa um único `Snakefile` para todas as cidades e cenários. A cidade e seus cenários são definidos pelo arquivo YAML passado com `--configfile`.

Atualmente existem:

```text
workflow/config/curitiba.yaml
workflow/config/porto_alegre.yaml
```

Cada YAML reúne todos os cenários da respectiva cidade. Não é necessário criar um YAML separado para cada cenário.

## Cenários disponíveis

Curitiba:

```text
typical                       referência sem penalização
lst                           penalização associada à temperatura da superfície
lst_green_composite           LST composta com área verde (lê as duas camadas no mesmo ponto)
lst_demo_k05                  demonstrativo, k = 0,05/°C (sem respaldo empírico)
lst_green_composite_demo_k05  demonstrativo composto com área verde
```

Porto Alegre:

```text
typical          referência sem penalização
inundacao        penalização por inundação
movimento_massa  penalização por movimento de massa
combinado        inundação e movimento de massa
```

O cenário `typical` é sempre calculado como referência. Os demais cenários são comparados a ele.

## Preparar o ambiente

Execute os comandos a partir da raiz do repositório:

```bash
cd ~/Documentos/mestrado/ambx-framework
source .venv/bin/activate
snakemake --version
```

O arquivo `workflow/config/base.yaml` é uma configuração vazia usada internamente pelo `Snakefile`. O arquivo da cidade deve ser informado explicitamente com `--configfile`.

Antes de executar Curitiba com `lst_green_composite`, confirme que existe:

```text
data/processed/curitiba/area_verde_2019.tif
```

### Gerar o dado de área verde

O arquivo raster é produzido pela ETL a partir da camada de Área Verde 2019 disponibilizada pelo IPPUC. Quando um cenário que usa essa camada é executado, o próprio Snakemake chama essa ETL. Para gerar o arquivo manualmente, execute:

```bash
source .venv/bin/activate
python scripts/etl/download_area_verde_curitiba.py
```

O script baixa o ZIP original, extrai o Shapefile e salva o produto processado em:

```text
data/processed/curitiba/area_verde_2019.tif
```

Também é gerado um arquivo de metadados:

```text
data/processed/curitiba/area_verde_2019.json
```

O ZIP baixado e os arquivos extraídos ficam no cache local `scripts/etl/cache_area_verde/`. Esse cache pode ser reutilizado em execuções posteriores. Depois da geração, o cenário `lst_green_composite` pode ser executado normalmente.

> O verde só é aplicado em regra **composta**. Encadear duas regras simples
> (`lst` + modificador de verde) descontaria o custo também em pontos amenos,
> onde o calor não é um problema — por isso esse cenário não existe.

## Usar POIs de um extrato do OpenStreetMap

O workflow aceita um GeoParquet local de POIs quando o YAML da cidade informa \`poi_file\`. O arquivo precisa ter geometria, CRS, \`name\` e \`category\`, com as quatro categorias padrão do ambx. A regra de preparo consulta o Overpass para os POIs somente se esse campo estiver ausente. A malha e a rede continuam usando o fluxo habitual, que pode reutilizar o cache do OSMnx.

Para gerar os arquivos, baixe o [extrato Sul da Geofabrik](https://download.geofabrik.de/south-america/brazil/sul.html) e execute:

\`\`\`bash
uv pip install osmium
python scripts/etl/extract_osm_pois.py /caminho/sul-261208.osm.pbf data/processed/osm/261208 workflow/config/curitiba.yaml workflow/config/porto_alegre.yaml
\`\`\`

O extrator aplica o buffer de cada YAML, registra os identificadores OSM e grava a data do snapshot e os filtros em \`source.json\`. Use \`poi_file: data/processed/osm/261208/curitiba.parquet\` no YAML de Curitiba e o equivalente para Porto Alegre. Para preservar uma execução anterior, defina novos \`output_dir\` mantendo o nome da cidade como último componente, por exemplo \`results/osm-261208/curitiba\`.

## Verificar uma execução

Use `--dry-run` para verificar as regras sem gerar resultados:

```bash
snakemake -s workflow/Snakefile \
  --configfile workflow/config/curitiba.yaml \
  --cores 8 \
  --dry-run
```

Para Porto Alegre, substitua `curitiba.yaml` por `porto_alegre.yaml`.

## Executar todos os cenários de uma cidade

```bash
snakemake -s workflow/Snakefile \
  --configfile workflow/config/curitiba.yaml \
  --cores 8
```

Para Porto Alegre:

```bash
snakemake -s workflow/Snakefile \
  --configfile workflow/config/porto_alegre.yaml \
  --cores 8
```

O Snakemake calcula apenas os produtos ausentes ou desatualizados. Por isso, uma segunda execução normalmente é mais rápida.

## Executar apenas um cenário

É possível solicitar diretamente um produto final. Por exemplo, para o cenário combinado de Porto Alegre:

```bash
snakemake -s workflow/Snakefile \
  --configfile workflow/config/porto_alegre.yaml \
  --cores 8 \
  results/porto_alegre/matrices/matrix_combinado.parquet
```

O workflow executará automaticamente as etapas necessárias, incluindo a matriz típica usada como referência.

## Estrutura das configurações

O cenário típico não possui penalizações:

```yaml
scenarios:
  typical: {}
```

Cada cenário não típico pode declarar uma ou mais regras:

```yaml
scenarios:
  lst:
    penalties:
      - name: lst
        function: curitiba_lst
        input: data/raw/curitiba/LST_Anual_2026_220078_Mediana.tif
        input_type: raster
```

As funções específicas ficam em `workflow/rules/`. A ordem das regras no YAML é a ordem em que as penalizações são aplicadas.

## Produtos gerados

Os resultados são gravados no diretório definido por `output_dir` no YAML:

```text
results/<cidade>/
├── prepared/                         dados preparados e rede
├── matrices/matrix_typical.parquet   matriz de referência
├── matrices/matrix_<cenario>.parquet  matriz penalizada
├── indicators_<cenario>.json
├── comparison_<cenario>.parquet
├── figures/
│   ├── map_typical.png
│   └── comparison_<cenario>.png
└── analysis/
    ├── indicators/                   PTh, F15 e Gini de todos os cenários
    ├── regression_ids_delta/
    ├── correlation_ids_delta/
    ├── lisa_ids_delta/
    ├── delta_time_maps/
    └── access_loss_maps/
```

Os nomes `<cidade>` e `<cenario>` são substituídos pelos valores definidos no YAML.

### Conferir os números citados no texto

`analysis/indicators/indicators.csv` reúne PTh (média e mediana ponderadas
pela população), F15 e Gini de cada cenário e categoria, em uma linha por
combinação. É a fonte para as tabelas da dissertação:

```bash
column -s, -t results/curitiba/analysis/indicators/indicators.csv | less -S
```

O limiar do F15 e o `k` do PTh vêm de `indicators:` no YAML da cidade; sem
essas chaves valem `k: 3` e `threshold: 15.0`.

As demais análises em `analysis/` partem de `comparison_<cenario>.parquet`
e descrevem a variação entre cenários. `indicators/` parte das matrizes,
porque PTh, F15 e Gini descrevem o nível de acesso de cada cenário.

## Ver a DAG do workflow

Em texto:

```bash
snakemake -s workflow/Snakefile \
  --configfile workflow/config/porto_alegre.yaml \
  --cores 8 \
  --dag
```

Como imagem, com Graphviz instalado:

```bash
snakemake -s workflow/Snakefile \
  --configfile workflow/config/porto_alegre.yaml \
  --cores 8 \
  --dag | dot -Tpng > workflow/dag.png
```

## Retomar ou forçar uma execução

Após uma falha:

```bash
snakemake -s workflow/Snakefile \
  --configfile workflow/config/<config>.yaml \
  --cores 8 \
  --rerun-incomplete
```

Para forçar uma regra:

```bash
snakemake -s workflow/Snakefile \
  --configfile workflow/config/<config>.yaml \
  --cores 8 \
  --forcerun <regra>
```

Substitua `<config>` por `curitiba` ou `porto_alegre`.

## Limpeza e logs

O Snakemake não remove automaticamente arquivos antigos que deixaram de ser declarados. Se um cenário for removido ou renomeado, confira e remova manualmente os produtos antigos em `results/`.

Não remova `.snakemake/`: essa pasta contém o estado e os logs usados pelo workflow.

Os logs ficam em:

```text
.snakemake/log/
```
