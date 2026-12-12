"""Parte generativa do app: monta o prompt a partir do cliente e do briefing e chama a OpenRouter.

A chave fica só no `.env` da raiz do projeto (OPENROUTER_API_KEY). Para o prompt vão apenas dados
pseudonimizados: nada de nome, e-mail, idade ou cidade.
"""
from __future__ import annotations

import os
import re
import time

import httpx
from dotenv import load_dotenv

from briefings import BRIEFINGS, OFERTA, ROTEIRO_CS
from vitaliza_modelo import RAIZ

load_dotenv(RAIZ / ".env")

URL = "https://openrouter.ai/api/v1/chat/completions"
# Decisão de 12/12/2026: melhor qualidade de texto sem desprezar o custo. Padrão = Claude Sonnet 5.5.
MODELOS = {
    "anthropic/claude-sonnet-5.5": "Claude Sonnet 5.5 (padrão: melhor texto em português · US$ 2 / 10 por milhão)",
    "google/gemini-3.8-flash": "Gemini 3.8 Flash (US$ 0,83 / 4,12)",
    "openai/gpt-5.6-terra": "GPT-5.6 Terra (US$ 2 / 12)",
    "deepseek/deepseek-v4-pro": "DeepSeek V4 Pro (US$ 0,89 / 1,51)",
    "anthropic/claude-haiku-5.5": "Claude Haiku 5.5 (mais barato · US$ 0,10 / 0,50)",
}
PADRAO = "anthropic/claude-sonnet-5.5"


def tem_chave() -> bool:
    return bool(os.getenv("OPENROUTER_API_KEY"))


def contexto(c: dict) -> dict:
    """Variáveis do cliente que entram no prompt (dinâmicas)."""
    pct = c.get("pct_ar_livre")
    tipo = "sem treino nas últimas 12 semanas" if pct is None or pct != pct or pct < 0 else (
        "mais ao ar livre (corrida, pedal, caminhada)" if pct >= 0.5 else "mais em ambiente fechado (força, HIIT)")
    return {
        "user_id": c["user_id"], "persona": c["persona"], "segmento": c["segmento"],
        "score": round(float(c["score"]), 3), "corte": float(c["corte"]), "acao": c["acao"],
        "plano": c["plano"], "canal_cobranca": c["canal"], "tempo_casa_meses": int(c["tempo_casa_dias"] // 30),
        "treinos_semana": round(float(c["treinos_semana"]), 1), "dias_sem_treino": int(c["dias_sem_treino"]),
        "tipo_treino": tipo, "relogio": "sim" if c["relogio"] else "não",
        "oferta": OFERTA.get(c["plano"], ""),
    }


def montar_prompt(c: dict) -> tuple[list[dict], dict]:
    """Devolve as mensagens para a API e o briefing efetivo (com canal ajustado pela ação)."""
    ctx = contexto(c)
    b = dict(BRIEFINGS[ctx["persona"]])
    if ctx["acao"].startswith("Caminho A"):
        b.update(ROTEIRO_CS)
    elif ctx["acao"].startswith("rotina") or ctx["acao"].startswith("fora"):
        b["canal_formato"] = "Push de até 120 caracteres, sem oferta (contato de rotina, abaixo do corte)."
        ctx["oferta"] = "nenhuma (contato de rotina)"
    sistema = (
        "Você é redator de CRM da Vitaliza, um app de assinatura para quem treina. Escreve mensagens de retenção "
        "seguindo à risca o briefing de 7 campos. Responda só com o texto final da mensagem, pronto para envio, "
        "usando {primeiro_nome} no lugar do nome."
    )
    nunca = "\n".join(f"  - {n}" for n in b["nunca"])
    usuario = f"""BRIEFING ({'PROVISÓRIO' if b['provisorio'] else 'aprovado'})
1. Segmento: {b['segmento']}
2. Objetivo: {b['objetivo']}
3. Canal e formato: {b['canal_formato']}
4. Tom: {b['tom']}
5. Dados permitidos: {b['dados_permitidos']}
6. O que nunca dizer:
{nunca}
7. Métrica e teste: {b['metrica_teste']}

CLIENTE (uso interno: serve para calibrar a mensagem; os itens marcados [interno] nunca aparecem no texto)
- [interno] persona: {ctx['persona']} (segmento {ctx['segmento']})
- [interno] score de churn do modelo: {ctx['score']} (corte {ctx['corte']:.2f}) · ação: {ctx['acao']}
- [interno] dias sem treinar: {ctx['dias_sem_treino']} · treinos por semana nas últimas 12 semanas: {ctx['treinos_semana']}
- plano: {ctx['plano']} · tempo de casa: {ctx['tempo_casa_meses']} meses
- tipo de treino que mais faz: {ctx['tipo_treino']} · relógio conectado: {ctx['relogio']}
- oferta autorizada: {ctx['oferta']}

Escreva a mensagem."""
    return [{"role": "system", "content": sistema}, {"role": "user", "content": usuario}], {**b, "contexto": ctx}


PROIBIDOS = [r"\bscore\b", r"\brisco\b", r"probabilidade", r"\bmodelo\b", r"algoritmo", r"previs", r"cancel",
             r"esporádic", r"parad[oa]\b", r"persona", r"segmento", r"\bchurn\b", r"\d+\s*dias? sem trein"]


def conferir(texto: str, b: dict) -> list[tuple[str, bool]]:
    """Checagem automática do texto contra o briefing (não substitui a revisão humana)."""
    t = texto.lower()
    acao = b["contexto"]["acao"]
    limite = 450 if acao.startswith("Caminho B") else 900 if acao.startswith("Caminho A") else 120
    achados = [p for p in PROIBIDOS if re.search(p, t)]
    oferta = b["contexto"]["oferta"]
    itens = [
        (f"Nenhum termo proibido ({', '.join(achados) if achados else 'ok'})", not achados),
        (f"Tamanho: {len(texto)} caracteres (limite {limite})", len(texto) <= limite),
        ("Usa {primeiro_nome} no lugar do nome", "{primeiro_nome}" in texto),
    ]
    if oferta and not oferta.startswith("nenhuma"):
        chave = "1 mês" if "1 mês" in oferta else "30%"
        itens.append((f"Cita a oferta autorizada ({chave})", chave in texto))
    return itens


def gerar(mensagens: list[dict], modelo: str = PADRAO) -> dict:
    chave = os.getenv("OPENROUTER_API_KEY")
    if not chave:
        raise RuntimeError("Falta OPENROUTER_API_KEY no .env da raiz do projeto.")
    t0 = time.time()
    r = httpx.post(URL, timeout=90, headers={"Authorization": f"Bearer {chave}", "X-Title": "Vitaliza Grupo 2 - retencao"},
                   json={"model": modelo, "messages": mensagens, "temperature": 0.7, "max_tokens": 2500, "reasoning": {"effort": "low", "exclude": True},
                         "usage": {"include": True}})
    if r.status_code != 200:
        raise RuntimeError(f"OpenRouter respondeu {r.status_code}: {r.text[:300]}")
    j = r.json()
    u = j.get("usage", {})
    return {"texto": j["choices"][0]["message"]["content"].strip(), "modelo": j.get("model", modelo),
            "tokens_entrada": u.get("prompt_tokens"), "tokens_saida": u.get("completion_tokens"),
            "custo_usd": u.get("cost"), "segundos": round(time.time() - t0, 1)}
