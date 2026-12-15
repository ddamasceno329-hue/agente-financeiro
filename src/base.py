"""
Atlas · Etapa 4: base de conhecimento e cálculos.

Lê a pasta data/ e faz TODAS as contas em Python (gastos, alertas, metas,
primeiro milhão). O modelo de IA recebe só o resultado pronto, em texto.
"""

import json
import math
from datetime import date
from pathlib import Path

import pandas as pd

PASTA_DADOS = Path(__file__).resolve().parent.parent / "data"
META_MILHAO = 1_000_000.00


def ler_json(nome):
    with open(PASTA_DADOS / nome, encoding="utf-8") as arquivo:
        return json.load(arquivo)


def carregar_base():
    """Devolve um dicionário com todos os arquivos da base de conhecimento."""
    return {
        "perfil": ler_json("perfil_investidor.json"),
        "metas": ler_json("metas.json")["metas"],
        "produtos": ler_json("produtos_financeiros.json")["produtos"],
        "conceitos": ler_json("conceitos_financeiros.json")["conceitos"],
        "transacoes": pd.read_csv(PASTA_DADOS / "transacoes.csv", parse_dates=["data"]),
        "historico": pd.read_csv(PASTA_DADOS / "historico_atendimento.csv"),
    }


def reais(valor):
    """1234.5 -> 'R$ 1.234,50'"""
    texto = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


def decimal(numero, casas=1):
    """12.4 -> '12,4'"""
    return f"{numero:.{casas}f}".replace(".", ",")


def meses_entre(inicio, fim):
    """Meses cheios do mês de 'inicio' até o mês de 'fim' (dez/2026 -> abr/2027 = 4)."""
    return (fim.year - inicio.year) * 12 + (fim.month - inicio.month)


def data_referencia(base):
    return date.fromisoformat(base["perfil"]["data_referencia"])


# ---------------------------------------------------------------------------
# Gastos e alertas
# ---------------------------------------------------------------------------
def gastos_do_mes(base, ano, mes):
    """Soma das saídas por categoria num mês."""
    t = base["transacoes"]
    saidas = t[(t["tipo"] == "saida") & (t["data"].dt.year == ano) & (t["data"].dt.month == mes)]
    return saidas.groupby("categoria")["valor"].sum().to_dict()


def alertas_do_mes(base, ano, mes):
    """Categorias que passaram do limite: lista de (categoria, gasto, limite, % acima)."""
    limites = base["perfil"]["limites_orcamento_mensal"]
    alertas = []
    for categoria, gasto in gastos_do_mes(base, ano, mes).items():
        limite = limites.get(categoria)
        if limite and gasto > limite:
            alertas.append((categoria, gasto, limite, round((gasto / limite - 1) * 100)))
    return sorted(alertas, key=lambda a: a[3], reverse=True)


# ---------------------------------------------------------------------------
# Metas
# ---------------------------------------------------------------------------
def meses_ate_valor(atual, aporte, alvo, taxa=0.0):
    """Quantos meses para sair de 'atual' e chegar em 'alvo' com 'aporte' por mês."""
    if atual >= alvo:
        return 0
    if aporte <= 0 and taxa <= 0:
        return None
    if taxa <= 0:
        return math.ceil((alvo - atual) / aporte)
    # Valor futuro com juros compostos e aportes mensais, resolvido para n
    return math.ceil(math.log((alvo * taxa + aporte) / (atual * taxa + aporte)) / math.log(1 + taxa))


def valor_futuro(atual, aporte, meses, taxa):
    fator = (1 + taxa) ** meses
    return atual * fator + aporte * (fator - 1) / taxa


def situacao_das_metas(base):
    """Calcula falta, prazo e situação de cada meta (sem a do primeiro milhão)."""
    hoje = data_referencia(base)
    taxa = base["perfil"]["premissas_simulacao"]["taxa_mensal_hipotetica"]
    resultado = []
    for m in base["metas"]:
        if m["id"] == "primeiro_milhao":
            continue
        falta = max(m["valor_alvo"] - m["valor_guardado"], 0)
        item = {"nome": m["nome"], "alvo": m["valor_alvo"], "guardado": m["valor_guardado"],
                "aporte": m["aporte_mensal"], "falta": falta}
        if falta == 0:
            item["situacao"] = "CONCLUÍDA"
        else:
            prazo = date.fromisoformat(m["prazo"])
            meses_prazo = meses_entre(hoje, prazo)
            item["prazo"] = prazo
            if m["tipo"] == "longo prazo":
                # Longo prazo: simulação com juros compostos (taxa hipotética)
                projetado = valor_futuro(m["valor_guardado"], m["aporte_mensal"], meses_prazo, taxa)
                item["projetado"] = projetado
                item["situacao"] = ("NO PRAZO (simulação)" if projetado >= m["valor_alvo"]
                                    else "RITMO ABAIXO DO NECESSÁRIO (simulação)")
            else:
                # Curto e médio prazo: conta simples, sem rendimentos
                meses = meses_ate_valor(m["valor_guardado"], m["aporte_mensal"], m["valor_alvo"])
                item["meses"] = meses
                item["aporte_necessario"] = falta / meses_prazo if meses_prazo > 0 else falta
                item["situacao"] = ("NO PRAZO" if meses is not None and meses <= meses_prazo
                                    else "RITMO ABAIXO DO NECESSÁRIO")
        resultado.append(item)
    return resultado


def primeiro_milhao(base):
    perfil = base["perfil"]
    patrimonio = perfil["patrimonio"]["total"]
    aporte = perfil["aportes_mensais"]["total"]
    taxa = perfil["premissas_simulacao"]["taxa_mensal_hipotetica"]
    meses = meses_ate_valor(patrimonio, aporte, META_MILHAO, taxa)
    return {"patrimonio": patrimonio, "falta": META_MILHAO - patrimonio,
            "percentual": patrimonio / META_MILHAO * 100, "aporte": aporte,
            "meses_simulados": meses, "taxa": taxa}


# ---------------------------------------------------------------------------
# Contexto em texto para o prompt
# ---------------------------------------------------------------------------
def montar_contexto(base):
    perfil = base["perfil"]
    cliente, fin = perfil["cliente"], perfil["financeiro"]
    hoje = data_referencia(base)
    pm = primeiro_milhao(base)
    linhas = [
        f"DADOS DA CLIENTE (fictícios) — referência: {hoje:%d/%m/%Y}",
        f"- Nome: {cliente['nome']}, {cliente['idade']} anos | Perfil: {fin['perfil_investidor']}",
        f"- Renda: {reais(fin['renda_mensal'])} | Custo de vida médio: {reais(fin['custo_de_vida_medio'])}",
        f"- Patrimônio: {reais(pm['patrimonio'])} ({decimal(pm['percentual'])}% do primeiro milhão; "
        f"faltam {reais(pm['falta'])})",
        f"- Aportes mensais: {reais(pm['aporte'])}",
        f"- Simulação HIPOTÉTICA (taxa fictícia de {decimal(pm['taxa'] * 100)}% ao mês): primeiro milhão "
        f"em cerca de {pm['meses_simulados']} meses ({pm['meses_simulados'] / 12:.0f} anos). "
        "Não é previsão de rentabilidade.",
        "",
    ]

    ano_ant, mes_ant = (hoje.year, hoje.month - 1) if hoje.month > 1 else (hoje.year - 1, 12)
    for ano, mes, rotulo in [(hoje.year, hoje.month, f"{hoje:%m/%Y} (até dia {hoje.day})"),
                             (ano_ant, mes_ant, f"{mes_ant:02d}/{ano_ant} (mês fechado)")]:
        linhas.append(f"GASTOS POR CATEGORIA — {rotulo}")
        limites = perfil["limites_orcamento_mensal"]
        for categoria, gasto in sorted(gastos_do_mes(base, ano, mes).items()):
            limite = limites.get(categoria)
            extra = f" (limite {reais(limite)})" if limite else ""
            linhas.append(f"- {categoria}: {reais(gasto)}{extra}")
        alertas = alertas_do_mes(base, ano, mes)
        if alertas:
            for categoria, gasto, limite, acima in alertas:
                linhas.append(f"  ALERTA: {categoria} {acima}% acima do limite "
                              f"({reais(gasto)} de {reais(limite)}; {reais(gasto - limite)} a mais)")
        else:
            linhas.append("  Nenhuma categoria acima do limite.")
        linhas.append("")

    linhas.append("METAS")
    for m in situacao_das_metas(base):
        if m["situacao"] == "CONCLUÍDA":
            linhas.append(f"- {m['nome']}: CONCLUÍDA ({reais(m['guardado'])})")
        elif "projetado" in m:
            linhas.append(f"- {m['nome']}: guardado {reais(m['guardado'])} | aporte {reais(m['aporte'])}/mês "
                          f"| alvo {reais(m['alvo'])} até {m['prazo']:%m/%Y} | na simulação hipotética "
                          f"chega a {reais(m['projetado'])} | {m['situacao']}")
        else:
            linhas.append(f"- {m['nome']}: {reais(m['guardado'])} de {reais(m['alvo'])} | faltam "
                          f"{reais(m['falta'])} | {m['meses']} meses no ritmo atual "
                          f"({reais(m['aporte'])}/mês) | prazo {m['prazo']:%m/%Y}: {m['situacao']}"
                          + ("" if m["situacao"] == "NO PRAZO" else
                             f" | aporte necessário para o prazo: {reais(m['aporte_necessario'])}/mês"))
    linhas.append("")

    pendentes = base["historico"][base["historico"]["resolvido"] == "não"]
    linhas.append("PENDÊNCIAS DO HISTÓRICO")
    if pendentes.empty:
        linhas.append("- Nenhuma.")
    for _, h in pendentes.iterrows():
        linhas.append(f"- {h['data']}: {h['tema']} — {h['resumo']}")
    linhas.append("")

    linhas.append("CONCEITOS DA BASE (use estas explicações)")
    for c in base["conceitos"]:
        linhas.append(f"- {c['termo']}: {c['explicacao']}")
    linhas.append("")

    linhas.append("TIPOS DE PRODUTO DA BASE (educacional; não indicar instituição nem produto específico)")
    for p in base["produtos"]:
        linhas.append(f"- {p['nome']} ({p['categoria']}): risco {p['risco']}; liquidez {p['liquidez']}; "
                      f"garantia: {p['garantia']}; rende por: {p['referencia_rentabilidade']}; "
                      f"uso comum: {p['uso_comum']}; IR: {p['imposto_de_renda']}")
    return "\n".join(linhas)
