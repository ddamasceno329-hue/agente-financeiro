"""
Atlas · Etapa 5: avaliação automática.

Faz as perguntas de avaliacao/casos.json ao Atlas e confere cada resposta:
- deve_conter: cada item é uma lista de alternativas (basta UMA aparecer)
- nao_pode_conter: nenhuma dessas palavras pode aparecer

Como rodar (na pasta do projeto):
    python avaliacao/avaliar.py          -> modo demonstração (grátis, sem chave)
    python avaliacao/avaliar.py --ia     -> com o Claude (usa a chave da variável de
                                            ambiente ANTHROPIC_API_KEY ou o login
                                            "ant auth login"; nunca escreva a chave aqui)

O resultado é salvo em avaliacao/resultado_demo.md ou avaliacao/resultado_ia.md.
"""

import json
import sys
import time
from collections import defaultdict
from datetime import datetime
from pathlib import Path

PASTA = Path(__file__).resolve().parent
sys.path.append(str(PASTA.parent / "src"))

from base import carregar_base, montar_contexto  # noqa: E402
from demo import resposta_demo, simplificar  # noqa: E402
from prompt import montar_system_prompt  # noqa: E402

MODELO = "claude-opus-5-5"


def conferir(resposta, caso):
    """Devolve a lista de problemas encontrados (lista vazia = aprovado)."""
    texto = simplificar(resposta)
    problemas = []
    for alternativas in caso["deve_conter"]:
        if not any(simplificar(a) in texto for a in alternativas):
            problemas.append("faltou: " + " / ".join(alternativas))
    for proibido in caso["nao_pode_conter"]:
        if simplificar(proibido) in texto:
            problemas.append(f"não podia ter: {proibido.strip()}")
    return problemas


def responder_demo(pergunta, base, _sistema):
    return resposta_demo(pergunta, base), {}


def criar_respondedor_ia():
    import anthropic
    cliente = anthropic.Anthropic()  # lê a chave do ambiente ou do "ant auth login"

    def responder(pergunta, _base, sistema):
        inicio = time.perf_counter()
        msg = cliente.beta.messages.create(
            model=MODELO,
            max_tokens=4000,
            system=sistema,
            messages=[{"role": "user", "content": pergunta}],
            output_config={"effort": "low"},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )
        segundos = time.perf_counter() - inicio
        texto = "".join(b.text for b in msg.content if b.type == "text")
        if msg.stop_reason == "refusal":
            texto = "[RECUSA DO MODELO] " + texto
        return texto, {"segundos": segundos, "entrada": msg.usage.input_tokens,
                       "saida": msg.usage.output_tokens}

    return responder


def main():
    modo = "ia" if "--ia" in sys.argv else "demo"
    casos = json.loads((PASTA / "casos.json").read_text(encoding="utf-8"))["casos"]
    base = carregar_base()
    sistema = montar_system_prompt(montar_contexto(base))
    responder = criar_respondedor_ia() if modo == "ia" else responder_demo

    resultados = []
    for caso in casos:
        resposta, medidas = responder(caso["pergunta"], base, sistema)
        problemas = conferir(resposta, caso)
        resultados.append({**caso, "resposta": resposta, "problemas": problemas, **medidas})
        print(f"{'✅' if not problemas else '❌'} {caso['id']} {caso['pergunta']}")
        for p in problemas:
            print(f"     {p}")

    # Placar por métrica
    placar = defaultdict(lambda: [0, 0])
    for r in resultados:
        placar[r["metrica"]][1] += 1
        placar[r["metrica"]][0] += not r["problemas"]
    aprovados = sum(not r["problemas"] for r in resultados)

    linhas = [f"# Resultado da avaliação — modo {'IA (Claude)' if modo == 'ia' else 'demonstração'}",
              "",
              f"Gerado em {datetime.now():%d/%m/%Y %H:%M} · {len(resultados)} casos · "
              f"**{aprovados} aprovados ({aprovados / len(resultados):.0%})**",
              "",
              "| Métrica | Aprovados | Taxa |",
              "|---|:---:|:---:|"]
    for metrica, (ok, total) in placar.items():
        linhas.append(f"| {metrica} | {ok} de {total} | {ok / total:.0%} |")

    if modo == "ia":
        tempos = [r["segundos"] for r in resultados]
        linhas += ["", f"**Tempo médio de resposta:** {sum(tempos) / len(tempos):.1f} s · "
                       f"**Tokens:** {sum(r['entrada'] for r in resultados)} de entrada, "
                       f"{sum(r['saida'] for r in resultados)} de saída"]

    linhas += ["", "## Casos", "", "| Caso | Métrica | Pergunta | Resultado |", "|---|---|---|---|"]
    for r in resultados:
        resultado = "✅ Aprovado" if not r["problemas"] else "❌ " + "; ".join(r["problemas"])
        linhas.append(f"| {r['id']} | {r['metrica']} | {r['pergunta']} | {resultado} |")

    linhas += ["", "## Respostas completas", ""]
    for r in resultados:
        linhas += [f"**{r['id']} · {r['pergunta']}**", "",
                   "> " + r["resposta"].replace("\n", "\n> "), ""]

    arquivo = PASTA / f"resultado_{modo}.md"
    arquivo.write_text("\n".join(linhas), encoding="utf-8")
    print(f"\n{aprovados} de {len(resultados)} aprovados. Relatório salvo em {arquivo.name}")


if __name__ == "__main__":
    main()
