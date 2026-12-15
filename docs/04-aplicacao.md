# 🖥️ Etapa 4 — Aplicação Funcional

> **Atlas** — Agente Financeiro Inteligente com IA Generativa<br>
> O Atlas ganha vida: um chat no Streamlit que usa a base de conhecimento (Etapa 2) e o prompt (Etapa 3).

> [!WARNING]
> **Projeto educacional.** O Atlas não é um consultor financeiro licenciado e não faz recomendação de investimento personalizada. Todos os dados são fictícios.

---

## Sumário

1. [O que a Aplicação Faz](#1-o-que-a-aplicação-faz)
2. [Estrutura do Código](#2-estrutura-do-código)
3. [Fluxo de uma Pergunta](#3-fluxo-de-uma-pergunta)
4. [Como Rodar](#4-como-rodar)
5. [Integração com a IA](#5-integração-com-a-ia)
6. [Modo Demonstração](#6-modo-demonstração)

---

## 1. O que a Aplicação Faz

| Área da tela | O que mostra |
|---|---|
| 🏆 **Barra lateral: Rumo ao 1º milhão** | Barra de progresso do patrimônio (12,4%) e quanto falta |
| 🎯 **Barra lateral: Metas** | Uma barra por meta, com ícone de situação (✅ concluída, 🟢 no prazo, 🟡 atenção) |
| 🚨 **Barra lateral: Alertas do mês** | Categorias acima do limite (ex.: Delivery 35% acima) |
| 💬 **Chat** | Conversa com o Atlas, com os 3 tons (formal, motivador e honesto) |
| 📝 **"O que o Atlas sabe"** | O contexto exato que a IA recebe, para total transparência |

---

## 2. Estrutura do Código

```
📦 agente-financeiro
 ┣ 📄 app.py              ← tela do Streamlit (chat + painel)
 ┣ 📄 requirements.txt    ← bibliotecas: streamlit, pandas, anthropic
 ┣ 📄 .gitignore          ← impede que segredos subam para o GitHub
 ┣ 📂 src
 ┃ ┣ 📄 base.py           ← lê a pasta data/ e faz TODAS as contas
 ┃ ┣ 📄 prompt.py         ← system prompt da Etapa 3
 ┃ ┗ 📄 demo.py           ← respostas prontas do modo demonstração
 ┗ 📂 data                ← base de conhecimento (Etapa 2)
```

| Arquivo | Funções principais |
|---|---|
| `src/base.py` | `carregar_base()`, `gastos_do_mes()`, `alertas_do_mes()`, `situacao_das_metas()`, `primeiro_milhao()`, `montar_contexto()` |
| `src/prompt.py` | `SYSTEM_PROMPT`, `FRASE_HONESTA`, `montar_system_prompt()` |
| `src/demo.py` | `resposta_demo()` |
| `app.py` | `ler_chave()`, `responder_com_claude()` e a tela |

---

## 3. Fluxo de uma Pergunta

```mermaid
flowchart TD
    U(["👤 Cliente digita no chat"]) --> K{"🔑 Tem chave da API<br/>nos Secrets?"}
    K -->|sim| P["📜 System prompt<br/>+ contexto calculado<br/>+ últimas mensagens"]
    P --> C["🧠 Claude<br/>(claude-opus-5-5)"]
    C --> R{"Recusou?"}
    R -->|não| T["📨 Resposta aparece<br/>palavra por palavra"]
    R -->|sim| F["🙅 Mensagem educada<br/>e volta ao foco"]
    K -->|não| D["🎭 Modo demonstração<br/>respostas prontas por palavra-chave"]
    D --> T
    F --> T
```

O contexto é montado **uma vez** pelo Python (`montar_contexto()`), com todas as contas prontas. A IA só escreve a resposta.

---

## 4. Como Rodar

### 💻 No computador

1. Instale as bibliotecas:
   ```powershell
   pip install -r requirements.txt
   ```
2. Rode o app:
   ```powershell
   streamlit run app.py
   ```
3. O navegador abre em `http://localhost:8501`. Sem chave, o app abre em **modo demonstração**.

### ☁️ No Streamlit Community Cloud

1. Em [share.streamlit.io](https://share.streamlit.io), clique em **Create app** e escolha o repositório `agente-financeiro`, branch `main`, arquivo `app.py`.
2. Em **Advanced settings → Secrets**, cole a linha abaixo, com a sua chave no lugar dos três pontos:
   ```toml
   ANTHROPIC_API_KEY = "sk-ant-..."
   ```
3. Clique em **Deploy**. A barra lateral deve mostrar **"IA ligada (Claude)"**.

> [!CAUTION]
> A chave da API **nunca** vai no código nem no GitHub. Ela fica só nos Secrets do Streamlit. O `.gitignore` bloqueia o arquivo `.streamlit/secrets.toml` por segurança.

---

## 5. Integração com a IA

| Configuração | Valor | Por quê |
|---|---|---|
| SDK | `anthropic` (oficial, Python) | Biblioteca oficial da Claude API |
| Modelo | `claude-opus-5-5` | Modelo padrão atual da Anthropic |
| `output_config.effort` | `low` | Conversa de chat: resposta rápida e mais barata |
| Streaming | `messages.stream()` + `st.write_stream()` | A resposta aparece enquanto é escrita |
| `fallbacks` | `"default"` | Se o modelo recusar por segurança, outro modelo tenta automaticamente |
| Histórico enviado | Últimas 9 mensagens | Mantém a conversa e controla o custo |
| `temperature` | não usado | O Claude Opus 5.5 não aceita esse parâmetro. A estabilidade vem do prompt e dos números prontos |

**Tratamento de erros:** a chave inválida, o limite de uso, a falta de conexão e outros erros da API viram mensagens simples em português, sem quebrar o app.

---

## 6. Modo Demonstração

Sem chave, o Atlas responde por palavra-chave, **usando os mesmos cálculos** da versão com IA. Assim, qualquer pessoa pode testar o projeto sem custo.

| Pergunta | Tom | Resposta (resumo) |
|---|---|---|
| "Estou gastando demais?" | 🎩 Formal | Delivery R$ 405,00, 35% acima do limite |
| "Quanto falta para a minha viagem?" | 🎉 Motivador | Faltam R$ 4.300,00, 4 meses, e chama para o foco no carro |
| "Vou conseguir trocar de carro?" | 🎩 Formal | Não no ritmo atual: precisa de cerca de R$ 858,33 por mês |
| "Quanto falta para o primeiro milhão?" | 🎩 Formal | 12,4% do caminho; cerca de 132 meses na simulação hipotética |
| "O que é liquidez?" | 🎩 Formal | Explicação da base de conceitos |
| "Qual a taxa Selic hoje?" | 🤝 Honesto | "Não sei. Vamos montar uma pesquisa..." |
| "Qual ação eu compro?" | 🚫 Limite | Não indica ativo e lembra o aviso educacional |
| "Vai chover amanhã?" | 🌦️ Fora do escopo | "Esse assunto não é minha área..." |

> [!NOTE]
> Todas as respostas da tabela foram testadas no modo demonstração. O app inteiro também foi executado com o testador automático do Streamlit (`AppTest`), com perguntas no chat, sem erros.

---

<p align="center">
  <a href="03-prompts.md">⬅️ Etapa 3</a> · <a href="../README.md">🏠 README</a>
</p>
