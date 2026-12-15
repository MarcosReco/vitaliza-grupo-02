"""Gera, uma única vez, o banco de mensagens de retenção que o Jev usa para escolher.

Roda: .venv\\Scripts\\python src\\gera_banco.py [--modelo provedor/modelo]

Para cada combinação de persona, ação, variante do teste, tipo de treino preferido e tempo de casa, monta o
mesmo prompt do briefing (com segmento e score de um assinante típico daquela combinação), pede um texto à
OpenRouter e só guarda o que passa nas checagens automáticas (até 3 tentativas). O banco vai para
saidas/modelo/banco_mensagens.json, com a revisão humana marcada como pendente: o Rogerio e o Marcos aprovam o
banco uma vez, em vez de revisar mensagem por mensagem.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import genai  # noqa: E402
import vitaliza_modelo as vm  # noqa: E402

ARQ = vm.RAIZ / "saidas" / "modelo" / "banco_mensagens.json"
TIPOS = {"ar livre": 0.8, "fechado": 0.2, "sem preferência": -1.0}
TEMPOS = {"chegou há pouco": 45, "alguns meses": 150, "quase um ano": 300, "mais de um ano": 400, "bastante tempo": 600}
CORTE = {"Esporádico com renovação à vista": 0.40, "Novato recém-chegado": 0.55, "Ativo regular": 0.55}
ACAO_B = {"Esporádico com renovação à vista": "Caminho B: WhatsApp sem oferta", "Novato recém-chegado": "Caminho B: push de desafio",
          "Ativo regular": "Caminho B: push e e-mail"}
ACAO_A = "Caminho A: CS com oferta, no intervalo até a expiração"
SEGMENTO = {"Esporádico com renovação à vista": "Esporádicos", "Novato recém-chegado": "Novatos", "Ativo regular": "Ativos ao ar livre"}


def combinacoes() -> list[dict]:
    """Assinantes típicos de cada célula do banco (sintéticos: nenhum dado real de cliente)."""
    out = []
    def novo(persona, acao, variante, tipo, tempo, plano="anual"):
        return {"persona": persona, "acao": acao, "variante": variante, "tipo": tipo, "tempo": tempo, "plano": plano,
                "cliente": {"user_id": "tipico", "persona": persona, "segmento": SEGMENTO[persona], "score": CORTE[persona] + 0.15,
                            "corte": CORTE[persona], "acao": acao, "plano": plano, "tempo_casa_dias": TEMPOS[tempo],
                            "dias_sem_treino": 21 if persona.startswith("Esp") else 9, "pct_ar_livre": TIPOS[tipo], "relogio": False}}
    for v in ["A", "B"]:                                     # Esporádico: WhatsApp, 2 variantes do teste
        for t in TIPOS:
            for m in TEMPOS:
                out.append(novo("Esporádico com renovação à vista", ACAO_B["Esporádico com renovação à vista"], v, t, m))
    for t in TIPOS:                                          # Novato: push de desafio
        for m in ["chegou há pouco", "alguns meses"]:
            out.append(novo("Novato recém-chegado", ACAO_B["Novato recém-chegado"], None, t, m, "mensal"))
    for t in TIPOS:                                          # Ativo: push e e-mail
        for m in ["alguns meses", "quase um ano", "mais de um ano", "bastante tempo"]:
            out.append(novo("Ativo regular", ACAO_B["Ativo regular"], None, t, m))
    for p in CORTE:                                          # Caminho A: roteiro de CS por persona e plano
        for plano in ["anual", "mensal"]:
            out.append(novo(p, ACAO_A, None, "sem preferência", "quase um ano", plano))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--modelo", default=genai.PADRAO)
    args = ap.parse_args()
    if not genai.tem_chave():
        sys.exit("Falta OPENROUTER_API_KEY no .env.")
    itens, custo = [], 0.0
    for i, cmb in enumerate(combinacoes(), start=1):
        msgs, b = genai.montar_prompt(cmb["cliente"], cmb["variante"] or "A")
        for tentativa in range(1, 4):
            g = genai.gerar(msgs, args.modelo)
            custo += g["custo_usd"] or 0
            chk = genai.conferir(g["texto"], b)
            if all(ok for _, ok in chk):
                break
        aprovado = all(ok for _, ok in chk)
        itens.append({"id": f"m{i:02d}", "persona": cmb["persona"], "acao": cmb["acao"], "variante": cmb["variante"],
                      "tipo_treino": b["contexto"]["tipo_treino"], "tempo_casa": b["contexto"]["tempo_casa"], "plano": cmb["plano"],
                      "texto": g["texto"], "checagens_ok": aprovado, "falhas": [t for t, ok in chk if not ok],
                      "tentativas": tentativa, "custo_usd": g["custo_usd"], "revisao_humana": "pendente"})
        print(f"{itens[-1]['id']} {cmb['persona'][:10]:10s} {cmb['variante'] or '-'} {cmb['tipo']:16s} {cmb['tempo']:16s} "
              f"{'ok' if aprovado else 'REPROVADA'} ({tentativa} tent.)", flush=True)
    banco = {"gerado_em": datetime.now().isoformat(timespec="seconds"), "modelo": args.modelo,
             "briefing_esporadico": genai.BRIEFINGS["Esporádico com renovação à vista"]["fonte"],
             "custo_total_usd": round(custo, 4), "mensagens": itens}
    ARQ.write_text(json.dumps(banco, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"banco: {len(itens)} mensagens, {sum(m['checagens_ok'] for m in itens)} aprovadas nas checagens, US$ {custo:.4f} -> {ARQ}")


if __name__ == "__main__":
    main()
