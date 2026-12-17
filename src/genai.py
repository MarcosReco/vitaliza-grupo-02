"""Parte generativa do app: monta o prompt a partir do cliente e do briefing e chama a OpenRouter.

A chave fica só no `.env` da raiz do projeto (OPENROUTER_API_KEY). Para o prompt vão apenas dados
pseudonimizados e permitidos pelo briefing: nada de nome, e-mail, telefone, localização ou saúde.
"""
from __future__ import annotations

import os
import re
import time

import httpx
from dotenv import load_dotenv

from briefings import BRIEFINGS, OFERTA_CS, ROTEIRO_CS, VARIANTES, VARIANTES_POR_PERSONA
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


def _tempo_casa(dias: float) -> str:
    m = int(dias // 30)
    if m < 3:
        return "chegou há pouco"
    if m < 9:
        return "há alguns meses com a gente"
    if m < 15:
        return "há quase um ano com a gente" if m < 12 else "há mais de um ano com a gente"
    return "há bastante tempo com a gente"


def contexto(c: dict) -> dict:
    """Variáveis do cliente que entram no prompt (dinâmicas)."""
    pct = c.get("pct_ar_livre")
    tipo = "ainda sem preferência registrada" if pct is None or pct != pct or pct < 0 else (
        "ao ar livre (corrida, pedal, caminhada)" if pct >= 0.5 else "em ambiente fechado (força, funcional, yoga)")
    d = int(c["dias_sem_treino"])
    return {
        "user_id": c["user_id"], "persona": c["persona"], "segmento": c["segmento"],
        "score": round(float(c["score"]), 3), "corte": float(c["corte"]), "acao": c["acao"],
        "plano": c["plano"], "tempo_casa": _tempo_casa(float(c["tempo_casa_dias"])),
        "tempo_sem_treino": "treinou nos últimos dias" if d < 8 else ("faz um tempinho (acaba de cruzar a faixa de 8 a 10 dias)" if d <= 10 else "faz um tempinho"),
        "dias_sem_treino": d, "tipo_treino": tipo, "relogio": "sim" if c["relogio"] else "não",
    }


def montar_prompt(c: dict, variante: str = "A") -> tuple[list[dict], dict]:
    """Devolve as mensagens para a API e o briefing efetivo (com canal ajustado pela ação)."""
    ctx = contexto(c)
    b = dict(BRIEFINGS[ctx["persona"]])
    b["tipo"] = "B" if ctx["acao"].startswith("Caminho B") else "A" if ctx["acao"].startswith("Caminho A") else "outro"
    oferta = "nenhuma: o Caminho B não leva cupom, desconto nem preço"
    if b["tipo"] == "A":
        b.update(ROTEIRO_CS)
        oferta = OFERTA_CS.get(ctx["plano"], "")
        # O roteiro de CS é para quem já desligou a renovação e leva a oferta do plano: as proibições de falar em
        # desconto, renovação e cancelamento valem para a mensagem automática do Caminho B, não para o CS.
        b["nunca"] = [n for n in b["nunca"] if not re.search(r"desconto|cupom|cancelamento|renovação|preço", n)] + [
            "qualquer oferta diferente da autorizada para o plano", "pressão para decidir na hora"]
    elif b["tipo"] == "outro":
        b["canal_formato"] = "Nenhuma mensagem do Caminho B (abaixo do corte ou fora da janela)."
    ctx["oferta"] = oferta
    esporadico_b = ctx["persona"].startswith("Esporádico") and b["tipo"] == "B"
    ativo_b = ctx["persona"].startswith("Ativo") and b["tipo"] == "B"
    vars_persona = VARIANTES_POR_PERSONA.get(ctx["persona"]) if b["tipo"] == "B" else None
    ctx["variante"] = vars_persona[variante] if vars_persona else None
    formato = (" Para este canal, responda exatamente em três linhas: 'PUSH: <texto do push>', 'ASSUNTO: <assunto do "
               "e-mail>' e 'E-MAIL: <corpo do e-mail, assinado pela Vitaliza>'. Não escreva descadastro: o link vai no rodapé da "
               "ferramenta de e-mail." if ativo_b else "")
    sistema = (
        "Você é redator de CRM da Vitaliza, um app de assinatura para quem treina. Escreve mensagens de retenção "
        "seguindo à risca o briefing de 7 campos. Responda só com o texto final, pronto para envio, usando "
        "{primeiro_nome} no lugar do nome" + (" e {link_treino} no lugar do link" if esporadico_b else "") + ". "
        "Prazos do briefing (7 ou 14 dias) são a janela da métrica: nunca escreva número de dias no texto." + formato
    )
    nunca = "\n".join(f"  - {n}" for n in b["nunca"])
    linhas_cliente = [
        f"- [interno, só para o tom] persona: {ctx['persona']} (segmento {ctx['segmento']}) · score de churn {ctx['score']} (corte {ctx['corte']:.2f}) · ação: {ctx['acao']}",
        f"- [interno] tempo sem treinar: {ctx['tempo_sem_treino']} (nunca em número no texto)",
        f"- tipo de treino preferido: {ctx['tipo_treino']}",
        f"- tempo de casa: {ctx['tempo_casa']}",
    ]
    if b["tipo"] == "A":
        linhas_cliente.append(f"- plano: {ctx['plano']} · oferta autorizada para o CS: {ctx['oferta']}")
    else:
        linhas_cliente.append(f"- oferta: {ctx['oferta']}")
    if ctx["variante"]:
        linhas_cliente.append(f"- variante do teste: {variante} · {ctx['variante']}")
    usuario = f"""BRIEFING ({'PROVISÓRIO' if b['provisorio'] else 'aprovado'} · fonte: {b['fonte']})
1. Segmento: {b['segmento']}
2. Objetivo: {b['objetivo']}
3. Canal e formato: {b['canal_formato']}
4. Tom: {b['tom']}
5. Dados permitidos: {b['dados_permitidos']}
6. O que nunca dizer:
{nunca}
7. Métrica e teste: {b['metrica_teste']}

CLIENTE (os itens marcados [interno] calibram o tom e nunca aparecem no texto)
{chr(10).join(linhas_cliente)}

Escreva a mensagem."""
    return [{"role": "system", "content": sistema}, {"role": "user", "content": usuario}], {**b, "contexto": ctx}


PROIBIDOS = [r"\bscore\b", r"\brisco\b", r"probabilidade", r"\bmodelo\b", r"algoritmo", r"previs", r"cancel",
             r"esporádic", r"\bparad[oa]s?\b", r"persona", r"segmento", r"\bchurn\b", r"\d+\s*dias?\b",
             r"emagre", r"\bpeso\b", r"última chance", r"só hoje"]
SEM_OFERTA = [r"desconto", r"cupom", r"grátis", r"gratuit", r"\d+\s*%", r"r\$", r"preç", r"renova", r"cobran", r"plano anual", r"plano mensal"]


def partes_ativo(texto: str) -> dict:
    """Separa a resposta do Ativo (push + e-mail) nas três partes: push, assunto e corpo."""
    out = {}
    for chave, rotulo in [("push", "PUSH"), ("assunto", "ASSUNTO"), ("email", "E-MAIL")]:
        m = re.search(rf"^\s*\**{rotulo}\**\s*:\s*(.+?)(?=^\s*\**(?:PUSH|ASSUNTO|E-MAIL)\**\s*:|\Z)", texto, re.S | re.M)
        out[chave] = m.group(1).strip() if m else ""
    return out


def conferir(texto: str, b: dict) -> list[tuple[str, bool]]:
    """Checagem automática do texto contra o briefing (não substitui a revisão humana)."""
    t = texto.lower()
    ctx = b["contexto"]
    proib = PROIBIDOS + (SEM_OFERTA if b["tipo"] == "B" else [])
    achados = [p for p in proib if re.search(p, t)]
    if ctx["persona"].startswith("Ativo") and b["tipo"] == "B":
        p = partes_ativo(texto)
        return [
            (f"Nenhum termo proibido ({', '.join(achados) if achados else 'ok'})", not achados),
            ("Tem as três partes: push, assunto e e-mail", all(p.values())),
            (f"Push: {len(p['push'])} caracteres (limite 120)", 0 < len(p["push"]) <= 120),
            (f"Assunto: {len(p['assunto'])} caracteres (limite 50)", 0 < len(p["assunto"]) <= 50),
            (f"E-mail: {len(p['email'])} caracteres (limite 400)", 0 < len(p["email"]) <= 400),
            ("Usa {primeiro_nome} no push", "{primeiro_nome}" in p["push"]),
            ("E-mail assinado pela Vitaliza", "vitaliza" in p["email"].lower()),
        ]
    esporadico_b = ctx["persona"].startswith("Esporádico") and b["tipo"] == "B"
    limite = 300 if esporadico_b else 900 if b["tipo"] == "A" else 120
    itens = [
        (f"Nenhum termo proibido ({', '.join(achados) if achados else 'ok'})", not achados),
        (f"Tamanho: {len(texto)} caracteres (limite {limite})", len(texto) <= limite),
        ("Usa {primeiro_nome} no lugar do nome", "{primeiro_nome}" in texto),
    ]
    if esporadico_b:
        itens.append(("Um único link ({link_treino})", texto.count("{link_treino}") == 1))
        itens.append(("Assinada pela Vitaliza", "vitaliza" in t))
    if b["tipo"] == "A":
        chave = "1 mês" if "1 mês" in ctx["oferta"] else "30%"
        itens.append((f"Cita a oferta autorizada para o CS ({chave})", chave in texto))
    return itens


def motivo_falha(status: int | None, corpo: str = "") -> str:
    """Traduz uma falha da OpenRouter numa frase curta, sem expor chave nem link da conta."""
    c = corpo.lower()
    if status is None:
        return "sem conexão com a OpenRouter"
    if status == 401:
        return "a chave da OpenRouter é inválida"
    if status in (402, 403) and ("limit" in c or "credit" in c):
        return "a chave da OpenRouter atingiu o limite de gastos"
    if status == 402:
        return "a conta da OpenRouter está sem crédito"
    if status == 429:
        return "a OpenRouter limitou o número de chamadas; tente em alguns segundos"
    return f"a OpenRouter respondeu {status}"


class FalhaIA(RuntimeError):
    """Falha ao chamar a OpenRouter, com o motivo já em português."""


# Modelos que raciocinam muito antes de responder precisam de mais tokens (o raciocínio conta no limite).
MAX_TOKENS = {"deepseek/deepseek-v4-pro": 3000}


def gerar(mensagens: list[dict], modelo: str = PADRAO) -> dict:
    chave = os.getenv("OPENROUTER_API_KEY")
    if not chave:
        raise FalhaIA("falta a chave OPENROUTER_API_KEY no .env da raiz do projeto")
    t0 = time.time()
    try:
        r = httpx.post(URL, timeout=180, headers={"Authorization": f"Bearer {chave}", "X-Title": "Vitaliza Grupo 2 - retencao"},
                       json={"model": modelo, "messages": mensagens, "temperature": 0.7, "max_tokens": MAX_TOKENS.get(modelo, 800),
                             "reasoning": {"effort": "low", "exclude": True}, "usage": {"include": True}})
    except httpx.HTTPError:
        raise FalhaIA(motivo_falha(None)) from None
    if r.status_code != 200:
        raise FalhaIA(motivo_falha(r.status_code, r.text))
    j = r.json()
    u = j.get("usage", {})
    escolha = j["choices"][0]
    texto = escolha["message"].get("content")
    if not texto:
        raise RuntimeError(f"{modelo} não devolveu texto (fim: {escolha.get('finish_reason')}); "
                           f"gastou {u.get('completion_tokens')} tokens, custo US$ {u.get('cost')}")
    return {"texto": texto.strip(), "modelo": j.get("model", modelo),
            "tokens_entrada": u.get("prompt_tokens"), "tokens_saida": u.get("completion_tokens"),
            "custo_usd": u.get("cost"), "segundos": round(time.time() - t0, 1)}
