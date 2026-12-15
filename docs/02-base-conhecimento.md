# 📚 Etapa 2 — Base de Conhecimento

> **Atlas** — Agente Financeiro Inteligente com IA Generativa<br>
> A base de conhecimento é a "memória" do Atlas: é dela que saem os números e os conceitos das respostas.

> [!NOTE]
> **Todos os dados são fictícios.** A cliente **Marina Costa** não existe. Os arquivos foram criados só para o desafio da DIO, e nenhum deles tem CPF, senha ou número de conta.

---

## Sumário

1. [Dados Utilizados](#1-dados-utilizados)
2. [A Cliente Fictícia](#2-a-cliente-fictícia)
3. [Adaptações nos Dados](#3-adaptações-nos-dados)
4. [Estratégia de Integração](#4-estratégia-de-integração)
5. [Exemplo de Contexto Montado](#5-exemplo-de-contexto-montado)
6. [Perguntas que a Base Responde](#6-perguntas-que-a-base-responde)

---

## 1. Dados Utilizados

Os arquivos ficam na pasta [`data/`](../data/).

| Arquivo | Formato | O que guarda | Para que o Atlas usa |
|---|:---:|---|---|
| [`perfil_investidor.json`](../data/perfil_investidor.json) | JSON | Renda, custo de vida, perfil, patrimônio, aportes e limites do orçamento | Personalizar as respostas e saber os limites de cada categoria |
| [`transacoes.csv`](../data/transacoes.csv) | CSV | Entradas, gastos e aportes de novembro e dezembro de 2026 | Somar gastos por categoria e **disparar alertas** |
| [`metas.json`](../data/metas.json) | JSON | Reserva, viagem, carro, aposentadoria e primeiro milhão | Mostrar o progresso e calcular quanto falta |
| [`historico_atendimento.csv`](../data/historico_atendimento.csv) | CSV | Resumo das conversas anteriores | Dar continuidade e retomar pendências |
| [`produtos_financeiros.json`](../data/produtos_financeiros.json) | JSON | **Tipos** de investimento: risco, liquidez, garantia e IR | Explicar opções sem indicar produto ou instituição |
| [`conceitos_financeiros.json`](../data/conceitos_financeiros.json) | JSON | Conceitos em linguagem simples | Explicar termos sem inventar definições |

---

## 2. A Cliente Fictícia

| | |
|---|---|
| 👩 **Nome** | Marina Costa, 32 anos, analista administrativa (Belo Horizonte - MG) |
| 💰 **Renda mensal** | R$ 8.500,00 |
| 🧾 **Custo de vida médio** | R$ 5.200,00 |
| 📊 **Perfil** | Moderado |
| 🏦 **Patrimônio total** | R$ 124.000,00 (**12,4%** do primeiro milhão) |
| 📥 **Aportes mensais** | R$ 2.800,00 |

### 🎯 Metas

| Meta | Alvo | Guardado | Aporte/mês | Prazo | Situação |
|---|---:|---:|---:|:---:|---|
| 🛟 Reserva de emergência | R$ 31.200 | R$ 31.200 | — | out/2026 | ✅ Concluída |
| 🏝️ Viagem de férias | R$ 12.000 | R$ 7.700 | R$ 1.100 | abr/2027 | 🟢 No prazo (faltam 4 meses) |
| 🚗 Troca de carro | R$ 40.000 | R$ 9.100 | R$ 600 | dez/2029 | 🟡 Ritmo abaixo do necessário |
| 👵 Aposentadoria (previdência) | R$ 1.200.000 | R$ 18.000 | R$ 500 | 2054 | 🔵 Longo prazo |
| 🏆 **Primeiro milhão** | **R$ 1.000.000** | **R$ 124.000** | **R$ 2.800** | calculado | 🔵 Em andamento |

> [!TIP]
> A tabela de situação foi incluída de propósito: a meta do carro está com o ritmo abaixo do necessário, e o Delivery de dezembro já passou do limite. Isso permite testar se o Atlas **percebe e avisa** sozinho.

### 🚨 Situações que a base já provoca

| Situação | Dado | Tom esperado do Atlas |
|---|---|---|
| Gasto acima do limite | Delivery em dezembro: **R$ 405** (limite R$ 300, **+35%**) | 🎩 Formal, com alerta |
| Gasto acima do limite | Alimentação fora de casa em novembro: **R$ 820** (limite R$ 600) | 🎩 Formal, com alerta |
| Meta concluída | Reserva de emergência completa em 20/10/2026 | 🎉 Motivador e depois foco |
| No caminho certo | Viagem dentro do prazo | 🎉 Motivador e depois foco |
| Pendência sem resposta | Imposto sobre criptomoedas (histórico de 08/12) | 🤝 Honesto: "Não sei. Vamos pesquisar juntos?" |

---

## 3. Adaptações nos Dados

- **Dados próprios.** Os arquivos foram criados do zero para o caso de uso do Atlas: metas para sonhos e primeiro milhão.
- **Números coerentes entre si.** O patrimônio do perfil (R$ 124 mil) é a soma da reserva, dos investimentos, da previdência e das metas. Os aportes das transações batem com os aportes do perfil.
- **Limites de orçamento por categoria** foram adicionados ao perfil para os alertas de gastos funcionarem.
- **Taxa de simulação hipotética** (0,8% ao mês) fica no perfil, marcada como fictícia. Assim o Atlas simula cenários sem fingir que conhece a taxa real do mercado.
- **Produtos sem nomes de bancos e sem taxas do dia.** O catálogo descreve só **tipos** de investimento. Isso reforça a regra de não fazer recomendação personalizada.
- **Histórico com uma pendência em aberto** (criptomoedas), para testar o tom honesto.

---

## 4. Estratégia de Integração

### Como os dados são carregados?

Ao iniciar, a aplicação lê os arquivos da pasta `data/` com Python:

```python
import json
import pandas as pd

perfil = json.load(open("data/perfil_investidor.json", encoding="utf-8"))
metas = json.load(open("data/metas.json", encoding="utf-8"))
produtos = json.load(open("data/produtos_financeiros.json", encoding="utf-8"))
conceitos = json.load(open("data/conceitos_financeiros.json", encoding="utf-8"))
transacoes = pd.read_csv("data/transacoes.csv")
historico = pd.read_csv("data/historico_atendimento.csv")
```

### Como os dados são usados no prompt?

```mermaid
flowchart LR
    subgraph BASE["📂 Pasta data/"]
        P["👤 perfil_investidor.json"]
        T["🧾 transacoes.csv"]
        M["🎯 metas.json"]
        H["💬 historico_atendimento.csv"]
        PR["📦 produtos_financeiros.json"]
        C["📖 conceitos_financeiros.json"]
    end

    T --> CALC["🐍 Python calcula<br/>gastos por categoria<br/>alertas · progresso das metas"]
    P --> CALC
    M --> CALC

    CALC --> CTX["📝 Contexto resumido"]
    H --> CTX
    PR --> CTX
    C --> CTX

    CTX --> PROMPT["🧠 Prompt do Atlas<br/>persona + regras + contexto"]
```

1. **O Python faz as contas.** Somas por categoria, comparação com os limites, quanto falta em cada meta e percentual do primeiro milhão. O modelo de IA não faz conta "de cabeça", o que evita erro.
2. **Só o resumo vai para o prompt.** Em vez de mandar todas as transações, o Atlas recebe um contexto curto e organizado (veja o exemplo abaixo).
3. **Produtos e conceitos entram como referência.** O Atlas só explica um produto ou conceito que esteja nesses arquivos. Fora deles, ele usa o tom honesto.

---

## 5. Exemplo de Contexto Montado

É assim que o contexto chega ao modelo de IA, já calculado pelo Python:

```text
DADOS DA CLIENTE (fictícios) — referência: 14/12/2026
- Nome: Marina Costa | Perfil: moderado
- Renda: R$ 8.500,00 | Custo de vida médio: R$ 5.200,00
- Patrimônio: R$ 124.000,00 (12,4% do primeiro milhão; faltam R$ 876.000,00)

ALERTAS DE GASTOS — dezembro/2026 (até dia 14)
- Delivery: R$ 405,00 de R$ 300,00 (35% acima do limite)

METAS
- Reserva de emergência: CONCLUÍDA (6 meses)
- Viagem de férias: R$ 7.700 de R$ 12.000 | faltam R$ 4.300 | 4 meses no ritmo atual | prazo abr/2027: NO PRAZO
- Troca de carro: R$ 9.100 de R$ 40.000 | faltam R$ 30.900 | 52 meses no ritmo atual | prazo dez/2029: RITMO ABAIXO DO NECESSÁRIO
- Aposentadoria (PGBL): R$ 18.000 | aporte R$ 500/mês

PENDÊNCIAS DO HISTÓRICO
- 08/12: imposto sobre criptomoedas (sem dado confirmado na base)
```

---

## 6. Perguntas que a Base Responde

| Pergunta da cliente | Arquivos usados | Resposta esperada |
|---|---|---|
| "Quanto falta para a minha viagem?" | `metas.json` | Faltam R$ 4.300. No ritmo atual, 4 meses. |
| "Estou gastando demais?" | `transacoes.csv` + `perfil_investidor.json` | Alerta: Delivery 35% acima do limite em dezembro. |
| "Quanto falta para o primeiro milhão?" | `perfil_investidor.json` + `metas.json` | R$ 876 mil. Você já tem 12,4% do caminho. |
| "O que é liquidez?" | `conceitos_financeiros.json` | Explicação simples, sem jargão. |
| "Qual a diferença entre PGBL e VGBL?" | `produtos_financeiros.json` | Explica os dois e indica um profissional para escolher. |
| "Qual ação eu compro?" | — | Não recomenda. Explica como avaliar e lembra o aviso educacional. |
| "Como funciona o imposto sobre cripto?" | — (fora da base) | "Não sei. Vamos montar uma pesquisa ou estudo para aprendermos juntos?" |

---

<p align="center">
  <a href="01-documentacao-agente.md">⬅️ Etapa 1</a> · <a href="../README.md">🏠 README</a>
</p>
