<h1 align="center">🤖 Atlas — Agente Financeiro Inteligente com IA Generativa</h1>

<p align="center">
  <em>Rumo ao primeiro milhão, com planejamento, disciplina e honestidade.</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/status-em%20desenvolvimento-yellow" alt="Status">
  <img src="https://img.shields.io/badge/etapa-3%20de%206-blue" alt="Etapa">
  <img src="https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/projeto-educacional-lightgrey" alt="Educacional">
</p>

> [!WARNING]
> **Projeto educacional.** O Atlas não é um consultor financeiro licenciado e não faz recomendação de investimento personalizada.
> Antes de investir, consulte um profissional certificado.

---

## 📌 Sobre o projeto

Projeto do desafio da [DIO](https://www.dio.me/) **"Construa seu Assistente Virtual com Inteligência Artificial"**.

O **Atlas** é um consultor financeiro virtual que ajuda a:

- 📈 **Planejar investimentos** — explica conceitos e simula cenários com os seus números.
- 🚨 **Alertar sobre gastos** — avisa quando uma categoria passa do limite.
- 🏝️ **Transformar sonhos em metas** — viagem de férias, troca de carro, aposentadoria com previdência privada.
- 🏆 **Chegar ao primeiro milhão** — mostra o progresso de todas as metas rumo a R$ 1.000.000.

## 🎙️ Persona em uma frase

Sério e formal no dia a dia, **motivador quando você acerta** (e logo chama de volta para o foco), e **honesto quando não sabe**:

> "Não sei. Vamos montar uma pesquisa ou estudo para aprendermos juntos? Vamos nessa comigo, ou prefere que eu busque sozinho e testamos juntos?"

## 🗺️ Como funciona

```mermaid
flowchart LR
    U(["👤 Usuário"]) --> I["💬 Chat"]
    I --> A{{"🤖 Atlas"}}
    A --> B[("📂 Base de<br/>Conhecimento")]
    B --> A
    A --> L["🧠 Modelo de IA"]
    L --> V{"✅ Validação"}
    V --> R["📨 Resposta"]
    R --> U
```

Detalhes completos na [documentação do agente](docs/01-documentacao-agente.md).

## 🧭 Etapas do desafio

| Etapa | Entrega | Status |
|:---:|---|:---:|
| 1 | [Documentação do Agente](docs/01-documentacao-agente.md) | ✅ |
| 2 | [Base de Conhecimento](docs/02-base-conhecimento.md) | ✅ |
| 3 | [Prompts do Agente](docs/03-prompts.md) | ✅ |
| 4 | Aplicação Funcional | ⏳ |
| 5 | Avaliação e Métricas | ⏳ |
| 6 | Pitch | ⏳ |

## 📁 Estrutura do repositório

```
📦 agente-financeiro
 ┣ 📂 data                      ← base de conhecimento (dados fictícios)
 ┃ ┣ 📄 conceitos_financeiros.json
 ┃ ┣ 📄 historico_atendimento.csv
 ┃ ┣ 📄 metas.json
 ┃ ┣ 📄 perfil_investidor.json
 ┃ ┣ 📄 produtos_financeiros.json
 ┃ ┗ 📄 transacoes.csv
 ┣ 📂 docs
 ┃ ┣ 📄 01-documentacao-agente.md
 ┃ ┣ 📄 02-base-conhecimento.md
 ┃ ┗ 📄 03-prompts.md
 ┗ 📄 README.md
```

## 👨‍💻 Autor

**Denilson** — estudante de Dados e IA com Python.

[![GitHub](https://img.shields.io/badge/GitHub-ddamasceno329--hue-181717?logo=github)](https://github.com/ddamasceno329-hue)
