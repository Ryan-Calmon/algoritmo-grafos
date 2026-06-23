# Slides — Apresentação Oral (máx. 15 min)

---

## Slide 1 — Título (30 s)
- **Tema 3:** Aplicação de Fluxo Máximo em Redes de Transporte Urbano
- Recorte: Rede BRT do Rio de Janeiro
- Nomes dos autores e disciplina

---

## Slide 2 — Motivação e Objetivos (1 min)
- BRT como espinha dorsal do transporte no Rio
- Problema: onde estão os gargalos de capacidade?
- Objetivos: modelar rede, calcular fluxo máximo, avaliar robustez
- Figura sugerida: mapa esquemático dos corredores BRT

---

## Slide 3 — Fundamentação Teórica (2 min)
- Definição de rede de fluxo $(G, c, s, t)$
- Fluxo factível: restrição de capacidade + conservação
- **Teorema Max-Flow Min-Cut:** $\max |f| = \min c(S,T)$
- Algoritmo Edmonds-Karp: Ford-Fulkerson + BFS → $O(VE^2)$
- Figura sugerida: diagrama de rede residual (exemplo didático)

---

## Slide 4 — Dados e Recorte (1 min)
- GTFS oficial do Data.Rio (CC BY 4.0, atualização mensal)
- Tabelas usadas: routes, trips, stop_times, stops
- Recorte: `route_type = 702` (BRT)
- 30 rotas selecionadas

---

## Slide 5 — Modelagem em Grafo (1.5 min)
- Nós = 341 paradas
- Arestas = 516 segmentos dirigidos (paradas consecutivas por viagem)
- Capacidade: $c(e) = \text{freq}(e) \times 80$ pass/viagem
- Figura: **network_topology.png** (rede completa com nós centrais destacados)

---

## Slide 6 — Pipeline de Implementação (1 min)
- Python 3.12 + pandas + networkx + matplotlib
- Fluxo: download → construção do grafo → max-flow → robustez
- Reprodutível: `python src/run_pipeline.py --scope brt`

---

## Slide 7 — Resultados: Fluxo Máximo (2 min)
- 5 cenários OD com nós diversos
- Fluxo máximo: 160, 320 e 480
- max-flow = min-cut em todos (consistência teórica)
- Tempo: 3–5 ms por cenário
- Tabela com os 5 cenários (origem, destino, fluxo)

---

## Slide 8 — Resultados: Gargalos (2 min)
- 2 segmentos-gargalo identificados:
  - **G1:** Tapebuias ↔ Salvador Allende (cap. 320/480) — ponte oeste↔leste
  - **G2:** Santa Luzia → Penha I (cap. 160) — corredor norte
- Figura: **mincut_bottleneck_map.png**
- Interpretação: ponto único de passagem obrigatória limita fluxo global

---

## Slide 9 — Resultados: Robustez (1.5 min)
- Remoção progressiva de nós por betweenness centrality
- 1 remoção → 2 cenários desconectados
- **2 remoções → 100% desconectados (fluxo = 0)**
- Figura: **robustness_curve.png** (curva de degradação)
- Conclusão: vulnerabilidade estrutural extrema

---

## Slide 10 — Discussão e Implicações (1 min)
- Rede extensa (30 rotas) mas com topologia frágil
- Sugestões práticas:
  - Linhas alternativas contornando Tapebuias–Salvador Allende
  - Reforço de frequência nos trechos críticos
  - Plano de contingência para nós de alta betweenness

---

## Slide 11 — Limitações e Trabalhos Futuros (1 min)
- Capacidade por proxy (sem demanda real)
- Modelo estático (sem variação horária)
- Futuro: calibração com dados de ocupação, análise temporal, recortes maiores

---

## Slide 12 — Conclusão (30 s)
- Fluxo máximo aplicável e eficaz para diagnosticar gargalos
- 2 remoções = colapso total → necessidade de redundância
- Pipeline reprodutível e extensível
- Obrigado! Perguntas?

---

## Controle de tempo
| Bloco | Slides | Duração alvo |
|-------|--------|--------------|
| Abertura + motivação | 1–2 | 1:30 |
| Teoria | 3 | 2:00 |
| Dados + modelagem | 4–5 | 2:30 |
| Implementação | 6 | 1:00 |
| Resultados | 7–9 | 5:30 |
| Discussão + conclusão | 10–12 | 2:30 |
| **Total** | | **15:00** |

## Divisão entre membros (sugestão)
- **Membro A:** Slides 1–6 (contexto, teoria, dados, implementação) → ~7 min
- **Membro B:** Slides 7–12 (resultados, discussão, conclusão) → ~8 min
