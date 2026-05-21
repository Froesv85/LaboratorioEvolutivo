# Laboratório Evolutivo — Algoritmos Evolutivos em Jogo

**Seminário de Inteligência Artificial**
Universidade Católica de Santa Catarina — Unidade Jaraguá do Sul

**Professora:** Vanessa de Oliveira Gil
**Alunos:** Jeziel Nogueira e Vinícius Froes

---

## Sobre o projeto

O Laboratório Evolutivo é uma aplicação web educativa que transforma três algoritmos clássicos de otimização bioinspirada em desafios jogáveis com placar e histórico persistente. O objetivo é tornar tangíveis os conceitos de IA que normalmente ficam restritos ao papel ou ao pseudocódigo.

Cada modo apresenta um problema diferente, resolvido por um algoritmo diferente, com parâmetros que o jogador pode ajustar para entender como cada variável afeta o resultado.

---

## Modos disponíveis

| Modo | Algoritmo | Problema | Status |
|------|-----------|----------|--------|
| 01 · Problema da Mochila | Algoritmo Genético (AG) | Mochila 0-1 NP-difícil | ✅ Jogável |
| 02 · Charles Darwin | Seleção Natural | Evolução de linhagens em biomas | 🔧 Protótipo |
| 03 · Colônia de Formigas | Ant Colony Optimization (ACO) | Caixeiro-Viajante (TSP) | ✅ Jogável |
| 04 · Bando de Pássaros | Particle Swarm Optimization (PSO) | Maximização em mapa térmico | ✅ Jogável |

---

## Como executar

```bash
pip install -r requirements.txt
python app.py
```

Abra `http://127.0.0.1:5000` no navegador.

No Windows, o script PowerShell sobe o servidor e abre o browser automaticamente:

```powershell
.\start.ps1
```

---

## Estrutura do projeto

```
Jogo_Mochila_AG/
├── app.py                  # Rotas Flask e endpoint /api/run
├── jogo/
│   ├── constants.py        # Itens, nós, térmicas e parâmetros padrão
│   ├── solvers.py          # GeneticKnapsack, AntColonyOptimizer, BirdFlockOptimizer
│   └── db.py               # Persistência SQLite (GameDatabase)
├── templates/
│   ├── index.html          # Tela inicial com seletor de modos e guia educativo
│   ├── mochila.html        # Modo AG
│   ├── formigas.html       # Modo ACO
│   └── passaros.html       # Modo PSO
├── static/
│   ├── app.js              # Lógica de UI, canvas e integração com /api/run
│   └── style.css           # Tema visual com variantes por modo
└── assets/                 # Imagens de capa e ícones de cada modo
```

---

## Modo 01 — Problema da Mochila (Algoritmo Genético)

### O problema

Dado um conjunto de **30 itens** com peso e valor conhecidos, escolha o subconjunto que **maximize o valor total** sem ultrapassar a capacidade de **35 unidades de peso**. Cada item é incluído (1) ou excluído (0), formando um vetor binário — o *cromossomo*.

Com 30 itens existem 2³⁰ ≈ 1 bilhão de combinações possíveis. Busca exaustiva é inviável; o AG encontra boas soluções em milissegundos.

**Bônus:** preencher exatamente os 35 de peso concede +250 pontos ao score final.

### O algoritmo

O Algoritmo Genético simula a evolução biológica darwiniana em cinco operações:

```
1. Inicialização  →  cria N cromossomos binários aleatórios
2. Avaliação      →  f(x) = Σ valor(i)·xᵢ  (0 se peso exceder 35)
3. Seleção        →  escolhe pais para reprodução
4. Cruzamento     →  combina dois pais num ponto aleatório
5. Mutação        →  inverte bits com probabilidade p
   └─ Elitismo    →  preserva o melhor cromossomo da geração
```

**Função de fitness:**

```
f(x) = Σ valor(i) · xᵢ   |   sujeito a Σ peso(i) · xᵢ ≤ 35
```

Soluções que violam a restrição de peso recebem fitness = 0 (penalidade total).

### Parâmetros e como ajustá-los

| Parâmetro | Faixa | Padrão | Efeito |
|-----------|-------|--------|--------|
| **População** | 2 – 500 | 30 | Número de cromossomos por geração. Mais indivíduos = maior diversidade, mas execução mais lenta. |
| **Gerações** | 1 – 1000 | 60 | Ciclos evolutivos. Mais gerações = solução melhor, mas score menor (penaliza custo). |
| **Taxa de Mutação** | 0 – 0.50 | 0.08 | Probabilidade de inverter cada gene. Muito baixa → estagnação; muito alta → busca aleatória. |
| **Seleção** | Roleta / Torneio / Ranking | Roleta | Estratégia de escolha dos pais para reprodução. |

**Estratégias de seleção:**

- **Roleta:** probabilidade proporcional ao fitness. Mantém diversidade, mas soluções fracas ainda competem.
- **Torneio:** compara k=3 indivíduos aleatórios e seleciona o vencedor. Pressão seletiva moderada e robusta.
- **Ranking:** ordena a população e sorteia por posição. Alta pressão, convergência mais rápida.

**Recomendação:** comece com Pop=50, Gerações=60, Mutação=0.08, Seleção=Torneio para obter bom score.

### Fórmula do score

```
score = (fitness × 1000 + bônus) / (1 + custo/120 + tempo_ms/1500)
```

O score penaliza o uso excessivo de iterações e tempo de CPU — incentivando soluções eficientes.

---

## Modo 03 — Colônia de Formigas (ACO)

### O problema

Encontre o **ciclo hamiltoniano de menor distância** que visita os 8 nós da colônia exatamente uma vez e retorna ao ponto de partida (Formigueiro). Este é o clássico Problema do Caixeiro-Viajante (TSP).

```
Nós: Formigueiro · Folhas · Sementes · Frutas · Água · Poeira Doce · Galhos · Refúgio
```

Com 8 nós existem 7!/2 = 2.520 rotas únicas. O ACO encontra rotas muito próximas da ótima em poucos ciclos.

**Fitness:** `10.000 / distância_total` — rotas mais curtas geram fitness maior.

### O algoritmo

Inspirado no comportamento real de colônias de formigas que reforçam trilhas via feromônio:

```
1. Inicialização  →  trilhas de feromônio τᵢⱼ = 1.0 em todas as arestas
2. Construção     →  cada formiga escolhe o próximo nó por P(i→j)
3. Avaliação      →  distância total de cada rota completa
4. Depósito       →  τᵢⱼ += Q / distância  (formigas com rota menor depositam mais)
5. Evaporação     →  τᵢⱼ ← τᵢⱼ · (1 − ρ)  (trilhas antigas enfraquecem)
```

**Regra de transição probabilística:**

```
P(i→j) = τᵅᵢⱼ · ηᵝᵢⱼ / Σₖ τᵅᵢₖ · ηᵝᵢₖ

onde:  τᵢⱼ = feromônio na aresta (i→j)
       ηᵢⱼ = 1/distância  (heurística de visibilidade)
       α   = peso do feromônio
       β   = peso da heurística
```

### Parâmetros e como ajustá-los

| Parâmetro | Faixa | Padrão | Efeito |
|-----------|-------|--------|--------|
| **Formigas (Pop.)** | 2 – 500 | 30 | Agentes por ciclo. Mais formigas = mais caminhos explorados em paralelo. |
| **Iterações** | 1 – 1000 | 60 | Ciclos de reforço. Mais iterações = trilhas mais definidas e melhores rotas. |
| **Evaporação (ρ)** | 0.20 – 0.95 | 0.42 | Taxa de degradação do feromônio. Alta → explora mais; baixa → reforça rotas já conhecidas. |
| **Feromônio (Q)** | 0.5 – 4 | 2.1 | Quantidade depositada por rota boa. Controla a força de atração das trilhas curtas. |
| **Seleção** | Roleta / Torneio / Ranking | Roleta | Ajusta os pesos α e β da regra de transição. |

**Estratégias de seleção (ajuste de α e β):**

- **Roleta:** α=1.0, β=3.0 — balanceia feromônio e distância.
- **Torneio:** α=1.25, β=3.5 — valoriza mais a heurística de distância.
- **Ranking:** α=1.4, β=4.0 — maximiza explotação das melhores trilhas.

**Recomendação:** Evaporação=0.42, Feromônio=2.1, Pop=30, Iterações=60, Seleção=Roleta.

---

## Modo 04 — Bando de Pássaros (PSO)

### O problema

Encontre a posição (x, y) no espaço contínuo [0, 50] × [0, 50] que **maximiza a altitude total**, definida pela soma de 5 correntes térmicas modeladas como gaussianas 2D:

```
altitude(x, y) = Σᵢ hᵢ · exp(−‖(x,y) − (xᵢ,yᵢ)‖² / 2σᵢ²)
```

**Correntes térmicas disponíveis:**

| Nome | Posição | Altitude máx. | Espalhamento (σ) |
|------|---------|---------------|-----------------|
| Pico do Trovão | (12, 38) | 100 m | 8.0 |
| Vale Alto | (42, 42) | 90 m | 9.0 |
| Corrente Dourada | (35, 15) | 85 m | 7.0 |
| Nuvem Quente | (25, 28) | 80 m | 10.0 |
| Crista Sul | (8, 10) | 70 m | 6.0 |

### O algoritmo

Cada pássaro é uma **partícula** com posição e velocidade no espaço 2D. O enxame converge para a melhor corrente térmica combinando memória individual (pbest) e conhecimento coletivo (gbest):

```
1. Inicialização  →  N pássaros com posição e velocidade aleatórias
2. Avaliação      →  altitude(x, y) pela soma de gaussianas
3. pbest          →  cada pássaro registra sua melhor posição pessoal
4. gbest          →  posição de maior altitude encontrada pelo enxame
5. Atualização    →  velocidade e posição atualizadas a cada iteração
```

**Equação de atualização de velocidade:**

```
v(t+1) = w · v(t)  +  c₁ · r₁ · (pbest − x)  +  c₂ · r₂ · (gbest − x)

onde:  w  = coeficiente de inércia  (mantém direção atual)
       c₁ = coeficiente cognitivo   (atração para melhor posição própria)
       c₂ = coeficiente social      (atração para melhor posição global)
       r₁, r₂ = números aleatórios ∈ [0, 1]
```

Os coeficientes c₁ e c₂ são derivados automaticamente do parâmetro **Instinto Coletivo** (s):

```
c₁ = 2.05 × (1 − s)   →  componente individual (pbest)
c₂ = 2.05 × s         →  componente social (gbest)
```

### Parâmetros e como ajustá-los

| Parâmetro | Faixa | Padrão | Efeito |
|-----------|-------|--------|--------|
| **Bando (Pop.)** | 5 – 150 | 30 | Número de pássaros. Mais pássaros cobrem mais área do mapa em paralelo. |
| **Iterações** | 1 – 500 | 60 | Atualizações de velocidade e posição. O bando converge gradualmente. |
| **Instinto Coletivo (c₂)** | 0 – 1 | 0.70 | Controla o peso do gbest versus pbest. Alto → bando converge junto; baixo → cada pássaro explora por conta. |
| **Mutação de Voo** | 0 – 0.50 | 0.15 | Probabilidade de perturbação gaussiana na velocidade. Ajuda a escapar de ótimos locais. |
| **Estratégia** | Roleta / Torneio / Ranking | Roleta | Ajusta o coeficiente de inércia w. |

**Estratégias PSO (ajuste de inércia w):**

- **Roleta:** w=0.72 — inércia padrão, comportamento equilibrado.
- **Torneio:** w=0.80, c₂ reduzido em 15% — mais exploração individual.
- **Ranking:** w=0.65, c₂ aumentado em 10% — convergência mais rápida para o gbest.

**Recomendação:** Bando=30, Iterações=60, Instinto Coletivo=0.70, Mutação=0.15, Estratégia=Roleta.

---

## Sistema de pontuação

Todos os modos compartilham a mesma fórmula de score, que penaliza o custo computacional:

```
score = (fitness × 1000) / (1 + custo_computacional/120 + tempo_ms/1500)
```

| Modo | fitness | custo_computacional |
|------|---------|---------------------|
| Mochila (AG) | valor total dos itens escolhidos | gerações × população × nº itens |
| Formigas (ACO) | 10.000 / distância da melhor rota | iterações × formigas × nº nós |
| Pássaros (PSO) | altitude da melhor posição (inteiro) | iterações × bando × nº térmicas |

O score incentiva o jogador a encontrar soluções de alta qualidade **com o menor gasto de recursos possível** — refletindo a eficiência computacional como critério de jogo.

---

## Conceitos fundamentais

### Exploração vs. Explotação

O trade-off central de qualquer meta-heurística:

- **Exploração** (*exploration*): buscar regiões desconhecidas do espaço de soluções. Garante diversidade e evita estagnação em ótimos locais.
- **Explotação** (*exploitation*): refinar soluções já conhecidas e boas. Garante convergência para regiões de alta qualidade.

Parâmetros que aumentam exploração: taxa de mutação alta (AG), evaporação alta (ACO), instinto coletivo baixo + mutação de voo alta (PSO).

### Ótimo local vs. ótimo global

Um **ótimo local** é uma solução melhor que todas as suas vizinhas imediatas, mas não a melhor possível globalmente. Algoritmos gulosos ficam presos em ótimos locais; algoritmos evolutivos escapam deles via aleatoriedade controlada (mutação, perturbação).

### Elitismo

Preservar o melhor indivíduo de cada geração garante que a qualidade da solução nunca regride. Implementado em todos os três algoritmos deste projeto.

### Convergência prematura

Quando toda a população se torna muito semelhante cedo demais, o algoritmo perde capacidade de explorar novas regiões. É combatida por mutação (AG), evaporação de feromônio (ACO) e mutação de voo (PSO).

---

## Tecnologias utilizadas

| Camada | Tecnologia |
|--------|------------|
| Backend | Python 3.12 · Flask 3.x |
| Algoritmos | Biblioteca própria (`jogo/solvers.py`) — sem dependências externas de IA |
| Persistência | SQLite via módulo `sqlite3` nativo |
| Frontend | HTML5 · CSS3 · JavaScript puro (sem frameworks) |
| Visualização | Canvas 2D API (gráfico de convergência, mapa de formigas, mapa térmico) |

Os três algoritmos foram implementados **do zero** em Python puro, sem uso de bibliotecas de otimização prontas, para fins didáticos.

---

## Referências

- Holland, J. H. (1975). *Adaptation in Natural and Artificial Systems*. MIT Press.
- Dorigo, M., & Stützle, T. (2004). *Ant Colony Optimization*. MIT Press.
- Kennedy, J., & Eberhart, R. (1995). Particle swarm optimization. *Proceedings of ICNN'95*, vol. 4, pp. 1942–1948.
- Russell, S., & Norvig, P. (2020). *Artificial Intelligence: A Modern Approach* (4ª ed.). Pearson.
