# Roteiro Oral Detalhado (máx. 15 min)

---

## Bloco 1 — Contexto e Objetivo (0:00–1:30)

**Membro A:**

"Nosso trabalho aborda o Tema 3: aplicação de fluxo máximo em redes de transporte urbano. Escolhemos modelar a rede BRT do Rio de Janeiro — que funciona como espinha dorsal da mobilidade entre regiões periféricas e centrais."

"O objetivo é responder: quais segmentos limitam a capacidade de transporte entre zonas da rede? E o quanto a rede é resistente à falha de pontos críticos?"

---

## Bloco 2 — Fundamentação Teórica (1:30–3:30)

**Membro A:**

"O problema é modelado como uma rede de fluxo: um grafo direcionado onde cada aresta tem uma capacidade. Um fluxo factível respeita duas propriedades — não exceder a capacidade e conservar o fluxo em cada nó interno."

"O resultado central é o Teorema Max-Flow Min-Cut, de Ford e Fulkerson: o valor máximo de fluxo de s a t é igual à capacidade do corte mínimo. Isso significa que o algoritmo nos diz exatamente qual é o gargalo."

"Usamos Edmonds-Karp, que garante complexidade O(V·E²). Para nossa rede com 341 nós e 516 arestas, isso dá menos de 100 milhões de operações — executa em milissegundos."

---

## Bloco 3 — Dados e Modelagem (3:30–6:00)

**Membro A:**

"Nossos dados vêm do GTFS oficial do Rio, publicado pela prefeitura no Data.Rio. Filtramos as rotas BRT pelo código route_type 702 e extraímos 30 rotas ativas."

"Modelamos as paradas como nós e os segmentos consecutivos de cada viagem como arestas dirigidas. A capacidade de cada aresta é a frequência de viagens naquele trecho multiplicada por 80 — a capacidade média de um articulado do BRT."

"O resultado é um grafo com 341 nós e 516 arestas. Aqui vocês veem a topologia geográfica da rede [mostrar network_topology.png], com os nós mais centrais destacados em vermelho."

---

## Bloco 4 — Resultados de Fluxo Máximo (6:00–8:30)

**Membro B:**

"Executamos 5 cenários origem-destino, selecionados automaticamente entre nós de alta centralidade e distância geográfica relevante."

"Os valores de fluxo máximo variaram de 160 a 480 unidades de capacidade. Em todos os casos, o corte mínimo coincidiu com o fluxo máximo — exatamente como prevê o teorema. O tempo de execução ficou entre 3 e 5 milissegundos por cenário."

[Mostrar tabela dos 5 cenários]

---

## Bloco 5 — Gargalos (8:30–10:30)

**Membro B:**

"A análise de corte mínimo revelou dois gargalos distintos:"

"O primeiro é o segmento Tapebuias–Salvador Allende, que aparece nos cenários 1, 2 e 4. Ele funciona como uma ponte entre a sub-rede oeste e a sub-rede leste do BRT. Toda comunicação entre essas zonas passa por esse trecho."

"O segundo gargalo é Santa Luzia–Penha I, com capacidade de apenas 160, limitando o corredor norte."

[Mostrar mincut_bottleneck_map.png]

"Isso tem implicação direta: se esse trecho satura ou falha, toda a capacidade entre oeste e leste cai para zero."

---

## Bloco 6 — Robustez (10:30–12:30)

**Membro B:**

"Para medir robustez, removemos nós progressivamente, ordenados por betweenness centrality — que mede o quanto um nó é intermediário nos caminhos da rede."

"Com apenas 1 remoção, 2 dos 5 cenários já ficam desconectados. Com 2 remoções, todos os cenários caem para fluxo zero."

[Mostrar robustness_curve.png]

"Isso demonstra que a rede BRT tem vulnerabilidade estrutural extrema: depende de pouquíssimos nós de articulação."

---

## Bloco 7 — Discussão e Conclusão (12:30–14:30)

**Membro B:**

"Apesar de ter 30 rotas e 341 paradas, a topologia do BRT concentra toda a comunicação em pontos específicos. O teorema max-flow min-cut traduz isso de forma precisa."

"Do ponto de vista prático, sugerimos: criar linhas alternativas que contornem Tapebuias–Salvador Allende, reforçar frequência nos trechos de corte mínimo, e ter plano de contingência para os nós de alta betweenness."

"As limitações são: usamos proxy de capacidade sem demanda real, e o modelo é estático. Como trabalho futuro, sugerimos incorporar dados por faixa horária e calibrar com observações de ocupação."

"Concluindo: o fluxo máximo é uma ferramenta eficaz para diagnosticar gargalos em transporte urbano. Nosso pipeline é reprodutível e extensível a outros recortes. Obrigado!"

---

## Bloco 8 — Perguntas (14:30–15:00+)

### Perguntas prováveis e respostas preparadas:

**P: "Por que usar capacidade 80?"**
R: É a capacidade média de um articulado BRT. Funciona como proxy consistente para comparar cenários. O modelo aceita recalibração trivial.

**P: "Por que só BRT e não toda a rede?"**
R: BRT reduz complexidade para um grafo interpretável, mantém aderência ao tema e permite conclusões claras no prazo disponível.

**P: "O resultado muda se usar outra métrica de capacidade?"**
R: O valor absoluto do fluxo muda, mas a localização dos gargalos (corte mínimo) tende a ser estável porque depende da topologia.

**P: "Como garantir que o algoritmo está correto?"**
R: Usamos a implementação validada do networkx (Edmonds-Karp) e confirmamos max-flow = min-cut em todos os cenários, como prevê o teorema.

**P: "O que acontece se adicionar mais rotas?"**
R: Provavelmente os gargalos mudam porque novas rotas podem criar caminhos alternativos. Isso seria um cenário de extensão interessante.
