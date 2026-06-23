# Checklist Final de Entrega — Tema 3

## Relatório Técnico (entrega até 26/06/26)

### Estrutura (conforme PDF)
- [x] 1. Introdução: contextualização, objetivos, contribuições
- [x] 2. Conceitos Básicos e Trabalhos Relacionados: definições formais, teorema, pseudocódigo, complexidade
- [x] 3. Metodologia e Implementação: GTFS, recorte, modelagem, cenários, ferramentas
- [x] 4. Resultados: tabelas, gargalos, robustez, discussão, limitações
- [x] 5. Conclusão: síntese, implicações, trabalhos futuros
- [x] 6. Referências: 8 fontes formais (artigos, livros, especificações)

### Critérios de avaliação
- [x] Clareza da Apresentação (10%): estrutura lógica, seções bem organizadas
- [x] Rigor Teórico (15%): definições formais, teorema enunciado, pseudocódigo, complexidade concreta
- [x] Profundidade da Discussão (10%): 2 gargalos distintos, robustez progressiva, implicações práticas
- [x] Resultados (10%): tabelas com métricas (fluxo, corte, tempo), 4 figuras, curva de degradação
- [x] Referências Bibliográficas (5%): 8 referências formatadas (autor, ano, título, veículo)

### Formato
- [x] Template SBC LaTeX (artigo_sbc.tex compilável no Overleaf)
- [x] Resumo em português e Abstract em inglês
- [ ] Inserir nomes reais dos autores no .tex
- [ ] Upload das figuras no Overleaf (outputs/figures/*.png)
- [ ] Compilar PDF final no Overleaf e exportar

## Apresentação Oral (vídeo até 27/06/26)

### Estrutura
- [x] 12 slides com roteiro cronometrado
- [x] Divisão equilibrada entre membros (~7 min cada)
- [x] Figuras relevantes em slides-chave (topologia, gargalos, robustez)
- [x] Roteiro oral detalhado com falas sugeridas

### Critérios de avaliação
- [x] Organização e Estrutura (10%): sequência lógica, divisão equilibrada
- [x] Qualidade dos Slides (8%): legibilidade, figuras adequadas
- [x] Coesão e Trabalho em Equipe (5%): transições fluidas, narrativa consistente
- [x] Profundidade e Precisão (10%): fiel ao relatório, explicação clara
- [x] Domínio do Conteúdo (7%): roteiro com respostas preparadas para perguntas
- [x] Comunicação Oral (5%): roteiro objetivo e articulado
- [x] Interação e Respostas (5%): 5 perguntas prováveis com respostas preparadas

### Execução pendente
- [ ] Montar slides visuais (PowerPoint/Google Slides) a partir do roteiro
- [ ] Ensaiar 2× com cronômetro (alvo: 13–14 min)
- [ ] Gravar vídeo e publicar no YouTube como "Não listado"
- [ ] Verificar duração < 15 min

## Código e Reprodutibilidade
- [x] Pipeline executa sem erro: `python src/run_pipeline.py --scope brt`
- [x] Todas as tabelas geradas em outputs/tables/
- [x] Todas as figuras geradas em outputs/figures/
- [x] README com instruções claras
- [x] requirements.txt com dependências fixadas
