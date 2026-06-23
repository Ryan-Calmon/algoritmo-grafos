# Aplicação de Fluxo Máximo em Redes de Transporte Urbano: Modelagem e Análise da Rede BRT do Rio de Janeiro

## 1. Introdução

A mobilidade urbana em grandes metrópoles brasileiras depende de redes de transporte público com alta capacidade e resiliência a falhas operacionais. No Rio de Janeiro, o sistema BRT (Bus Rapid Transit), composto pelos corredores TransCarioca, TransOeste, TransOlímpica e TransBrasil, opera como espinha dorsal da integração entre regiões periféricas e polos de alta demanda, transportando centenas de milhares de passageiros diariamente.

A identificação de gargalos de capacidade e pontos de vulnerabilidade estrutural nessas redes é fundamental para o planejamento urbano e a gestão de contingências. Nesse contexto, a teoria de grafos oferece ferramentas analíticas precisas: o problema de fluxo máximo permite quantificar a capacidade de transporte entre pares origem-destino, enquanto o teorema do corte mínimo localiza exatamente os segmentos que limitam essa capacidade.

Este trabalho tem como objetivos:

1. Modelar a rede BRT do Rio de Janeiro como um grafo direcionado com capacidades, a partir de dados oficiais GTFS;
2. Calcular o fluxo máximo para cenários origem-destino representativos utilizando o algoritmo de Edmonds-Karp;
3. Identificar gargalos estruturais via corte mínimo;
4. Avaliar a robustez da rede sob remoção progressiva de nós críticos.

As contribuições principais são: um pipeline reprodutível de análise, a identificação de dois segmentos-gargalo distintos na rede e a demonstração quantitativa da alta vulnerabilidade estrutural do sistema.

## 2. Conceitos Básicos, Definições e Trabalhos Relacionados

### 2.1 Definições Formais

**Definição 1 (Rede de Fluxo).** Uma rede de fluxo é uma tupla $(G, c, s, t)$, onde $G = (V, E)$ é um grafo direcionado, $c: E \to \mathbb{R}_{\geq 0}$ é a função de capacidade, $s \in V$ é a fonte e $t \in V$ é o sumidouro.

**Definição 2 (Fluxo Factível).** Um fluxo factível em $(G, c, s, t)$ é uma função $f: E \to \mathbb{R}_{\geq 0}$ satisfazendo:

- **Restrição de capacidade:** $0 \leq f(u,v) \leq c(u,v)$, para toda aresta $(u,v) \in E$.
- **Conservação de fluxo:** $\displaystyle\sum_{(u,v) \in E} f(u,v) = \sum_{(v,w) \in E} f(v,w)$, para todo $v \in V \setminus \{s,t\}$.

O **valor do fluxo** é definido como:

$$|f| = \sum_{(s,v) \in E} f(s,v) - \sum_{(v,s) \in E} f(v,s).$$

**Definição 3 (Corte $s$-$t$).** Um corte $s$-$t$ é uma partição $(S, T)$ de $V$ com $s \in S$ e $t \in T$. A capacidade do corte é $c(S,T) = \sum_{u \in S, v \in T, (u,v) \in E} c(u,v)$.

**Teorema 1 (Max-Flow Min-Cut, Ford e Fulkerson, 1956).** Em qualquer rede de fluxo, o valor máximo de um fluxo de $s$ a $t$ é igual à capacidade mínima de um corte $s$-$t$:

$$\max_{f} |f| = \min_{(S,T)} c(S,T).$$

### 2.2 Algoritmo de Edmonds-Karp

O algoritmo de Edmonds-Karp (1972) é uma implementação do método de Ford-Fulkerson que utiliza BFS (busca em largura) para encontrar caminhos aumentantes na rede residual, garantindo terminação em tempo polinomial.

**Pseudocódigo:**

```
EDMONDS-KARP(G, c, s, t):
    f(u,v) ← 0 para toda aresta (u,v)
    enquanto existir caminho P de s a t no grafo residual G_f (encontrado por BFS):
        δ ← min{c_f(u,v) : (u,v) ∈ P}    // capacidade residual mínima no caminho
        para cada aresta (u,v) em P:
            f(u,v) ← f(u,v) + δ
            f(v,u) ← f(v,u) - δ
    retorne f
```

**Complexidade:** $O(V \cdot E^2)$. Para a rede estudada com $|V| = 341$ e $|E| = 516$, o limite superior teórico é $O(341 \times 516^2) \approx 9{,}08 \times 10^7$ operações, viabilizando execução em milissegundos.

### 2.3 Trabalhos Relacionados

Santos et al. (2024) aplicaram o algoritmo de Ford-Fulkerson para otimização de tráfego urbano, demonstrando que a modelagem por fluxo máximo permite identificar vias congestionadas e propor redistribuição de rotas. O presente trabalho estende essa abordagem ao utilizar dados reais de transporte público (GTFS) e incorporar análise de robustez por remoção de nós.

Na literatura de redes complexas aplicadas ao transporte, destaca-se o uso de métricas de centralidade (betweenness, degree) para identificar pontos de articulação cuja falha compromete a conectividade global da rede (Derrible e Kennedy, 2010).

## 3. Metodologia e Implementação

### 3.1 Fonte de Dados

Utilizou-se o feed GTFS (General Transit Feed Specification) do Rio de Janeiro, disponibilizado pela Prefeitura no portal Data.Rio sob licença CC BY 4.0, atualizado mensalmente pela Secretaria Municipal de Transportes. O feed contém informações de rotas, viagens, paradas e horários dos serviços de ônibus e BRT.

### 3.2 Recorte e Pré-processamento

O recorte adotado foi o sistema BRT, identificado pelo campo `route_type = 702` (código GTFS estendido para Bus Rapid Transit). O pré-processamento consistiu em:

1. Leitura das tabelas `routes.txt`, `trips.txt`, `stop_times.txt` e `stops.txt`;
2. Filtragem das viagens pertencentes a rotas BRT;
3. Ordenação dos pontos de parada por `stop_sequence` dentro de cada viagem;
4. Criação de arestas dirigidas entre paradas consecutivas;
5. Agregação por par $(parada\_origem, parada\_destino)$ para cálculo da frequência.

### 3.3 Modelagem em Grafo

A rede foi modelada como digrafo $G = (V, E)$ onde:

- **Nós ($V$):** paradas do sistema BRT (341 nós).
- **Arestas ($E$):** segmentos dirigidos entre paradas consecutivas em viagens (516 arestas).
- **Capacidade:** definida como proxy de oferta:

$$c(e) = f_{viagens}(e) \times C_{veículo}$$

onde $f_{viagens}(e)$ é a frequência de viagens que percorrem o segmento $e$ e $C_{veículo} = 80$ passageiros/viagem (capacidade média adotada para veículos articulados do BRT).

### 3.4 Seleção de Cenários Origem-Destino

Os cenários foram selecionados automaticamente segundo critérios de:
- alta centralidade combinada (grau + betweenness) dos nós;
- distância geográfica mínima de 5 km entre origem e destino;
- existência de caminho dirigido;
- diversidade: cada nó aparece no máximo 2 vezes, pares reversos e plataformas duplicadas são excluídos.

### 3.5 Métricas Computadas

1. Valor do fluxo máximo por cenário;
2. Valor e composição do corte mínimo (arestas saturadas);
3. Número de arestas ativas no fluxo;
4. Tempo de execução do algoritmo;
5. Degradação progressiva do fluxo sob remoção incremental de nós por betweenness.

### 3.6 Implementação

A implementação foi realizada em Python 3.12, utilizando:
- `pandas` para manipulação tabular do GTFS;
- `networkx` para construção do grafo e algoritmos de fluxo (Edmonds-Karp);
- `matplotlib` para visualizações.

O código está organizado como pipeline reprodutível: `download_gtfs.py` → `build_graph.py` → `maxflow_analysis.py`, executáveis por comando único (`python src/run_pipeline.py --scope brt`).

## 4. Resultados

### 4.1 Estatísticas da Rede

| Métrica | Valor |
|---------|-------|
| Nós (paradas) | 341 |
| Arestas (segmentos) | 516 |
| Rotas BRT selecionadas | 30 |
| Capacidade veicular adotada | 80 pass/viagem |

### 4.2 Fluxo Máximo por Cenário

| Cenário | Origem | Destino | Fluxo Máximo | Tempo (ms) |
|---------|--------|---------|--------------|------------|
| 1 | Terminal Aroldo Melodia | Santa Veridiana | 320 | 4.76 |
| 2 | Terminal Aroldo Melodia | Terminal Pingo d'Água | 320 | 3.12 |
| 3 | Santa Veridiana | Fiocruz | 480 | 4.00 |
| 4 | Fiocruz | Terminal Pingo d'Água | 320 | 3.23 |
| 5 | Santa Luzia | Magarça | 160 | 3.93 |

Em todos os cenários, o valor do corte mínimo coincide com o fluxo máximo, confirmando consistência com o Teorema 1 (max-flow = min-cut).

### 4.3 Gargalos Identificados (Corte Mínimo)

A análise de corte mínimo revelou dois segmentos-gargalo distintos:

| Gargalo | Segmento | Capacidade | Cenários afetados |
|---------|----------|------------|-------------------|
| G1 | Tapebuias → Salvador Allende | 320 | 1, 2, 4 |
| G1' | Salvador Allende → Tapebuias | 480 | 3 |
| G2 | Santa Luzia → Penha I | 160 | 5 |

O segmento Tapebuias–Salvador Allende funciona como ponte entre as sub-redes oeste e leste do BRT, constituindo ponto único de passagem obrigatória. Sua saturação limita o fluxo máximo entre quaisquer origens a oeste e destinos a leste (e vice-versa). O segmento Santa Luzia–Penha I apresenta capacidade ainda menor (160), limitando conexões no corredor norte.

### 4.4 Robustez e Degradação Progressiva

O teste de robustez por remoção incremental de nós (ordenados por betweenness centrality) revelou:

| Nós removidos | Cenários desconectados | Cenários ativos |
|---------------|------------------------|-----------------|
| 0 | 0 | 5 |
| 1 | 2 | 3 |
| 2 | 5 | 0 |

**Resultado principal:** com a remoção de apenas 2 nós de alta intermediação, todos os 5 cenários OD ficam desconectados (fluxo = 0). Isso demonstra vulnerabilidade estrutural extrema: a rede BRT depende criticamente de poucos nós de articulação.

Os nós mais centrais identificados (betweenness > 0.25) foram:
1. Terminal Aroldo Melodia (betweenness = 0.370, grau = 9)
2. Salvador Allende (betweenness = 0.337, grau = 9)
3. Madureira - Manaceia (betweenness = 0.289, grau = 4)

### 4.5 Discussão

Os resultados evidenciam que a rede BRT do Rio, apesar de extensa (30 rotas, 341 paradas), possui topologia com pontos de estrangulamento severos. O teorema max-flow min-cut traduz esse problema de planejamento em termos precisos: a capacidade total de transporte entre zonas não é determinada pela soma das capacidades individuais, mas pelo segmento mais restritivo no caminho.

Do ponto de vista prático, os gargalos identificados sugerem:
- Necessidade de linhas alternativas que contornem o segmento Tapebuias–Salvador Allende;
- Reforço da frequência ou capacidade veicular nos trechos de corte mínimo;
- Planejamento de contingência específico para os nós de maior betweenness.

### 4.6 Limitações

1. A capacidade por aresta foi estimada por proxy (frequência × capacidade média), sem dados de lotação real ou demanda observada;
2. O modelo é estático: não captura variações por faixa horária nem condições operacionais em tempo real;
3. A seleção automática de cenários OD, embora diversificada, pode não contemplar todos os pares de interesse operacional.

## 5. Conclusão

Este trabalho demonstrou a aplicabilidade do problema de fluxo máximo para análise de redes de transporte público urbano. Utilizando dados oficiais GTFS e o algoritmo de Edmonds-Karp, foi possível:

- Quantificar limites de capacidade entre pares origem-destino (fluxo de 160 a 480);
- Localizar gargalos estruturais via corte mínimo (segmentos Tapebuias–Salvador Allende e Santa Luzia–Penha I);
- Demonstrar que a remoção de apenas 2 nós críticos colapsa completamente a conectividade da rede.

Esses resultados fornecem evidências quantitativas para apoio ao planejamento urbano e reforçam a necessidade de redundância operacional em sistemas de transporte que dependem de poucos nós de articulação.

Como trabalhos futuros, recomenda-se: (i) incorporar dados por faixa horária para análise de variação temporal da capacidade; (ii) calibrar a função de capacidade com dados observados de demanda e ocupação; (iii) aplicar a metodologia a recortes maiores da rede de transporte.

## 6. Referências

[1] SANTOS, L. P. *et al.* Otimização do tráfego urbano utilizando o algoritmo de Ford-Fulkerson: uma abordagem para reduzir congestionamentos em cidades. *Revista Interdisciplinar de Pesquisa em Engenharia* (RIPE/UnB), v. 10, n. 4, 2024.

[2] GOOGLE DEVELOPERS. GTFS Schedule Reference. Disponível em: https://gtfs.org/schedule/reference/. Acesso em: jun. 2026.

[3] CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. *Introduction to Algorithms*. 4. ed. Cambridge: MIT Press, 2022. Cap. 24-26.

[4] AHUJA, R. K.; MAGNANTI, T. L.; ORLIN, J. B. *Network Flows: Theory, Algorithms, and Applications*. Englewood Cliffs: Prentice Hall, 1993.

[5] FORD, L. R.; FULKERSON, D. R. Maximal flow through a network. *Canadian Journal of Mathematics*, v. 8, p. 399–404, 1956.

[6] EDMONDS, J.; KARP, R. M. Theoretical improvements in algorithmic efficiency for network flow problems. *Journal of the ACM*, v. 19, n. 2, p. 248–264, 1972.

[7] DERRIBLE, S.; KENNEDY, C. The complexity and robustness of metro networks. *Physica A: Statistical Mechanics and its Applications*, v. 389, n. 17, p. 3678–3691, 2010.

[8] PREFEITURA DA CIDADE DO RIO DE JANEIRO. GTFS do Rio de Janeiro. Data.Rio. Disponível em: https://www.data.rio/datasets/8ffe62ad3b2f42e49814bf941654ea6c/. Acesso em: jun. 2026.
