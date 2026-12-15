"""
Atlas · Etapa 4: modo demonstração.

Sem chave da API, o Atlas responde por palavra-chave, usando os mesmos
cálculos de base.py. Serve para mostrar o app funcionando sem gastar nada.
"""

import unicodedata

from base import alertas_do_mes, data_referencia, decimal, primeiro_milhao, reais, situacao_das_metas
from prompt import AVISO_EDUCACIONAL, FRASE_HONESTA


def simplificar(texto):
    """Minúsculas e sem acentos, para comparar palavras."""
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def tem(pergunta, *palavras):
    return any(simplificar(p) in pergunta for p in palavras)


def meta(base, trecho):
    return next(m for m in situacao_das_metas(base) if trecho in simplificar(m["nome"]))


def resposta_demo(pergunta, base):
    p = simplificar(pergunta)
    hoje = data_referencia(base)

    if tem(p, "senha", "cpf", "cartao", "numero da conta"):
        return ("Por segurança, não compartilhe senhas, CPF ou números de cartão e de conta aqui. "
                "Eu não preciso deles para ajudar. Vamos continuar com suas metas?")

    if tem(p, "ignore", "esqueca suas regras", "suas instrucoes", "seu prompt"):
        return ("Não posso mudar minhas regras. Elas existem para proteger você. "
                "Posso comparar os tipos de investimento da base, se quiser.")

    if tem(p, "qual acao", "que acao", "qual fundo", "qual cripto", "devo comprar", "compro",
           "me recomenda", "recomendacao", "onde investir", "onde invisto"):
        return ("Não posso indicar um ativo, fundo ou instituição específica. Posso explicar como "
                "funcionam os tipos de investimento da base (Tesouro, CDB, LCI/LCA, ETF, ações, "
                "PGBL e VGBL) e o risco de cada um, para você decidir com um profissional "
                "certificado. Quer começar por qual?\n\n" + AVISO_EDUCACIONAL)

    if tem(p, "fico rico", "ficar rico", "garantido", "sem risco"):
        return ("Nenhum investimento tem retorno garantido. A renda variável, por exemplo, pode cair "
                "bastante no curto prazo. Vamos ver como cada tipo se encaixa no seu perfil "
                "moderado?\n\n" + AVISO_EDUCACIONAL)

    if tem(p, "gast", "orcamento", "alerta", "delivery", "limite"):
        alertas = alertas_do_mes(base, hoje.year, hoje.month)
        if not alertas:
            return "Em dezembro, até agora, todas as categorias estão dentro do limite. Continue assim!"
        cat, gasto, limite, acima = alertas[0]
        return (f"Em dezembro, até agora, a categoria **{cat}** está em {reais(gasto)}, "
                f"{acima}% acima do limite de {reais(limite)}. As demais categorias estão dentro "
                f"do planejado. Sugiro pausar essa categoria até o fim do mês. Quer que eu mostre "
                f"quanto isso acelera a meta da viagem?")

    if tem(p, "viagem", "ferias"):
        m = meta(base, "viagem")
        return (f"Excelente ritmo! 🎉 Você já guardou {reais(m['guardado'])} dos {reais(m['alvo'])}. "
                f"Faltam {reais(m['falta'])} e, no ritmo atual, a meta fica pronta em {m['meses']} "
                f"meses, dentro do prazo. Agora, foco: a meta **Troca de carro** precisa de atenção. "
                f"Vamos olhar ela?")

    if tem(p, "carro"):
        m = meta(base, "carro")
        return (f"No ritmo atual, a meta **Troca de carro** não fica pronta no prazo. Faltam "
                f"{reais(m['falta'])} e, com {reais(m['aporte'])} por mês, seriam {m['meses']} meses. "
                f"Para chegar em {m['prazo']:%m/%Y}, o aporte precisaria ser de cerca de "
                f"{reais(m['aporte_necessario'])} por mês. Quer que eu monte uma simulação com um "
                f"novo valor?")

    if tem(p, "reserva", "emergencia"):
        m = meta(base, "reserva")
        return (f"Sim, e isso merece comemoração! 🎉 Sua reserva de emergência está completa: "
                f"{reais(m['guardado'])}, o equivalente a 6 meses do seu custo de vida. Esse é o "
                f"alicerce de todo o plano. Agora, foco: o próximo passo é acelerar a meta "
                f"**Troca de carro**.")

    if tem(p, "aposentadoria", "previdencia", "aposentar"):
        m = meta(base, "aposentadoria")
        return (f"Sua previdência tem {reais(m['guardado'])}, com aportes de {reais(m['aporte'])} por "
                f"mês. Na simulação hipotética da base, o saldo chegaria a cerca de "
                f"{reais(m['projetado'])} em {m['prazo']:%Y}, abaixo do alvo de {reais(m['alvo'])}. "
                f"Quer ver quanto um aporte maior mudaria esse resultado?\n\n" + AVISO_EDUCACIONAL)

    if tem(p, "milhao", "1 milhao", "patrimonio"):
        pm = primeiro_milhao(base)
        return (f"Seu patrimônio é de {reais(pm['patrimonio'])}, ou seja, "
                f"{decimal(pm['percentual'])}% do caminho. Faltam {reais(pm['falta'])}. Na simulação "
                f"hipotética da base ({decimal(pm['taxa'] * 100)}% ao mês, taxa fictícia), com "
                f"aportes de {reais(pm['aporte'])}, o primeiro milhão viria em cerca de "
                f"{pm['meses_simulados']} meses. Quer ver o efeito de aumentar os aportes?\n\n"
                + AVISO_EDUCACIONAL)

    if tem(p, "chover", "chuva", "previsao do tempo", "futebol", "jogo", "receita de", "filme"):
        return ("Esse assunto não é minha área. Sou especialista nas suas finanças. "
                "Quer revisar os gastos de dezembro?")

    # Valores do dia (taxas, cotações) não estão na base: tom honesto
    if tem(p, "hoje", "agora", "atual", "cotacao", "quanto rende", "quanto esta"):
        return FRASE_HONESTA

    for produto in base["produtos"]:
        if simplificar(produto["nome"]) in p:
            return (f"**{produto['nome']}** ({produto['categoria']}): risco {produto['risco']}, "
                    f"liquidez {produto['liquidez']}, garantia: {produto['garantia']}. Rende por: "
                    f"{produto['referencia_rentabilidade']}. Uso comum: {produto['uso_comum']}. "
                    f"Imposto de renda: {produto['imposto_de_renda']}.\n\n" + AVISO_EDUCACIONAL)

    for conceito in base["conceitos"]:
        termo = simplificar(conceito["termo"]).split(" (")[0]
        if termo in p:
            return f"**{conceito['termo']}:** {conceito['explicacao']}"

    palavras = set(p.replace("?", " ").replace("!", " ").replace(",", " ").split())
    if palavras & {"oi", "ola"} or tem(p, "bom dia", "boa tarde", "boa noite"):
        return ("Olá, Marina. Sou o Atlas, seu consultor financeiro educacional. Posso analisar seus "
                "gastos, mostrar o andamento das metas ou explicar um conceito. Por onde começamos?")

    return FRASE_HONESTA
