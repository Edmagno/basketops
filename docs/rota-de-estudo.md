---
tags:
  - basketops
  - pesquisa-operacional
  - rota-de-estudo
criado: 2026-12-24
---

# Rota de estudo — Pesquisa Operacional para o BasketOps

> Objetivo: compreender teoricamente o que o BasketOps utiliza para decidir **o que comprar, onde, quando e em que quantidade**, minimizando custo total (produtos + frete + deslocamento + desperdício + falta) respeitando validade, estoque, consumo e orçamento.
>
> Modelo central do projeto: **programação inteira mista (MIP)**, resolvida com solver gratuito (OR-Tools CP-SAT ou PuLP/CBC).

## 1. Modelagem matemática — a base de tudo

A habilidade de traduzir o problema real para matemática. É aqui que mora ~80% do trabalho real.

- [ ] **Variáveis de decisão** — o que o algoritmo pode escolher
  - No BasketOps: comprar ou não cada item (binário), em qual loja, em qual dia, em que quantidade (inteiro)
- [ ] **Função objetivo** — o que ele minimiza
  - No BasketOps: preço dos produtos + frete + custo/tempo de ir ao mercado + desperdício + penalidade por falta
- [ ] **Restrições** — as regras que ele não pode violar
  - No BasketOps: consumir antes da validade, estoque atual e ritmo de consumo, dias disponíveis para ir ao mercado, pedido mínimo/fretes grátis no online, prazo de entrega, orçamento
- [ ] Índices e conjuntos (itens, lojas, dias) e parâmetros (preços, validades, taxas)

## 2. Programação linear (PL)

O caso em que tudo é contínuo e proporcional.

- [ ] Região viável e por que a solução ótima fica num "canto" dela
- [ ] **Método simplex** — pelo menos a intuição, sem precisar fazer na mão
- [ ] **Dualidade e preços-sombra** — quanto vale relaxar uma restrição
  - No BasketOps: "quanto eu economizaria se aceitasse ir ao mercado um dia a mais?" é um preço-sombra
- [ ] **Análise de sensibilidade** — até onde um preço pode mudar sem mudar a decisão
- [ ] Folgas (slack) e restrições ativas

## 3. Programação inteira e inteira mista (MIP) — o coração do BasketOps

PL com variáveis inteiras/binárias: comprar ou não é binário (0/1); quantidade de pacotes é inteira.

- [ ] Por que isso torna o problema muito mais difícil (**NP-difícil**: sem atalho rápido garantido)
- [ ] **Relaxação linear** — resolver ignorando a integralidade para obter um limite do melhor resultado possível
- [ ] **Branch and bound** — explorar combinações podando ramos que não podem vencer a melhor solução encontrada
- [ ] **Gap de otimalidade** — distância entre a melhor solução encontrada e o limite teórico; é como saber se a resposta é "ótima" ou só "boa"
- [ ] Formulações fortes e variáveis auxiliares (ex.: variável binária "usei a loja X" para ativar frete/pedido mínimo)
- [ ] Big-M e suas armadilhas numéricas

## 4. Teoria de estoques

Metade do problema do BasketOps é perecível (hortifruti + carnes + laticínios ≈ 58,9% da cesta registrada em 13/12/2026).

- [ ] **EOQ (lote econômico)** — equilíbrio clássico entre custo de pedir e custo de guardar
- [ ] Estoque perecível e perda por validade
- [ ] Estoque de segurança e nível de serviço (probabilidade de não faltar)
- [ ] Revisão periódica vs. revisão contínua
- [ ] Custo de falta (stockout) vs. custo de sobra (desperdício)

## 5. Otimização sob incerteza — fase avançada

Consumo e preços não são exatos.

- [ ] **Programação estocástica** — otimizar considerando cenários prováveis, não um número único
- [ ] **Otimização robusta** — garantir que a solução funciona mesmo no pior caso razoável
- [ ] Simulação de Monte Carlo para testar a solução
- [ ] Horizonte rolante (reotimizar a cada semana com dados novos)

## O que pular por enquanto

Temas legítimos de PO, mas não são o que este projeto pede agora:

- Teoria das filas
- Teoria dos jogos
- Otimização não linear
- Meta-heurísticas (algoritmo genético, simulated annealing) — só se o modelo crescer muito
- Programação dinâmica

## Rota prática

1. [ ] Modelagem + PL (conceitos, dualidade, preços-sombra)
   - Referência clássica: Hillier & Lieberman, *Introdução à Pesquisa Operacional*
2. [ ] MIP e branch and bound (mesmo livro)
3. [ ] Implementar um modelo pequeno no **OR-Tools** com dados reais da própria cesta — aprender resolvendo o problema real fixa mais que exercício abstrato
4. [ ] Estoques perecíveis quando for modelar validade a sério
5. [ ] Cenários: compra mais barata × menos idas ao mercado × menos desperdício

## Fases do BasketOps ligadas a esta rota

| Fase | O que entrega | Teoria envolvida |
|---|---|---|
| Dashboard descritivo | Gastos, preços e insights do que já comprou | Estatística descritiva |
| Coleta | Preços de 2–3 mercados + online, validade típica, consumo semanal | — (dados) |
| Otimizador v1 | Onde comprar cada item da semana | Modelagem + MIP |
| Cenários | Barato × menos esforço × menos desperdício | Sensibilidade, preços-sombra |
| Incerteza | Consumo/preço variáveis, horizonte rolante | Estocástica, robusta, Monte Carlo |

> O gargalo não é o algoritmo, é dado: sem preço de outras lojas e sem validade/consumo, o modelo não tem o que otimizar. Por isso a ordem é dashboard → coleta → otimização.
