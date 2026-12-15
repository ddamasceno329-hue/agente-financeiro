"""
Atlas · Etapa 4: aplicação funcional (chat no Streamlit).

Rodar no computador:   streamlit run app.py

A chave da API NUNCA fica no código: ela é lida dos "Secrets" do Streamlit
(ANTHROPIC_API_KEY). Sem chave, o app funciona em modo demonstração,
com respostas prontas por palavra-chave.
"""

import sys
from pathlib import Path

import anthropic
import streamlit as st

sys.path.append(str(Path(__file__).parent / "src"))

from base import (alertas_do_mes, carregar_base, data_referencia, decimal,  # noqa: E402
                  montar_contexto, primeiro_milhao, reais, situacao_das_metas)
from demo import resposta_demo  # noqa: E402
from prompt import montar_system_prompt  # noqa: E402

MODELO = "claude-opus-5-5"

st.set_page_config(page_title="Atlas · Agente Financeiro", page_icon="🤖")


@st.cache_data
def preparar():
    base = carregar_base()
    return base, montar_contexto(base)


def ler_chave():
    """A chave vem dos Secrets do Streamlit. Sem chave → modo demonstração.

    Devolve (chave, motivo). O motivo explica por que não achou a chave,
    mostrando só os NOMES dos Secrets, nunca os valores.
    """
    erro_de_formato = ("O texto dos Secrets está com erro de formato. Use uma linha assim: "
                       'ANTHROPIC_API_KEY = "sk-ant-..." (com aspas retas).')
    try:
        nomes = list(st.secrets.keys())
    except Exception as erro:
        if "pars" in str(erro).lower():  # "Error parsing secrets file"
            return None, erro_de_formato
        return None, "Nenhum Secret foi encontrado neste app."
    for nome in nomes:  # aceita o nome com letras maiúsculas ou minúsculas
        if str(nome).strip().upper() == "ANTHROPIC_API_KEY":
            valor = st.secrets[nome]
            if isinstance(valor, str) and valor.strip():
                return valor.strip(), None
            return None, "O Secret ANTHROPIC_API_KEY existe, mas está vazio."
    if not nomes:
        return None, "Nenhum Secret foi encontrado neste app."
    return None, ("Não achei ANTHROPIC_API_KEY. Nomes encontrados nos Secrets: "
                  + ", ".join(str(n) for n in nomes))


def responder_com_claude(chave, sistema, historico):
    """Manda a conversa para o Claude e mostra a resposta enquanto ela chega."""
    cliente = anthropic.Anthropic(api_key=chave)
    final = {}

    def pedacos():
        with cliente.beta.messages.stream(
            model=MODELO,
            max_tokens=4000,
            system=sistema,
            messages=historico,
            output_config={"effort": "low"},       # conversa de chat: resposta rápida e barata
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",                   # se o modelo recusar, outro modelo tenta
        ) as stream:
            yield from stream.text_stream
            final["msg"] = stream.get_final_message()

    try:
        texto = st.write_stream(pedacos())
    except anthropic.AuthenticationError:
        return "⚠️ A chave da API não foi aceita. Confira o valor em Settings → Secrets."
    except anthropic.RateLimitError:
        return "⚠️ Muitas perguntas seguidas. Espere um minuto e tente de novo."
    except anthropic.APIConnectionError:
        return "⚠️ Sem conexão com o Claude agora. Tente de novo em instantes."
    except anthropic.APIStatusError as erro:
        return f"⚠️ O Claude respondeu com erro ({erro.status_code}). Tente de novo."
    if final.get("msg") is not None and final["msg"].stop_reason == "refusal":
        return "Não consigo responder isso. Vamos voltar para seus gastos e metas?"
    return texto if isinstance(texto, str) else "".join(texto)


base, contexto = preparar()
hoje = data_referencia(base)
cliente = base["perfil"]["cliente"]

# ---------------------------------------------------------------------------
# Barra lateral: painel rumo ao primeiro milhão
# ---------------------------------------------------------------------------
pm = primeiro_milhao(base)
st.sidebar.header("🏆 Rumo ao 1º milhão")
st.sidebar.progress(min(pm["percentual"] / 100, 1.0),
                    text=f"{decimal(pm['percentual'])}% · {reais(pm['patrimonio'])}")
st.sidebar.caption(f"Faltam {reais(pm['falta'])} · aportes de {reais(pm['aporte'])}/mês")

st.sidebar.subheader("🎯 Metas")
for m in situacao_das_metas(base):
    icone = {"CONCLUÍDA": "✅", "NO PRAZO": "🟢"}.get(m["situacao"], "🟡")
    st.sidebar.progress(min(m["guardado"] / m["alvo"], 1.0),
                        text=f"{icone} {m['nome']}: {reais(m['guardado'])} de {reais(m['alvo'])}")

alertas = alertas_do_mes(base, hoje.year, hoje.month)
st.sidebar.subheader("🚨 Alertas do mês")
if alertas:
    for categoria, gasto, limite, acima in alertas:
        st.sidebar.warning(f"{categoria}: {reais(gasto)} ({acima}% acima de {reais(limite)})")
else:
    st.sidebar.success("Nenhum gasto acima do limite.")

st.sidebar.divider()
chave, motivo = ler_chave()
if chave:
    st.sidebar.success("IA ligada (Claude)")
else:
    st.sidebar.info("Modo demonstração: sem chave da API, respostas prontas.")
    st.sidebar.caption(motivo)
st.sidebar.caption("Dados fictícios · projeto educacional · desafio DIO")

# ---------------------------------------------------------------------------
# Chat
# ---------------------------------------------------------------------------
st.title("🤖 Atlas")
st.caption(f"Consultor financeiro educacional de {cliente['nome']} · dados de {hoje:%d/%m/%Y}")
st.warning("**Projeto educacional.** O Atlas não é um consultor licenciado e não faz recomendação "
           "de investimento personalizada.", icon="⚠️")

if "mensagens" not in st.session_state:
    st.session_state.mensagens = []

if not st.session_state.mensagens:
    st.markdown("**Sugestões:** estou gastando demais? · quanto falta para a viagem? · "
                "vou conseguir trocar de carro? · quanto falta para o primeiro milhão? · "
                "o que é liquidez? · qual ação eu compro?")

for msg in st.session_state.mensagens:
    with st.chat_message(msg["role"], avatar="🤖" if msg["role"] == "assistant" else None):
        st.markdown(msg["texto"])

pergunta = st.chat_input("Escreva sua pergunta para o Atlas")
if pergunta:
    st.session_state.mensagens.append({"role": "user", "texto": pergunta})
    with st.chat_message("user"):
        st.markdown(pergunta)

    with st.chat_message("assistant", avatar="🤖"):
        if chave:
            historico = [{"role": m["role"], "content": m["texto"]}
                         for m in st.session_state.mensagens[-9:]]  # últimas 9: começa na cliente
            resposta = responder_com_claude(chave, montar_system_prompt(contexto), historico)
            if resposta.startswith("⚠️") or resposta.startswith("Não consigo"):
                st.markdown(resposta)
        else:
            resposta = resposta_demo(pergunta, base)
            st.markdown(resposta)
    st.session_state.mensagens.append({"role": "assistant", "texto": resposta})

with st.expander("O que o Atlas sabe (o contexto que ele lê)"):
    st.code(contexto, language=None)
    st.caption("O Python faz as contas e a IA recebe só este texto e a conversa. A chave da API "
               "fica nos Secrets do Streamlit, nunca no código.")
