# Projeto Tema 3 — Fluxo Máximo em Transporte Urbano (Rio de Janeiro)

Pipeline reprodutível para:
- Baixar o GTFS do Rio de Janeiro (Data.Rio);
- Construir grafo direcionado com capacidades (BRT);
- Calcular fluxo máximo e corte mínimo em cenários OD;
- Avaliar robustez por remoção progressiva de nós críticos.

## Estrutura

```
grafos/
├── src/
│   ├── download_gtfs.py      # Baixa e extrai feed GTFS
│   ├── build_graph.py        # Constrói grafo e exporta GraphML
│   ├── maxflow_analysis.py   # Max-flow, min-cut, robustez e figuras
│   └── run_pipeline.py       # Executa fluxo completo
├── data/
│   ├── raw/                  # GTFS bruto (baixado automaticamente)
│   └── processed/            # Grafo, nós e arestas processados
├── outputs/
│   ├── tables/               # CSVs com resultados numéricos
│   └── figures/              # PNGs para o relatório
├── report/
│   ├── artigo_sbc.tex        # Artigo compilável no Overleaf (template SBC)
│   ├── artigo_completo.md    # Versão markdown do artigo
│   ├── slides_15min.md       # Estrutura dos slides
│   ├── roteiro_apresentacao.md # Roteiro oral detalhado
│   └── checklist_entrega.md  # Checklist alinhado ao PDF
├── requirements.txt
├── .gitignore
└── README.md
```

## Requisitos

- Python 3.11+

Instalacao:

```bash
pip install -r requirements.txt
```

## Execucao rapida (recorte BRT)

```bash
python src/run_pipeline.py --scope brt
```

## Outras opcoes de recorte

```bash
python src/run_pipeline.py --scope all
python src/run_pipeline.py --scope zone_norte_bus
```

## Saídas geradas

### Dados processados
- `data/processed/transport_graph.graphml` — grafo completo
- `data/processed/nodes.csv` — paradas com coordenadas
- `data/processed/edges.csv` — arestas com frequência e capacidade
- `data/processed/graph_summary.json` — estatísticas do grafo

### Tabelas de resultados
- `outputs/tables/maxflow_results.csv` — fluxo máximo por cenário
- `outputs/tables/mincut_edges.csv` — arestas de corte mínimo
- `outputs/tables/robustness_results.csv` — teste de robustez (3 nós)
- `outputs/tables/progressive_robustness.csv` — degradação progressiva (0–8 nós)
- `outputs/tables/centrality_top_nodes.csv` — top-15 nós por betweenness
- `outputs/tables/summary_results.csv` — tabela consolidada

### Figuras
- `outputs/figures/network_topology.png` — topologia geográfica com nós centrais
- `outputs/figures/capacity_distribution.png` — distribuição de capacidades
- `outputs/figures/mincut_bottleneck_map.png` — localização dos gargalos
- `outputs/figures/robustness_curve.png` — curva de degradação do fluxo

## Materiais de entrega

- `report/artigo_sbc.tex` — artigo LaTeX compilável (template SBC)
- `report/artigo_completo.md` — artigo em markdown (referência)
- `report/slides_15min.md` — estrutura dos 12 slides
- `report/roteiro_apresentacao.md` — roteiro oral cronometrado
- `report/checklist_entrega.md` — checklist por critério do PDF

## Observações metodológicas

- Capacidade de aresta = frequência de viagens no segmento × capacidade média do veículo (80 pass).
- Cenários OD gerados automaticamente (centralidade + distância + diversidade).
- Algoritmo: Edmonds-Karp (Ford-Fulkerson + BFS), complexidade $O(VE^2)$.
- Robustez: remoção progressiva por betweenness centrality.

## Resultados principais (recorte BRT)

- Rede: 341 nós, 516 arestas, 30 rotas
- Fluxo máximo: 160 a 480 (cenário-dependente)
- Gargalos: Tapebuias↔Salvador Allende e Santa Luzia→Penha I
- Robustez: 2 remoções de nós = 100% dos cenários desconectados
- Tempo por cenário: 3–5 ms
