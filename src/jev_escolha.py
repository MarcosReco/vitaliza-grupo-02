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
# Regra de fechamento do banco: fica no ar só o que TODOS os avaliadores aprovaram (Rogerio e Marcos, issue #5;
# 23 de 54 em 15/12/2026). VITALIZA_EXIGIR_REVISAO=0 volta a aceitar tudo que passou nas checagens automáticas.
EXIGIR_REVISAO = os.getenv("VITALIZA_EXIGIR_REVISAO", "1") != "0"
ORDEM_TEMPO = ["chegou há pouco", "há alguns meses com a gente", "há quase um ano com a gente",
               "há mais de um ano com a gente", "há bastante tempo com a gente"]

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


def aprovada(m: dict) -> bool:
    rev = m.get("revisao_humana")
    return isinstance(rev, dict) and bool(rev) and all(v == "aprovada" for v in rev.values())


def candidatos(ctx: dict, variante: str | None, exigir_revisao: bool | None = None) -> list[dict]:
    """Regras de negócio no código: só o que vale para esta persona, ação, variante e plano."""
    exigir_revisao = EXIGIR_REVISAO if exigir_revisao is None else exigir_revisao
    caminho_a = ctx["acao"].startswith("Caminho A")
    out = []
    for m in banco()["mensagens"]:
        if not m["checagens_ok"] or m.get("substituida") or m["persona"] != ctx["persona"] or m["acao"] != ctx["acao"]:
            continue
        if exigir_revisao and not aprovada(m):
            continue
        if caminho_a and m["plano"] != ctx["plano"]:
            continue
        if m["variante"] and variante and m["variante"] != variante:
            continue
        out.append(m)
    return out


def regra_por_chave(ctx: dict, cands: list[dict]) -> dict | None:
    """Plano B sem IA: o candidato mais próximo do perfil. Primeiro o mesmo tipo de treino; depois o tempo de casa
    mais perto (se a faixa exata foi reprovada, cai na vizinha); nunca falha enquanto houver candidato."""
    if not cands:
        return None
    pos = {t: i for i, t in enumerate(ORDEM_TEMPO)}
    alvo = pos.get(ctx["tempo_casa"], 2)
    return min(cands, key=lambda m: (m["tipo_treino"] != ctx["tipo_treino"], abs(pos.get(m["tempo_casa"], 2) - alvo), m["id"]))


def estado(ctx: dict) -> dict:
    campos = ["persona", "segmento", "score", "corte", "acao", "tipo_treino", "tempo_casa", "tempo_sem_treino"]
    return {"cliente": {k: ctx[k] for k in campos}}


def escolher(c: dict, variante: str = "A") -> dict:
    """Devolve a mensagem escolhida, quem decidiu (Jev ou regra), a confiança e o custo."""
    ctx = genai.contexto(c)
    var = variante if ctx["persona"] in genai.VARIANTES_POR_PERSONA and ctx["acao"].startswith("Caminho B") else None
    cands = candidatos(ctx, var)
    regra = regra_por_chave(ctx, cands)
    base = {"contexto": ctx, "variante": var, "n_candidatos": len(cands), "estado": estado(ctx),
            "regra_id": regra["id"] if regra else None, "custo_usd": 0.0, "ms": 0, "probabilidades": {}}
    if not cands:
        return {**base, "mensagem": None, "quem_decidiu": "nenhum candidato no banco", "confianca": None}
    if len(cands) == 1:
        return {**base, "mensagem": cands[0], "quem_decidiu": "regra (um único candidato)", "confianca": None}

    def sem_jev(motivo: str) -> dict:
        # O Jev não respondeu: vale a regra por chave, o texto aprovado mais próximo do perfil.
        return {**base, "mensagem": regra, "quem_decidiu": "regra por chave (Jev indisponível)", "confianca": None,
                "aviso": f"O Jev não respondeu ({motivo}). Decidiu a regra por chave: o texto aprovado mais próximo do perfil."}

    chave = os.getenv("OPENROUTER_API_KEY")
    if not chave:
        return sem_jev("falta a chave OPENROUTER_API_KEY no .env")
    pergunta = {"melhor": {"type": "choice", "instructions": INSTRUCOES, "criteria": {m["id"]: m["texto"] for m in cands}}}
    t0 = time.perf_counter()
    try:
        r = httpx.post(URL, timeout=60, headers={"Authorization": f"Bearer {chave}", "X-Title": "Vitaliza Grupo 2 - Jev"},
                       json={"model": MODELO, "state": base["estado"], "questions": pergunta})
    except httpx.HTTPError:
        return sem_jev(genai.motivo_falha(None))
    ms = round((time.perf_counter() - t0) * 1000)
    if r.status_code != 200:
        return sem_jev(genai.motivo_falha(r.status_code, r.text))
    j = r.json()
    a = j.get("answers", {}).get("melhor", {})
    if a.get("type") != "choice":
        return sem_jev("o Jev recusou a pergunta")
    por_id = {m["id"]: m for m in cands}
    conf = a["confidence"]
    if conf >= CONF_MIN:
        msg, quem = por_id[a["choice"]], "Jev"
    else:
        msg, quem = regra, f"regra por chave (Jev indeciso: preferia {a['choice']} com confiança {conf:.2f})"
    probs = dict(sorted(a["probabilities"].items(), key=lambda kv: -kv[1]))
    return {**base, "mensagem": msg, "quem_decidiu": quem, "confianca": conf, "jev_escolha": a["choice"],
            "probabilidades": probs, "custo_usd": j.get("usage", {}).get("cost"), "ms": ms, "modelo_jev": j.get("model")}
