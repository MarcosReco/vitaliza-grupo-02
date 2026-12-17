"""Gera, uma única vez, o banco de mensagens de retenção que o Jev usa para escolher.

Roda: .venv\\Scripts\\python src\\gera_banco.py [--modelo provedor/modelo]
      .venv\\Scripts\\python src\\gera_banco.py --persona "Ativo regular"   (refaz só o Caminho B dessa persona)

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
    for v in ["A", "B"]:                                     # Ativo: push e e-mail, 2 variantes (briefing de 15/12/2026)
        for t in TIPOS:
            for m in ["alguns meses", "quase um ano", "mais de um ano", "bastante tempo"]:
                out.append(novo("Ativo regular", ACAO_B["Ativo regular"], v, t, m))
    for p in CORTE:                                          # Caminho A: roteiro de CS por persona e plano
        for plano in ["anual", "mensal"]:
            out.append(novo(p, ACAO_A, None, "sem preferência", "quase um ano", plano))
    return out


def gerar_item(cmb: dict, mid: str, modelo: str) -> tuple[dict, float]:
    msgs, b = genai.montar_prompt(cmb["cliente"], cmb["variante"] or "A")
    custo = 0.0
    for tentativa in range(1, 4):
        g = genai.gerar(msgs, modelo)
        custo += g["custo_usd"] or 0
        chk = genai.conferir(g["texto"], b)
        if all(ok for _, ok in chk):
            break
    aprovado = all(ok for _, ok in chk)
    item = {"id": mid, "persona": cmb["persona"], "acao": cmb["acao"], "variante": cmb["variante"],
            "tipo_treino": b["contexto"]["tipo_treino"], "tempo_casa": b["contexto"]["tempo_casa"], "plano": cmb["plano"],
            "texto": g["texto"], "checagens_ok": aprovado, "falhas": [t for t, ok in chk if not ok],
            "tentativas": tentativa, "custo_usd": g["custo_usd"],
            "revisao_humana": {"Rogerio": "pendente", "Marcos": "pendente"} if aprovado else
                              {"Rogerio": "fora (reprovada nas checagens)", "Marcos": "fora (reprovada nas checagens)"}}
    print(f"{mid} {cmb['persona'][:10]:10s} {cmb['variante'] or '-'} {cmb['tipo']:16s} {cmb['tempo']:16s} "
          f"{'ok' if aprovado else 'REPROVADA'} ({tentativa} tent.)", flush=True)
    return item, custo


def refazer_persona(persona: str, modelo: str, motivo: str) -> None:
    """Gera de novo o Caminho B de uma persona (briefing mudou): as mensagens antigas ficam no banco, marcadas como
    substituídas, e as novas entram com ids novos e revisão humana pendente."""
    banco = json.loads(ARQ.read_text(encoding="utf-8"))
    acao = ACAO_B[persona]
    for m in banco["mensagens"]:
        if m["persona"] == persona and m["acao"] == acao and not m.get("substituida"):
            m["substituida"] = motivo
    prox = max(int(m["id"][1:]) for m in banco["mensagens"]) + 1
    custo = 0.0
    for cmb in [c for c in combinacoes() if c["persona"] == persona and c["acao"] == acao]:
        item, c = gerar_item(cmb, f"m{prox:02d}", modelo)
        banco["mensagens"].append(item); custo += c; prox += 1
    banco["custo_total_usd"] = round(banco["custo_total_usd"] + custo, 4)
    banco.setdefault("regeracoes", []).append({"quando": datetime.now().isoformat(timespec="seconds"), "persona": persona,
                                               "motivo": motivo, "modelo": modelo, "custo_usd": round(custo, 4)})
    ARQ.write_text(json.dumps(banco, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{persona}: US$ {custo:.4f} -> {ARQ}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--modelo", default=genai.PADRAO)
    ap.add_argument("--persona", help="refaz só o Caminho B desta persona e mantém o resto do banco")
    ap.add_argument("--motivo", default="briefing mudou")
    args = ap.parse_args()
    if not genai.tem_chave():
        sys.exit("Falta OPENROUTER_API_KEY no .env.")
    if args.persona:
        refazer_persona(args.persona, args.modelo, args.motivo)
        return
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
