# Próximos passos da dissertação

Checklist único para a revisão antes da banca. Os caminhos de seções são relativos a `docs/latex/dissertation/sections/`. A redação segue as [diretrizes](diretrizes-redacao.md) e as [decisões do projeto](decisoes.md).

## Resultados, mapas e interpretação

- [ ] **Padronizar indicadores (5.1–5.3).** Apresentar PTh, F15 e G por categoria de serviço e cenário, com tabelas comparáveis para as duas cidades. Usar os resultados do workflow: a tabela de Porto Alegre no ZIP repete Curitiba, a de `thermal_demo` tem valores provisórios e os dois cenários típicos usam o mesmo rótulo. Definir a agregação de cada indicador antes de incluir médias. Para cenários com interdição, explicitar a base de células comparadas e manter perda de acesso separada do aumento de tempo.
- [ ] **Melhorar mapas (5.1).** Regenerar a figura térmica com melhor resolução e testar ampliações onde o padrão é difícil de ler. Mostrar a camada vegetal usada no modelo junto ao mapa da redução do atraso, com recorte comparável. Reescrever as afirmações sobre calor, distância e vegetação conforme o que os mapas sustentarem. Traduzir títulos em português nos scripts geradores.
- [ ] **Rever correlação e regressão (5.4–5.5 e discussão).** Distinguir magnitude de Spearman de significância estatística. Relatar o R² ajustado e limitar a interpretação dos coeficientes à capacidade explicativa dos modelos. Decidir se vale testar densidade populacional como controle.
- [ ] **Decidir material complementar.** Avaliar mapa ou histograma dos eixos do SDI e se os painéis LISA dos cenários demonstrativos entram no apêndice.

## Método, dados e reprodutibilidade

- [ ] **Detalhar a metodologia (3).** Indicar os insumos, fontes possíveis, pré-processamento e algoritmos, com remissão às subseções. Informar onde o ambx está disponível e quais versões, dados, configurações e comandos permitem reproduzir os dois estudos.
- [ ] **Desenhar o mecanismo (3.2).** Mostrar aresta, amostragem raster e vetorial, valor amostrado, função de penalização, composição de camadas e agregação na aresta. Identificar e citar o algoritmo de menor custo usado nas execuções.
- [ ] **Documentar fontes (4).** Criar uma seção própria para origem, versão ou data e papel dos insumos. Conferir as referências do OSM, Landsat 8/9 (`ST_TRAD`), inventário vegetal do IPPUC, SGB/CPRM (já há citação do zoneamento), GeoPOA e Censo 2022. Incluir a referência metodológica de Moran bivariado na análise socioeconômica.
- [ ] **Explicitar o SDI (4).** Descrever fórmula e campos censitários de cada eixo, transformações, inversão da renda, normalização por município, pesos iguais e interpolação após o cálculo no setor. Explicar como o analfabetismo dos responsáveis pelos domicílios representa a dimensão educacional e quais são os limites dessa proxy.
- [ ] **Revisar aplicabilidade (3.3).** Discutir o desenho com a orientação e avaliar, se houver tempo, um cenário que exerça a combinação raster + vetor.
- [ ] **Completar limitações (6).** Discutir granularidade temporal (dias e horários), a direção esperada do viés da calibração térmica em adultos jovens saudáveis e a escolha de um único evento no cenário de deslizamento.

## Redação e acabamento

- [ ] **Resumo e introdução.** Rever `travel network` no resumo. Conferir 70%, 1% e 62% contra `BRAND2021102764`. Decidir como explicitar a contribuição para a discussão de equidade e destacar a modelagem e composição dos efeitos ambientais como contribuição própria. Evidenciar o caráter computacional ao longo do texto.
- [ ] **Notação e comentários (2, 4 e 5).** Integrar o índice de categoria ao PTh e retirar `\ric{$i$}?`. Distinguir o número de POIs do coeficiente térmico, por exemplo usando `k` e `\beta_T`. Retirar a anotação oculta sobre a tabela de trabalhos relacionados, que já está explicada no texto.

O histórico da rodada antiga fica em [comentarios-orientador.md](comentarios-orientador.md). A troca para *Applicability* e a apresentação de resultados observados já estão atendidas. A rodada atual veio de `MatheusIzidoroDissertacao.zip`.

## Ajustes de implementação a avaliar depois da revisão

- Alinhar nomes de cenários no YAML e Snakefile aos do texto e reprocessar.
- Permitir POIs de fontes GIS independentes para tratar diferenças de cobertura.
- Rever os nomes `comparison_basis` e `_shared` na exportação de indicadores.

## Dívida técnica (adiada — fazer por último)

- `except Exception` em `access_loss_maps.py`, `delta_time_maps.py`, `lisa_ids_delta.py` e `ambx_stage.py` (5 ocorrências, `BLE001`): captura ampla demais, pode engolir falhas de projeção.
- `lisa_ids_delta.py:74`: variável `fig` desempacotada e não usada (`RUF059`).
- 7 avisos `I001` (imports desordenados) em `scripts/analysis/` e `workflow/scripts/ambx_stage.py`: `ruff check --fix` resolve.
- Nenhum teste cobre os 5 scripts de análise adicionados ao workflow.

## Implementação (pausada)

- Definir `run_config`/metadados de cada execução.
- Registrar proveniência do raster LST (produto, sensor, data, resolução).
- Auditar riscos técnicos de `avaliacao-execucao-qualificacao.md` §5: `comparison` não conta pares perdidos; `routing.py` sem guard `__main__`; aresta colinear à borda em `_segment_factors`.

