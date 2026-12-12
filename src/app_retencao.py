import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", app_title="Vitaliza · Retenção com IA")


@app.cell(hide_code=True)
def _():
    import json
    import os
    import sys
    from datetime import datetime
    from pathlib import Path

    import marimo as mo
    import pandas as pd

    _src = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd() / "src"
    sys.path.insert(0, str(_src))
    import briefings
    import genai
    import vitaliza_modelo as vm
    return briefings, datetime, genai, json, mo, os, pd, vm


@app.cell(hide_code=True)
def _(os, pd, vm):
    base = vm.base_30set()
    tres = pd.read_csv(vm.RAIZ / "saidas" / "modelo" / "tres_clientes.csv")
    LOG = vm.RAIZ / "saidas" / "modelo" / "mensagens_geradas.jsonl"
    INICIAL = os.getenv("VITALIZA_CLIENTE", tres["user_id"].iloc[0])
    AUTO = os.getenv("VITALIZA_GERAR") == "1"
    pac = vm.pacote()
    return AUTO, INICIAL, LOG, base, pac, tres


@app.cell(hide_code=True)
def _(mo, pac):
    mo.vstack([
        mo.md("# Vitaliza · Retenção com IA"),
        mo.md(
            "Escolha um assinante. O **modelo de churn** (Random Forest do Grupo 2) diz o risco e a ação; "
            "a **IA generativa** escreve a mensagem de retenção seguindo o briefing de 7 campos daquela persona. "
            f"Cortes: **{pac['corte_esporadicos']:.2f}** para Esporádicos e **{pac['corte_geral']:.2f}** para as demais personas. "
            "Pagantes parados nunca recebem contato. O Caminho B não leva oferta: esporádico por WhatsApp, novato por push de desafio, ativo por push e e-mail.".replace("0.", "0,")
        ),
        mo.callout(mo.md("**Briefing do Esporádico:** a versão da trilha de Negócios (Board Deck, `board-deck-v1`). "
                         "Os briefings de Novato e Ativo seguem provisórios. O texto gerado é um rascunho para revisão humana "
                         "(as primeiras 50 mensagens passam por revisão antes do disparo) e não é enviado a ninguém."), kind="info"),
    ])
    return


@app.cell(hide_code=True)
def _(INICIAL, mo, tres):
    modo = mo.ui.radio(options=["Os três clientes do Board Deck", "Buscar na base de 30/09", "Simular um cliente"],
                       value="Os três clientes do Board Deck" if INICIAL in set(tres["user_id"]) else "Buscar na base de 30/09",
                       label="**1 · Como escolher o assinante**", inline=True)
    _rot = {r.user_id: f"{r.caso} {r.persona} · score {r.score_m2:.2f} · {r.leitura}".replace("0.", "0,") for r in tres.itertuples()}
    escolha_tres = mo.ui.dropdown(options={v: k for k, v in _rot.items()},
                                  value=_rot.get(INICIAL, list(_rot.values())[0]), label="Cliente")
    persona_f = mo.ui.dropdown(options=["Todas", "Esporádico com renovação à vista", "Ativo regular", "Novato recém-chegado", "Pagante parado"],
                               value="Esporádico com renovação à vista", label="Persona")
    so_acima = mo.ui.checkbox(value=True, label="Só quem está acima do corte")
    return escolha_tres, modo, persona_f, so_acima


@app.cell(hide_code=True)
def _(INICIAL, base, mo, persona_f, so_acima):
    _b = base if persona_f.value == "Todas" else base[base["persona"] == persona_f.value]
    if so_acima.value:
        _b = _b[_b["acima_corte"]]
    _b = _b.sort_values("score", ascending=False).head(300)
    _ops = {f"{u} · score {r.score:.2f} · {r.plano} · {int(r.dias_sem_treino)} dias sem treino": u for u, r in _b.iterrows()}
    _ini = next((k for k, v in _ops.items() if v == INICIAL), next(iter(_ops), None))
    escolha_base = mo.ui.dropdown(options=_ops, value=_ini, label=f"Assinante ({len(_b):,} na lista, maior score primeiro)".replace(",", "."))
    return (escolha_base,)


@app.cell(hide_code=True)
def _(mo):
    sim = mo.ui.dictionary({
        "segmento": mo.ui.dropdown(["Esporádicos", "Novatos", "Ativos ao ar livre", "Ativos em ambiente fechado", "Parados"], value="Esporádicos", label="Segmento"),
        "plano": mo.ui.radio(["anual", "mensal"], value="anual", label="Plano", inline=True),
        "canal": mo.ui.dropdown(["app_store", "google_play", "web_cartao", "web_pix"], value="app_store", label="Canal de cobrança"),
        "treinos_semana": mo.ui.slider(0, 7, step=0.1, value=0.5, label="Treinos por semana (12 semanas)", show_value=True),
        "dias_sem_treino": mo.ui.slider(0, 120, step=1, value=20, label="Dias sem treinar", show_value=True),
        "tempo_casa_dias": mo.ui.slider(0, 1500, step=10, value=600, label="Tempo de casa (dias)", show_value=True),
        "pct_ar_livre": mo.ui.slider(0, 1, step=0.05, value=0.6, label="Fração de treinos ao ar livre", show_value=True),
        "sessoes_app_mes": mo.ui.slider(0, 40, step=1, value=5, label="Aberturas do app por mês", show_value=True),
        "relogio": mo.ui.checkbox(value=True, label="Relógio conectado"),
        "indicacao": mo.ui.checkbox(value=False, label="Veio por indicação"),
        "renov_desligada": mo.ui.checkbox(value=False, label="Já desligou a renovação automática"),
    })
    return (sim,)


@app.cell(hide_code=True)
def _(escolha_base, escolha_tres, mo, modo, persona_f, sim, so_acima):
    if modo.value == "Os três clientes do Board Deck":
        _ctl = escolha_tres
    elif modo.value == "Buscar na base de 30/09":
        _ctl = mo.vstack([mo.hstack([persona_f, so_acima], justify="start"), escolha_base])
    else:
        _ctl = mo.vstack([mo.md("Mexa nas variáveis e veja o score mudar. Cliente hipotético, que pode sair nos próximos 60 dias."),
                          mo.hstack([sim["segmento"], sim["plano"], sim["canal"]], justify="start"),
                          mo.hstack([sim["treinos_semana"], sim["dias_sem_treino"]], justify="start"),
                          mo.hstack([sim["tempo_casa_dias"], sim["pct_ar_livre"], sim["sessoes_app_mes"]], justify="start"),
                          mo.hstack([sim["relogio"], sim["indicacao"], sim["renov_desligada"]], justify="start")])
    mo.vstack([modo, _ctl])
    return


@app.cell(hide_code=True)
def _(base, escolha_base, escolha_tres, modo, pd, sim, vm):
    if modo.value == "Simular um cliente":
        _d = pd.DataFrame([{**sim.value, "treinou_12s": sim.value["treinos_semana"] > 0, "podia_sair_janela": True}])
        _d["pct_ar_livre"] = _d["pct_ar_livre"].where(_d["treinou_12s"])
        cliente = vm.prever(_d).iloc[0].to_dict()
        cliente["user_id"] = "simulado"
    else:
        _u = escolha_tres.value if modo.value == "Os três clientes do Board Deck" else escolha_base.value
        cliente = base.loc[_u].to_dict()
        cliente["user_id"] = _u
    return (cliente,)


@app.cell(hide_code=True)
def _(cliente, mo):
    _s, _c = cliente["score"], cliente["corte"]
    _cor = "#d6453d" if _s >= _c else "#2f7d4f"
    _barra = mo.Html(f"""
    <div style="margin:6px 0 2px 0;font-size:13px;color:#555">Score de churn (0 = fica, 1 = sai) e o corte da persona</div>
    <div style="position:relative;height:18px;background:#eee;border-radius:9px;max-width:560px">
      <div style="width:{_s*100:.1f}%;height:18px;background:{_cor};border-radius:9px"></div>
      <div style="position:absolute;left:{_c*100:.1f}%;top:-4px;height:26px;border-left:3px dashed #222"></div>
    </div>""")
    _dentro = "acima do corte" if cliente["acima_corte"] else ("acima do corte, mas sem contato" if cliente["persona"] == "Pagante parado" and _s >= _c else "abaixo do corte")
    _pct = cliente["pct_ar_livre"]
    _vars = {
        "Assinante": cliente["user_id"], "Persona": cliente["persona"], "Segmento": cliente["segmento"],
        "Plano": cliente["plano"], "Canal de cobrança": cliente["canal"],
        "Treinos por semana (12 semanas)": f"{cliente['treinos_semana']:.1f}", "Dias sem treinar": int(cliente["dias_sem_treino"]),
        "Tempo de casa (dias)": int(cliente["tempo_casa_dias"]),
        "Treinos ao ar livre": "—" if _pct != _pct or _pct is None else f"{_pct:.0%}",
        "Aberturas do app por mês": f"{cliente['sessoes_app_mes']:.0f}",
        "Relógio conectado": "sim" if cliente["relogio"] else "não", "Veio por indicação": "sim" if cliente["indicacao"] else "não",
        "Renovação automática": "desligada" if cliente["renov_desligada"] else "ligada",
        "Pode sair nos próximos 60 dias": "sim" if cliente["podia_sair_janela"] else "não (anual no meio do contrato)",
    }
    mo.vstack([
        mo.md("## 2 · O que o modelo diz"),
        mo.hstack([mo.stat(f"{_s:.2f}".replace(".", ","), label="Score de churn", caption=_dentro),
                   mo.stat(f"{_c:.2f}".replace(".", ","), label="Corte da persona", caption="Esporádicos: maior recall com precisão ≥ 20% · demais 0,55"),
                   mo.stat(cliente["persona"], label="Persona"),
                   mo.stat(cliente["acao"].split(":")[0], label="Ação", caption=cliente["acao"].split(":")[-1].strip())], widths="equal"),
        _barra,
        mo.accordion({"Ver as variáveis do assinante que entram no modelo e no prompt": mo.ui.table(
            [{"variável": k, "valor": str(v)} for k, v in _vars.items()], selection=None, pagination=False)}),
    ])
    return


@app.cell(hide_code=True)
def _(briefings, mo):
    variante = mo.ui.radio(options={f"{k} · {v}": k for k, v in briefings.VARIANTES.items()},
                           value=f"A · {briefings.VARIANTES['A']}", label="Variante do teste (só Esporádico)", inline=False)
    return (variante,)


@app.cell(hide_code=True)
def _(cliente, genai, mo, variante):
    mensagens, briefing = genai.montar_prompt(cliente, variante.value)
    _b = briefing
    _tag = "🟠 PROVISÓRIO" if _b["provisorio"] else "🟢 versão de Negócios"
    _linhas = [("1. Segmento", _b["segmento"]), ("2. Objetivo", _b["objetivo"]), ("3. Canal e formato", _b["canal_formato"]),
               ("4. Tom", _b["tom"]), ("5. Dados permitidos", _b["dados_permitidos"]),
               ("6. O que nunca dizer", "; ".join(_b["nunca"])), ("7. Métrica e teste", _b["metrica_teste"])]
    mo.vstack([
        mo.md(f"## 3 · Briefing da persona · {_tag}"),
        mo.md(f"<small>Fonte: {_b['fonte']}</small>"),
        mo.md("\n".join(f"- **{a}:** {b}" for a, b in _linhas)),
    ])
    return briefing, mensagens


@app.cell(hide_code=True)
def _(genai, mo):
    modelo_ia = mo.ui.dropdown(options={v: k for k, v in genai.MODELOS.items()}, value=genai.MODELOS[genai.PADRAO], label="Modelo de IA (OpenRouter)")
    botao = mo.ui.run_button(label="✍️ Gerar mensagem", kind="success")
    return botao, modelo_ia


@app.cell(hide_code=True)
def _(botao, briefing, cliente, genai, mo, modelo_ia, variante):
    _avisos = []
    if cliente["persona"] == "Pagante parado":
        _avisos.append(mo.callout(mo.md("**Não acordar.** Pagante parado não recebe contato, mesmo com score alto. "
                                        "A campanha de agosto não mudou a saída desse grupo e o contato pode lembrá-lo de cancelar."), kind="danger"))
    elif briefing["tipo"] == "outro":
        _avisos.append(mo.callout(mo.md(f"**Sem mensagem.** {cliente['acao'].capitalize()}. O Caminho B só dispara com score "
                                        "acima do corte da persona e renovação ligada."), kind="neutral"))
    elif not genai.tem_chave():
        _avisos.append(mo.callout(mo.md("Falta a chave `OPENROUTER_API_KEY` no `.env` da raiz do projeto."), kind="danger"))
    mo.vstack([mo.md("## 4 · Mensagem gerada pela IA"), *_avisos,
               (mo.vstack([variante, mo.hstack([modelo_ia, botao], justify="start")]) if briefing["contexto"]["variante"]
                else mo.hstack([modelo_ia, botao], justify="start")) if not _avisos else mo.md("")])
    return


@app.cell(hide_code=True)
def _(AUTO, LOG, botao, briefing, cliente, datetime, genai, json, mensagens, mo, modelo_ia):
    mo.stop(cliente["persona"] == "Pagante parado" or briefing["tipo"] == "outro" or not genai.tem_chave())
    mo.stop(not (botao.value or AUTO), mo.md("_Clique em **Gerar mensagem** para chamar a IA com o prompt montado a partir deste assinante._"))
    with mo.status.spinner(title="A IA está escrevendo..."):
        try:
            gerado = genai.gerar(mensagens, modelo_ia.value)
            erro = None
        except Exception as e:  # noqa: BLE001
            gerado, erro = None, str(e)
    if gerado:
        with open(LOG, "a", encoding="utf-8") as _f:
            _f.write(json.dumps({"quando": datetime.now().isoformat(timespec="seconds"), "user_id": cliente["user_id"],
                                 "persona": cliente["persona"], "score": round(float(cliente["score"]), 4),
                                 "corte": float(cliente["corte"]), "acao": cliente["acao"], "provisorio": briefing["provisorio"],
                                 "variante": briefing["contexto"]["variante"],
                                 **gerado}, ensure_ascii=False) + "\n")
    return erro, gerado


@app.cell(hide_code=True)
def _(briefing, cliente, erro, gerado, mensagens, mo):
    mo.stop(erro is not None, mo.callout(mo.md(f"Erro ao chamar a IA: {erro}"), kind="danger"))
    _texto = (gerado["texto"].replace("{primeiro_nome}", "<b>{primeiro_nome}</b>")
              .replace("{link_treino}", '<span style="color:#0b6bcb;text-decoration:underline">{link_treino}</span>').replace("\n", "<br>"))
    _canal = cliente["acao"].split(":")[-1].strip()
    _bolha = mo.Html(f"""
    <div style="max-width:560px;background:#e7f7dc;border-radius:12px;padding:14px 16px;font-size:15px;line-height:1.45;
                box-shadow:0 1px 2px rgba(0,0,0,.15)">{_texto}</div>""")
    _checks = genai.conferir(gerado["texto"], briefing)
    _custo = f"US$ {gerado['custo_usd']:.4f}" if gerado.get("custo_usd") is not None else "—"
    mo.vstack([
        mo.md(f"**Entrou no prompt:** persona **{cliente['persona']}** · score **{cliente['score']:.2f}** ".replace(".", ",") +
              f"(corte {cliente['corte']:.2f})".replace(".", ",") + f" · ação **{cliente['acao']}** · assinante `{cliente['user_id']}`"),
        mo.md(f"**Canal:** {_canal}" + (f" · **Variante:** {briefing['contexto']['variante']}" if briefing["contexto"]["variante"] else "")),
        _bolha,
        mo.md(f"<small>{gerado['modelo']} · {gerado['tokens_entrada']} tokens de entrada, {gerado['tokens_saida']} de saída · "
              f"{_custo} · {gerado['segundos']} s · briefing {'provisório' if briefing['provisorio'] else 'de Negócios'}</small>"),
        mo.md("**Checagem automática contra o briefing**"),
        mo.md("\n".join(f"- {'✅' if ok else '❌'} {t}" for t, ok in _checks)),
        mo.accordion({"Ver o prompt enviado à IA": mo.md(f"```text\n{mensagens[0]['content']}\n\n{mensagens[1]['content']}\n```")}),
    ])
    return


if __name__ == "__main__":
    app.run()
