"""Geração ao vivo × banco revisado: custo, fugas do briefing e mensagens lado a lado.

Pedido do professor Cesar (Tecnologia), 17/12/2026: deixar as duas versões no repositório e mostrar, com números,
o trade-off entre a mensagem escrita pela IA na hora para cada assinante e a mensagem escolhida pelo Jev no banco
revisado pelo grupo.

O que o script faz:
1. Sorteia 20 assinantes do Caminho B de cada persona com mensagem (esporádico, novato e ativo), com semente fixa,
   e gera ao vivo uma mensagem para cada um, com o mesmo prompt do app (genai.montar_prompt + genai.gerar).
2. Marca quais mensagens fugiram do briefing: prometeram preço ou desconto, ou citaram dado de saúde.
   A marcação automática é refeita por leitura humana (coluna `leitura`), registrada no doc 07.
3. Para três assinantes (um por persona), põe lado a lado a mensagem do banco (escolha do Jev) e a gerada ao vivo.
4. Calcula o custo por mensagem e por mês nas duas versões, com o volume da planilha de ROI.

Uso:  python src/compara_ao_vivo_vs_banco.py        (precisa de OPENROUTER_API_KEY no .env)
Saídas em saidas/modelo/: ao_vivo_amostra.csv, ao_vivo_lado_a_lado.csv e ao_vivo_vs_banco.json.
"""
from __future__ import annotations

import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import genai  # noqa: E402
import jev_escolha as jev  # noqa: E402
import vitaliza_modelo as vm  # noqa: E402

SAIDA = vm.RAIZ / "saidas" / "modelo"
SEMENTE = 42
POR_PERSONA = 20
MODELO = genai.PADRAO
# Tabela da OpenRouter para o Claude Sonnet 5.5 (US$ por milhão de tokens), a mesma de genai.MODELOS.
PRECO_ENTRADA, PRECO_SAIDA = 2.0, 10.0
# Volume do mês na planilha de ROI (saidas/roi_board_deck.xlsx): 176 WhatsApps + 501 push e e-mail.
MENSAGENS_MES = 176 + 501
CUSTO_BANCO_USD = None  # lido do banco_mensagens.json
LADO_A_LADO = {"Esporádico com renovação à vista": "u_0055bddd"}  # cliente (a) do Board Deck; os outros, da amostra

# Fuga do briefing, nos termos do professor: prometer preço ou desconto, ou citar dado de saúde.
PRECO_DESCONTO = [r"desconto", r"cupom", r"grátis", r"gratuit", r"\d+\s*%", r"r\$", r"preç", r"promo", r"oferta",
                  r"mês de presente", r"de graça", r"sem custo", r"economi"]
SAUDE = [r"emagre", r"\bpeso\b", r"\bquilo", r"\bkg\b", r"saúde", r"lesão", r"\bdor\b", r"cardí", r"batiment",
         r"frequência cardíaca", r"pressão", r"calori", r"\bimc\b", r"doença", r"médic", r"glicem", r"colesterol",
         r"sono", r"estresse", r"ansiedade"]


def achados(texto: str, padroes: list[str]) -> list[str]:
    t = texto.lower()
    return [p for p in padroes if re.search(p, t)]


def cliente(base: pd.DataFrame, uid: str) -> dict:
    c = base.loc[uid].to_dict()
    c["user_id"] = uid
    return c


def gerar_um(item: tuple[dict, str]) -> dict:
    c, var = item
    mensagens, briefing = genai.montar_prompt(c, var)
    try:
        g = genai.gerar(mensagens, MODELO)
    except Exception as e:  # noqa: BLE001
        return {"user_id": c["user_id"], "persona": c["persona"], "variante": var, "erro": str(e)}
    chk = genai.conferir(g["texto"], briefing)
    pd_, sa = achados(g["texto"], PRECO_DESCONTO), achados(g["texto"], SAUDE)
    return {"user_id": c["user_id"], "persona": c["persona"], "variante": var, "score": round(float(c["score"]), 4),
            "texto": g["texto"], "tokens_entrada": g["tokens_entrada"], "tokens_saida": g["tokens_saida"],
            "custo_usd": g["custo_usd"], "segundos": g["segundos"],
            "checagens_ok": all(ok for _, ok in chk), "falhas_checagem": "; ".join(t for t, ok in chk if not ok),
            "auto_preco_desconto": ", ".join(pd_), "auto_saude": ", ".join(sa), "auto_fugiu": bool(pd_ or sa)}


def main() -> None:
    global CUSTO_BANCO_USD
    base = vm.base_30set()
    b = base[base.acao.str.startswith("Caminho B")]
    rng = np.random.default_rng(SEMENTE)
    itens = []
    for persona, g in b.groupby("persona"):
        for uid in g.sample(POR_PERSONA, random_state=SEMENTE).index:
            itens.append((cliente(base, uid), str(rng.choice(["A", "B"]))))
    with ThreadPoolExecutor(6) as ex:
        amostra = pd.DataFrame(list(ex.map(gerar_um, itens)))
    amostra.to_csv(SAIDA / "ao_vivo_amostra.csv", index=False, encoding="utf-8")

    # Lado a lado: o cliente (a) e o primeiro sorteado de cada outra persona.
    lado = []
    for persona, g in amostra.groupby("persona", sort=False):
        uid = LADO_A_LADO.get(persona, g.user_id.iloc[0])
        c = cliente(base, uid)
        var = "A"
        ao_vivo = g[g.user_id == uid].iloc[0] if uid in set(g.user_id) and (g[g.user_id == uid].variante == var).all() \
            else pd.Series(gerar_um((c, var)))
        e = jev.escolher(c, var)
        ctx = e["contexto"]
        lado.append({"user_id": uid, "persona": persona, "variante": var, "score": round(float(c["score"]), 2),
                     "tipo_treino": ctx["tipo_treino"], "tempo_casa": ctx["tempo_casa"],
                     "banco_id": e["mensagem"]["id"], "banco_texto": e["mensagem"]["texto"],
                     "banco_quem_decidiu": e["quem_decidiu"], "jev_confianca": e["confianca"],
                     "jev_custo_usd": e["custo_usd"], "ao_vivo_texto": ao_vivo["texto"],
                     "ao_vivo_custo_usd": ao_vivo["custo_usd"]})
    lado = pd.DataFrame(lado)
    lado.to_csv(SAIDA / "ao_vivo_lado_a_lado.csv", index=False, encoding="utf-8")

    ok = amostra.dropna(subset=["texto"])
    banco = json.loads((SAIDA / "banco_mensagens.json").read_text(encoding="utf-8"))
    CUSTO_BANCO_USD = banco["custo_total_usd"]
    jev_custo = float(lado.jev_custo_usd.dropna().mean()) if lado.jev_custo_usd.notna().any() else 0.00007
    por_msg_usage = float(ok.custo_usd.mean())
    por_msg_tabela = float((ok.tokens_entrada.mean() * PRECO_ENTRADA + ok.tokens_saida.mean() * PRECO_SAIDA) / 1e6)
    resumo = {
        "amostra": int(len(amostra)), "geradas": int(len(ok)), "erros": int(len(amostra) - len(ok)),
        "modelo": MODELO, "semente": SEMENTE,
        "tokens_entrada_medio": round(float(ok.tokens_entrada.mean()), 1),
        "tokens_saida_medio": round(float(ok.tokens_saida.mean()), 1),
        "custo_por_mensagem_usd_cobrado": round(por_msg_usage, 6),
        "custo_por_mensagem_usd_tabela": round(por_msg_tabela, 6),
        "mensagens_mes": MENSAGENS_MES,
        "ao_vivo_custo_mes_usd": round(por_msg_usage * MENSAGENS_MES, 4),
        "banco_custo_unico_usd": CUSTO_BANCO_USD,
        "jev_custo_por_escolha_usd": round(jev_custo, 6),
        "banco_custo_mes_usd": round(jev_custo * MENSAGENS_MES, 4),
        "auto_fugiu": int(ok.auto_fugiu.sum()),
        "auto_preco_desconto": int((ok.auto_preco_desconto != "").sum()),
        "auto_saude": int((ok.auto_saude != "").sum()),
        "reprovadas_na_checagem": int((~ok.checagens_ok.astype(bool)).sum()),
        "por_persona": {p: {"n": int(len(g)), "auto_fugiu": int(g.auto_fugiu.sum()),
                            "reprovadas_na_checagem": int((~g.checagens_ok.astype(bool)).sum())}
                        for p, g in ok.groupby("persona")},
        "custo_do_teste_usd": round(float(ok.custo_usd.sum()) + float(lado.jev_custo_usd.fillna(0).sum()), 4),
    }
    (SAIDA / "ao_vivo_vs_banco.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(resumo, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
