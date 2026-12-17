"""Comparação dos modelos de GenAI para a mensagem do app (briefing do Esporádico, trilha de Negócios).

Roda: .venv\\Scripts\\python src\\compara_modelos.py [--extra provedor/modelo] [--simular]

- Casos: o cliente (a) u_0055bddd e mais 2 esporádicos acima do corte (o de score mediano e o de menor score
  entre os que recebem "Caminho B: WhatsApp sem oferta"), cada um nas variantes A e B = 6 mensagens por modelo.
- Medidas: custo (US$), tokens, latência e as 5 checagens automáticas do genai.conferir.
- Qualidade: tabela cega (código por modelo, ordem sorteada) para o Rogerio e o Marcos darem nota de 1 a 5.
  Nenhum LLM é juiz.
- Regra de escolha, fixada antes do resultado: o modelo MAIS BARATO que passe em 100% das checagens e tenha
  nota média >= 4. Até a nota sair, o padrão do app (Claude Sonnet 5.5) não muda.
- Antes de rodar, confere o saldo da OpenRouter e para se não houver crédito.

Saídas em saidas/modelo/: comparacao_genai.csv (com o nome do modelo), comparacao_genai_resumo.csv e
comparacao_genai_cega.md (sem o nome; o gabarito dos códigos fica só no comparacao_genai.csv).
"""
from __future__ import annotations

import argparse
import os
import random
import sys
from pathlib import Path

import httpx
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import genai  # noqa: E402
import vitaliza_modelo as vm  # noqa: E402

SEMENTE = 42
OUT = vm.RAIZ / "saidas" / "modelo"
CUSTO_PREVISTO_USD = 0.10  # 30 mensagens custam centavos; margem folgada


def saldo_usd() -> float:
    h = {"Authorization": f"Bearer {os.getenv('OPENROUTER_API_KEY')}"}
    conta = httpx.get("https://openrouter.ai/api/v1/credits", headers=h, timeout=30).json()["data"]
    chave = httpx.get("https://openrouter.ai/api/v1/key", headers=h, timeout=30).json()["data"]
    livre_conta = conta["total_credits"] - conta["total_usage"]
    livre_chave = chave["limit_remaining"] if chave.get("limit") is not None else float("inf")
    return min(livre_conta, livre_chave)


def casos() -> list[str]:
    b = vm.base_30set()
    esp = b[b["acao"] == "Caminho B: WhatsApp sem oferta"].sort_values("score")
    a = "u_0055bddd"
    resto = esp.drop(index=a, errors="ignore")
    mediano = resto.index[len(resto) // 2]
    menor = resto.index[0]
    return [a, mediano, menor]


def cliente(uid: str) -> dict:
    r = vm.base_30set().loc[uid].to_dict()
    r["user_id"] = uid
    return r


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--extra", help="sexto modelo da OpenRouter (provedor/modelo)")
    ap.add_argument("--so", help="refaz só este modelo e mescla com o comparacao_genai.csv existente")
    ap.add_argument("--resumo", action="store_true", help="refaz só o resumo e a tabela cega a partir do CSV, sem chamar a API")
    ap.add_argument("--simular", action="store_true", help="só monta os prompts e confere os casos, sem chamar a API")
    args = ap.parse_args()

    todos = list(genai.MODELOS) + ([args.extra] if args.extra else [])
    modelos = [args.so] if args.so else todos
    uids = casos()
    print("casos:", ", ".join(f"{u} (score {vm.base_30set().loc[u, 'score']:.3f})" for u in uids))
    print("modelos:", ", ".join(modelos))
    if args.simular:
        for u in uids:
            for v in ["A", "B"]:
                m, b = genai.montar_prompt(cliente(u), v)
                assert b["tipo"] == "B" and b["contexto"]["variante"], (u, v)
        print(f"simulação ok: {len(modelos) * len(uids) * 2} mensagens seriam geradas")
        return

    if args.resumo:
        resumir(pd.read_csv(OUT / "comparacao_genai.csv", keep_default_na=False), todos)
        return

    if not genai.tem_chave():
        sys.exit("Falta OPENROUTER_API_KEY no .env.")
    livre = saldo_usd()
    print(f"saldo livre na OpenRouter: US$ {livre:.2f}")
    if livre < CUSTO_PREVISTO_USD:
        sys.exit(f"Saldo insuficiente (US$ {livre:.2f}). Recarregue em https://openrouter.ai/settings/credits e rode de novo.")

    linhas = []
    for mod in modelos:
        for u in uids:
            for v in ["A", "B"]:
                msgs, b = genai.montar_prompt(cliente(u), v)
                try:
                    g = genai.gerar(msgs, mod)
                    chk = genai.conferir(g["texto"], b)
                    linhas.append({"modelo": mod, "user_id": u, "variante": v, "texto": g["texto"], "caracteres": len(g["texto"]),
                                   "custo_usd": g["custo_usd"], "tokens_entrada": g["tokens_entrada"], "tokens_saida": g["tokens_saida"],
                                   "segundos": g["segundos"], "checagens_ok": sum(ok for _, ok in chk), "checagens_total": len(chk),
                                   "falhas": "; ".join(t for t, ok in chk if not ok), "erro": ""})
                except Exception as e:  # registra e segue: um modelo fora do ar não derruba a comparação
                    linhas.append({"modelo": mod, "user_id": u, "variante": v, "texto": "", "erro": str(e)[:300]})
                print(f"{mod:32s} {u} {v} | {linhas[-1].get('checagens_ok', '—')}/{linhas[-1].get('checagens_total', '—')} | "
                      f"US$ {linhas[-1].get('custo_usd') or 0:.5f} | {linhas[-1].get('erro', '')[:80]}", flush=True)

    d = pd.DataFrame(linhas)
    if args.so and (OUT / "comparacao_genai.csv").exists():
        antes = pd.read_csv(OUT / "comparacao_genai.csv", keep_default_na=False)
        antes = antes[antes["modelo"] != args.so].drop(columns=["codigo", "nota_rogerio", "nota_marcos"], errors="ignore")
        d = pd.concat([antes, d], ignore_index=True)
    for col in ["custo_usd", "tokens_entrada", "tokens_saida", "segundos", "checagens_ok", "checagens_total"]:
        d[col] = pd.to_numeric(d[col], errors="coerce")
    d["erro"] = d["erro"].fillna("")
    resumir(d, todos)


def resumir(d: pd.DataFrame, todos: list[str]) -> None:
    for col in ["custo_usd", "tokens_entrada", "tokens_saida", "segundos", "checagens_ok", "checagens_total"]:
        d[col] = pd.to_numeric(d[col], errors="coerce")
    d["erro"] = d["erro"].fillna("")
    rng = random.Random(SEMENTE)
    codigos = [f"Modelo {c}" for c in "ABCDEFGH"[:len(todos)]]
    rng.shuffle(codigos)
    d["codigo"] = d["modelo"].map(dict(zip(todos, codigos)))
    for c in ["nota_rogerio", "nota_marcos"]:
        if c not in d:
            d[c] = ""
    d.to_csv(OUT / "comparacao_genai.csv", index=False, encoding="utf-8")

    ok = d[d["erro"] == ""]
    res = ok.groupby("modelo").agg(codigo=("codigo", "first"), mensagens=("texto", "size"), custo_medio_usd=("custo_usd", "mean"),
                                   tokens_saida_medio=("tokens_saida", "mean"), segundos_medio=("segundos", "mean"),
                                   checagens_ok=("checagens_ok", "sum"), checagens_total=("checagens_total", "sum"))
    res["erros"] = d.groupby("modelo")["erro"].apply(lambda s: (s != "").sum())
    # mensagem que não saiu conta como reprovada em todas as checagens (5 por mensagem)
    res["checagens_total"] = res["checagens_total"] + res["erros"] * 5
    res["pct_checagens"] = res["checagens_ok"] / res["checagens_total"] * 100
    res["passa_100pct"] = (res["pct_checagens"] == 100) & (res["erros"] == 0)
    notas = ok[["modelo", "nota_rogerio", "nota_marcos"]].replace("", pd.NA).dropna()
    if len(notas):
        notas = notas.assign(m=(notas["nota_rogerio"].astype(float) + notas["nota_marcos"].astype(float)) / 2)
        res["nota_media"] = notas.groupby("modelo")["m"].mean().round(2)
        res["passa_regra"] = res["passa_100pct"] & (res["nota_media"] >= 4)
    else:
        res["nota_media"] = ""
    res = res.sort_values("custo_medio_usd")
    res.to_csv(OUT / "comparacao_genai_resumo.csv", encoding="utf-8")
    print(res.to_string())

    cega = ok.sample(frac=1, random_state=SEMENTE).reset_index(drop=True)
    L = ["# Comparação cega das mensagens de GenAI · Esporádico", "",
         "Dê uma nota de **1 a 5** a cada mensagem, pensando no briefing do Esporádico (tom de parceiro de treino, "
         "uma ação só, sem pressão, sem preço, sem dias em número, assinada pela Vitaliza). O código esconde o modelo; "
         "**não abra o `comparacao_genai.csv` antes de dar as notas**: ele tem o gabarito.", "",
         "**Regra de escolha, fixada antes do resultado:** o modelo mais barato que passe em 100% das checagens "
         "automáticas e tenha nota média ≥ 4.", "",
         "| # | Código | Cliente | Variante | Mensagem | Nota Rogerio | Nota Marcos |", "| --: | :-- | :-- | :-- | :-- | :-- | :-- |"]
    for i, r in cega.iterrows():
        txt = r["texto"].replace("|", "\\|").replace("\n", " ")
        L.append(f"| {i + 1} | {r['codigo']} | {r['user_id']} | {r['variante']} | {txt} |  |  |")
    (OUT / "comparacao_genai_cega.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("gravado: comparacao_genai.csv, comparacao_genai_resumo.csv, comparacao_genai_cega.md")


if __name__ == "__main__":
    main()
