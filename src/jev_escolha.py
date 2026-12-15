"""Escolha da mensagem pelo Jev (TypeSafe, via OpenRouter) dentro do banco aprovado.

Divisão de trabalho:
- O CÓDIGO aplica as regras de negócio: persona, ação (Caminho A ou B), variante do teste e plano filtram os
  candidatos. Parado, abaixo do corte e fora da janela não recebem nada.
- O JEV decide qual texto do banco encaixa melhor no assinante (tipo de treino preferido, tempo de casa e tom da
  persona), com probabilidade por opção e confiança. Ele não escreve nada.
- Com confiança abaixo de 0,6, vale a regra por chave (mesmo tipo de treino e tempo de casa), e o app mostra isso.

Para o Jev vão só dados pseudonimizados do perfil (persona, segmento, score, corte, ação, tipo de treino, tempo de
casa em faixa) e os textos do banco. Nada de nome, contato, saúde ou user_id.
"""
from __future__ import annotations

import json
import os
import time
from functools import lru_cache

import httpx

import genai
from vitaliza_modelo import RAIZ

URL = "https://openrouter.ai/api/alpha/decisions"
MODELO = "typesafe/jev-1.13"
CONF_MIN = 0.6
ARQ_BANCO = RAIZ / "saidas" / "modelo" / "banco_mensagens.json"

INSTRUCOES = (
    "`cliente` describes a fitness-app subscriber who will receive one retention message. Every option is a "
    "pre-approved message in Brazilian Portuguese. Pick the option that best fits this subscriber: it should match "
    "the preferred workout type in `cliente.tipo_treino` (outdoor = 'ar livre'; indoor = 'ambiente fechado'; no "
    "preference = generic workout), match the time as a member in `cliente.tempo_casa` when the message mentions it, "
    "and suit the persona in `cliente.persona`. Prefer a message that mentions nothing false about the subscriber over "
    "one that mentions a wrong workout type or a wrong time as a member."
)


@lru_cache(maxsize=1)
def banco() -> dict:
    return json.loads(ARQ_BANCO.read_text(encoding="utf-8"))


def tem_banco() -> bool:
    return ARQ_BANCO.exists()


def candidatos(ctx: dict, variante: str | None) -> list[dict]:
    """Regras de negócio no código: só o que vale para esta persona, ação, variante e plano."""
    caminho_a = ctx["acao"].startswith("Caminho A")
    out = []
    for m in banco()["mensagens"]:
        if not m["checagens_ok"] or m["persona"] != ctx["persona"] or m["acao"] != ctx["acao"]:
            continue
        if caminho_a and m["plano"] != ctx["plano"]:
            continue
        if m["variante"] and variante and m["variante"] != variante:
            continue
        out.append(m)
    return out


def regra_por_chave(ctx: dict, cands: list[dict]) -> dict | None:
    """Plano B sem IA: mesmo tipo de treino e mesmo tempo de casa; depois, só o tipo de treino."""
    for chave in [("tipo_treino", "tempo_casa"), ("tipo_treino",)]:
        achou = [m for m in cands if all(m[k] == ctx[k] for k in chave)]
        if achou:
            return achou[0]
    return cands[0] if cands else None


def estado(ctx: dict) -> dict:
    campos = ["persona", "segmento", "score", "corte", "acao", "tipo_treino", "tempo_casa", "tempo_sem_treino"]
    return {"cliente": {k: ctx[k] for k in campos}}


def escolher(c: dict, variante: str = "A") -> dict:
    """Devolve a mensagem escolhida, quem decidiu (Jev ou regra), a confiança e o custo."""
    ctx = genai.contexto(c)
    var = variante if ctx["persona"].startswith("Esporádico") and ctx["acao"].startswith("Caminho B") else None
    cands = candidatos(ctx, var)
    regra = regra_por_chave(ctx, cands)
    base = {"contexto": ctx, "variante": var, "n_candidatos": len(cands), "estado": estado(ctx),
            "regra_id": regra["id"] if regra else None, "custo_usd": 0.0, "ms": 0, "probabilidades": {}}
    if not cands:
        return {**base, "mensagem": None, "quem_decidiu": "nenhum candidato no banco", "confianca": None}
    if len(cands) == 1:
        return {**base, "mensagem": cands[0], "quem_decidiu": "regra (um único candidato)", "confianca": None}

    chave = os.getenv("OPENROUTER_API_KEY")
    if not chave:
        raise RuntimeError("Falta OPENROUTER_API_KEY no .env da raiz do projeto.")
    pergunta = {"melhor": {"type": "choice", "instructions": INSTRUCOES, "criteria": {m["id"]: m["texto"] for m in cands}}}
    t0 = time.perf_counter()
    r = httpx.post(URL, timeout=60, headers={"Authorization": f"Bearer {chave}", "X-Title": "Vitaliza Grupo 2 - Jev"},
                   json={"model": MODELO, "state": base["estado"], "questions": pergunta})
    ms = round((time.perf_counter() - t0) * 1000)
    if r.status_code != 200:
        raise RuntimeError(f"Jev respondeu {r.status_code}: {r.text[:300]}")
    j = r.json()
    a = j["answers"]["melhor"]
    if a.get("type") != "choice":
        raise RuntimeError(f"Jev recusou a pergunta: {json.dumps(a)[:300]}")
    por_id = {m["id"]: m for m in cands}
    conf = a["confidence"]
    if conf >= CONF_MIN:
        msg, quem = por_id[a["choice"]], "Jev"
    else:
        msg, quem = regra, f"regra por chave (Jev indeciso: preferia {a['choice']} com confiança {conf:.2f})"
    probs = dict(sorted(a["probabilities"].items(), key=lambda kv: -kv[1]))
    return {**base, "mensagem": msg, "quem_decidiu": quem, "confianca": conf, "jev_escolha": a["choice"],
            "probabilidades": probs, "custo_usd": j.get("usage", {}).get("cost"), "ms": ms, "modelo_jev": j.get("model")}
