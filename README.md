<h1 align="center">🤖 Atlas — Agente Financeiro Inteligente com IA Generativa</h1>

<p align="center">
  <em>Rumo ao primeiro milhão, com planejamento, disciplina e honestidade.</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/status-em%20desenvolvimento-yellow" alt="Status">
  <img src="https://img.shields.io/badge/etapa-6%20de%206-brightgreen" alt="Etapa">
  <img src="https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Claude%20API-Anthropic-D97757?logo=anthropic&logoColor=white" alt="Claude API">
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

## ▶️ Como rodar

🌐 **App no ar:** https://atlas-agente-financeiro.streamlit.app

Ou rode no seu computador:

```powershell
pip install -r requirements.txt
streamlit run app.py
```

Sem chave da API, o app abre em **modo demonstração**, com respostas prontas. Para ligar a IA, coloque a chave nos **Secrets** do Streamlit (passo a passo na [Etapa 4](docs/04-aplicacao.md#4-como-rodar)). A chave nunca vai no código.

## 🧭 Etapas do desafio

| Etapa | Entrega | Status |
|:---:|---|:---:|
| 1 | [Documentação do Agente](docs/01-documentacao-agente.md) | ✅ |
| 2 | [Base de Conhecimento](docs/02-base-conhecimento.md) | ✅ |
| 3 | [Prompts do Agente](docs/03-prompts.md) | ✅ |
| 4 | [Aplicação Funcional](docs/04-aplicacao.md) | ✅ |
| 5 | [Avaliação e Métricas](docs/05-metricas.md) | ✅ |
| 6 | [Pitch](docs/06-pitch.md) | ✅ |

## 📁 Estrutura do repositório

```
📦 agente-financeiro
 ┣ 📂 avaliacao                 ← testes automáticos do Atlas
 ┃ ┣ 📄 avaliar.py
 ┃ ┣ 📄 casos.json
 ┃ ┣ 📄 resultado_demo.md
 ┃ ┗ 📄 resultado_ia.md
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
 ┃ ┣ 📄 03-prompts.md
 ┃ ┣ 📄 04-aplicacao.md
 ┃ ┣ 📄 05-metricas.md
 ┃ ┗ 📄 06-pitch.md
 ┣ 📂 src                       ← código do Atlas
 ┃ ┣ 📄 base.py                 ← lê os dados e faz as contas
 ┃ ┣ 📄 demo.py                 ← modo demonstração
 ┃ ┗ 📄 prompt.py               ← system prompt
 ┣ 📄 .gitignore
 ┣ 📄 app.py                    ← app Streamlit (chat + painel)
 ┣ 📄 README.md
 ┗ 📄 requirements.txt
```

## 👨‍💻 Autor

**Denilson** — estudante de Dados e IA com Python.

[![GitHub](https://img.shields.io/badge/GitHub-ddamasceno329--hue-181717?logo=github)](https://github.com/ddamasceno329-hue)
