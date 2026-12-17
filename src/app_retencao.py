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
    import jev_escolha as jev
    import vitaliza_modelo as vm
    return briefings, datetime, genai, jev, json, mo, os, pd, vm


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
            "o **Jev**, um modelo de decisão, escolhe a mensagem num **banco** que uma IA generativa escreveu a partir do briefing de 7 campos daquela persona; "
            "no passo 5, a **IA generativa** escreve ao vivo para o assinante, com o score e as variáveis dele no prompt. "
            f"Cortes: **{pac['corte_esporadicos']:.2f}** para Esporádicos e **{pac['corte_geral']:.2f}** para as demais personas. "
            "Pagantes parados nunca recebem contato. O Caminho B não leva oferta: esporádico por WhatsApp, novato por push de desafio, ativo por push e e-mail.".replace("0.", "0,")
        ),
        mo.callout(mo.md("**Briefings:** os do Esporádico, do Novato e do Ativo são da trilha de Negócios (`board-deck-v1`). "
                         "O banco de mensagens passa por revisão humana antes do primeiro disparo; o app não envia nada a ninguém."), kind="info"),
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
    busca_id = mo.ui.text(placeholder="ex.: u_0055bddd", label="ou digite o ID de qualquer assinante")
    return busca_id, escolha_tres, modo, persona_f, so_acima


@app.cell(hide_code=True)
def _(INICIAL, base, mo, pd, persona_f, so_acima):
    _b = base if persona_f.value == "Todas" else base[base["persona"] == persona_f.value]
    if so_acima.value:
        _b = _b[_b["acima_corte"]]
    # Só os 10 maiores scores, para demonstrar; qualquer outro assinante se abre pelo ID no campo ao lado.
    _b = _b.sort_values("score", ascending=False).head(10)
    if INICIAL in base.index and INICIAL not in _b.index:
        _b = pd.concat([base.loc[[INICIAL]], _b])
    _ops = {f"{u} · score {r.score:.2f} · {r.plano} · {int(r.dias_sem_treino)} dias sem treino": u for u, r in _b.iterrows()}
    _ini = next((k for k, v in _ops.items() if v == INICIAL), next(iter(_ops), None))
    escolha_base = mo.ui.dropdown(options=_ops, value=_ini, label="Assinante (10 maiores scores)")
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
def _(base, busca_id, escolha_base, escolha_tres, mo, modo, persona_f, sim, so_acima):
    if modo.value == "Os três clientes do Board Deck":
        _ctl = escolha_tres
    elif modo.value == "Buscar na base de 30/09":
        _id = busca_id.value.strip()
        _aviso = mo.md(f"<span style='color:#b54'>ID **{_id}** não está na base de 30/09; vale o assinante da lista.</span>") if _id and _id not in base.index else mo.md("")
        _ctl = mo.vstack([mo.hstack([persona_f, so_acima], justify="start"),
                          mo.hstack([escolha_base, busca_id], justify="start"), _aviso])
    else:
        _ctl = mo.vstack([mo.md("Mexa nas variáveis e veja o score mudar. Cliente hipotético, que pode sair nos próximos 60 dias."),
                          mo.hstack([sim["segmento"], sim["plano"], sim["canal"]], justify="start"),
                          mo.hstack([sim["treinos_semana"], sim["dias_sem_treino"]], justify="start"),
                          mo.hstack([sim["tempo_casa_dias"], sim["pct_ar_livre"], sim["sessoes_app_mes"]], justify="start"),
                          mo.hstack([sim["relogio"], sim["indicacao"], sim["renov_desligada"]], justify="start")])
    mo.vstack([modo, _ctl])
    return


@app.cell(hide_code=True)
def _(base, busca_id, escolha_base, escolha_tres, modo, pd, sim, vm):
    if modo.value == "Simular um cliente":
        _d = pd.DataFrame([{**sim.value, "treinou_12s": sim.value["treinos_semana"] > 0, "podia_sair_janela": True}])
        _d["pct_ar_livre"] = _d["pct_ar_livre"].where(_d["treinou_12s"])
        cliente = vm.prever(_d).iloc[0].to_dict()
        cliente["user_id"] = "simulado"
    else:
        _id = busca_id.value.strip()
        if modo.value == "Os três clientes do Board Deck":
            _u = escolha_tres.value
        else:
            _u = _id if _id in base.index else escolha_base.value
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
def _(briefings, cliente, mo):
    _v = briefings.VARIANTES_POR_PERSONA.get(cliente["persona"], briefings.VARIANTES)
    variante = mo.ui.radio(options={f"{k} · {v}": k for k, v in _v.items()},
                           value=f"A · {_v['A']}", label="Variante do teste A/B", inline=False)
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
def _(mo):
    botao = mo.ui.run_button(label="🎯 Escolher a mensagem com o Jev", kind="success")
    return (botao,)


@app.cell(hide_code=True)
def _(botao, briefing, cliente, genai, jev, mo, variante):
    _avisos = []
    if cliente["persona"] == "Pagante parado":
        _avisos.append(mo.callout(mo.md("**Não acordar.** Pagante parado não recebe contato, mesmo com score alto. "
                                        "A campanha de agosto não mudou a saída desse grupo e o contato pode lembrá-lo de cancelar."), kind="danger"))
    elif briefing["tipo"] == "outro":
        _avisos.append(mo.callout(mo.md(f"**Sem mensagem.** {cliente['acao'].capitalize()}. O Caminho B só dispara com score "
                                        "acima do corte da persona e renovação ligada."), kind="neutral"))
    elif not jev.tem_banco():
        _avisos.append(mo.callout(mo.md("Falta o banco de mensagens: rode `src/gera_banco.py`."), kind="danger"))
    _expl = mo.md("O texto não é escrito na hora. Uma IA generativa escreveu, uma única vez, um **banco de mensagens** a partir "
                  "deste briefing; só entrou o que passou nas checagens, e o banco é revisado por pessoas. Para cada assinante, "
                  "o **código** aplica as regras (persona, ação, variante, plano) e o **Jev**, um modelo de decisão, escolhe "
                  "no banco o texto que melhor combina com o perfil, com a probabilidade de cada opção.")
    mo.vstack([mo.md("## 4 · Mensagem escolhida pelo Jev no banco aprovado"), _expl, *_avisos,
               (mo.vstack([variante, botao]) if briefing["contexto"]["variante"] else botao) if not _avisos else mo.md("")])
    return


@app.cell(hide_code=True)
def _(AUTO, LOG, botao, briefing, cliente, datetime, jev, json, mo, variante):
    mo.stop(cliente["persona"] == "Pagante parado" or briefing["tipo"] == "outro" or not jev.tem_banco())
    mo.stop(not (botao.value or AUTO), mo.md("_Clique no botão para o Jev escolher a mensagem deste assinante no banco._"))
    with mo.status.spinner(title="O Jev está escolhendo..."):
        try:
            escolha = jev.escolher(cliente, variante.value)
            erro = None
        except Exception as e:  # noqa: BLE001
            escolha, erro = None, str(e)
    if escolha and escolha["mensagem"]:
        with open(LOG, "a", encoding="utf-8") as _f:
            _f.write(json.dumps({"quando": datetime.now().isoformat(timespec="seconds"), "user_id": cliente["user_id"],
                                 "persona": cliente["persona"], "score": round(float(cliente["score"]), 4),
                                 "corte": float(cliente["corte"]), "acao": cliente["acao"], "variante": escolha["variante"],
                                 "mensagem_id": escolha["mensagem"]["id"], "texto": escolha["mensagem"]["texto"],
                                 "quem_decidiu": escolha["quem_decidiu"], "confianca": escolha["confianca"],
                                 "regra_id": escolha["regra_id"], "n_candidatos": escolha["n_candidatos"],
                                 "custo_usd": escolha["custo_usd"], "ms": escolha["ms"]}, ensure_ascii=False) + "\n")
    return erro, escolha


@app.cell(hide_code=True)
def _(briefing, cliente, erro, escolha, genai, jev, json, mensagens, mo):
    mo.stop(erro is not None, mo.callout(mo.md(f"Erro ao chamar o Jev: {erro}"), kind="danger"))
    mo.stop(escolha["mensagem"] is None, mo.callout(mo.md("Nenhum texto do banco serve para este caso."), kind="warn"))
    _m = escolha["mensagem"]
    _texto = (_m["texto"].replace("{primeiro_nome}", "<b>{primeiro_nome}</b>")
              .replace("PUSH:", "<b>Push:</b>").replace("ASSUNTO:", "<b>Assunto do e-mail:</b>").replace("E-MAIL:", "<b>E-mail:</b>")
              .replace("{link_treino}", '<span style="color:#0b6bcb;text-decoration:underline">{link_treino}</span>').replace("\n", "<br>"))
    _bolha = mo.Html(f"""
    <div style="max-width:560px;background:#e7f7dc;border-radius:12px;padding:14px 16px;font-size:15px;line-height:1.45;
                box-shadow:0 1px 2px rgba(0,0,0,.15)">{_texto}</div>""")
    _canal = cliente["acao"].split(":")[-1].strip()
    _conf = f"{escolha['confianca']:.0%}" if escolha["confianca"] is not None else "—"
    _custo = f"US$ {escolha['custo_usd']:.6f}" if escolha.get("custo_usd") else "US$ 0"
    _por_id = {m["id"]: m for m in jev.banco()["mensagens"]}
    _top = [(k, v) for k, v in escolha["probabilidades"].items()][:3]
    _tabela = "\n".join(["| Opção do banco | Probabilidade do Jev | Texto |", "| :-- | --: | :-- |"] +
                        [f"| {k}{' ✔' if k == _m['id'] else ''} | {v:.0%} | {_por_id[k]['texto'][:110].replace(chr(10), ' ')}… |" for k, v in _top])
    _regra = ("a regra por chave escolheria a mesma mensagem" if escolha["regra_id"] == _m["id"]
              else f"a regra por chave (mesmo tipo de treino e tempo de casa) escolheria {escolha['regra_id']}")
    _b = jev.banco()
    mo.vstack([
        mo.md(f"**Entrou no Jev:** persona **{cliente['persona']}** · score **{cliente['score']:.2f}** ".replace(".", ",") +
              f"(corte {cliente['corte']:.2f})".replace(".", ",") + f" · ação **{cliente['acao']}** · "
              f"treino **{escolha['contexto']['tipo_treino']}** · tempo de casa **{escolha['contexto']['tempo_casa']}**"),
        mo.callout(mo.md(escolha["aviso"]), kind="warn") if escolha.get("aviso") else mo.md(""),
        mo.md(f"**Canal:** {_canal}" + (f" · **Variante:** {escolha['variante']}" if escolha["variante"] else "") +
              f" · **{escolha['n_candidatos']} candidatas** no banco depois das regras"),
        _bolha,
        mo.md(f"<small>Decidiu: **{escolha['quem_decidiu']}** · confiança {_conf} · {_custo} · {escolha['ms']} ms · "
              f"mensagem {_m['id']} · {_regra}</small>"),
        mo.md(_tabela) if _top else mo.md(""),
        mo.md("**Checagem automática do texto escolhido**"),
        mo.md("\n".join(f"- {'✅' if ok else '❌'} {t}" for t, ok in genai.conferir(_m["texto"], briefing))),
        mo.accordion({
            "Ver o que foi enviado ao Jev (sem dado pessoal)": mo.md(f"```json\n{json.dumps(escolha['estado'], ensure_ascii=False, indent=2)}\n```"),
            f"Como o banco foi gerado ({_b['modelo']}, {_b['gerado_em'][:10]}, revisão humana: {', '.join(f'{k} {v}' for k, v in _m['revisao_humana'].items())})":
                mo.md(f"```text\n{mensagens[0]['content']}\n\n{mensagens[1]['content']}\n```"),
        }),
    ])
    return


@app.cell(hide_code=True)
def _(genai, mo):
    modelo_ia = mo.ui.dropdown(options={v: k for k, v in genai.MODELOS.items()}, value=genai.MODELOS[genai.PADRAO],
                               label="Modelo de IA generativa")
    botao_ia = mo.ui.run_button(label="✍️ Gerar com a IA para este assinante, agora", kind="neutral")
    return botao_ia, modelo_ia


@app.cell(hide_code=True)
def _(botao_ia, briefing, cliente, genai, mo, modelo_ia):
    _bloqueado = cliente["persona"] == "Pagante parado" or briefing["tipo"] == "outro"
    mo.vstack([
        mo.md("## 5 · Geração ao vivo pela IA generativa"),
        mo.md("O mesmo prompt que escreveu o banco, montado agora com os dados **deste** assinante: persona e segmento, "
              "score e corte do modelo, ação, tipo de treino, tempo de casa e tempo sem treinar, mais o briefing de 7 campos. "
              "Serve para comparar com a mensagem escolhida pelo Jev e para cobrir um perfil que o banco ainda não tem. "
              "O texto gerado aqui **não** é enviado: só o que passou pela revisão humana vai para o banco."),
        mo.md("_Sem mensagem para este assinante (parado, abaixo do corte ou fora da janela)._") if _bloqueado
        else mo.hstack([modelo_ia, botao_ia], justify="start"),
    ])
    return


@app.cell(hide_code=True)
def _(LOG, botao_ia, briefing, cliente, datetime, genai, json, mensagens, mo, modelo_ia):
    mo.stop(cliente["persona"] == "Pagante parado" or briefing["tipo"] == "outro")
    mo.stop(not botao_ia.value, mo.md("_Clique no botão para a IA escrever uma mensagem para este assinante._"))
    with mo.status.spinner(title="A IA está escrevendo..."):
        try:
            _g = genai.gerar(mensagens, modelo_ia.value)
            _erro = None
        except Exception as e:  # noqa: BLE001
            _g, _erro = None, str(e)
    mo.stop(_erro is not None, mo.callout(mo.md(f"**A IA generativa não respondeu:** {_erro}. A mensagem do passo 4 continua "
                                                "valendo: ela vem do banco aprovado e não depende desta chamada."), kind="warn"))
    _chk = genai.conferir(_g["texto"], briefing)
    with open(LOG, "a", encoding="utf-8") as _f:
        _f.write(json.dumps({"quando": datetime.now().isoformat(timespec="seconds"), "origem": "geracao_ao_vivo",
                             "user_id": cliente["user_id"], "persona": cliente["persona"], "score": round(float(cliente["score"]), 4),
                             "acao": cliente["acao"], "modelo": _g["modelo"], "texto": _g["texto"],
                             "checagens_ok": all(ok for _, ok in _chk), "custo_usd": _g["custo_usd"]}, ensure_ascii=False) + "\n")
    _texto = (_g["texto"].replace("{primeiro_nome}", "<b>{primeiro_nome}</b>")
              .replace("PUSH:", "<b>Push:</b>").replace("ASSUNTO:", "<b>Assunto do e-mail:</b>").replace("E-MAIL:", "<b>E-mail:</b>")
              .replace("{link_treino}", '<span style="color:#0b6bcb;text-decoration:underline">{link_treino}</span>').replace("\n", "<br>"))
    _custo = f"US$ {_g['custo_usd']:.4f}" if _g.get("custo_usd") else "US$ —"
    mo.vstack([
        mo.Html(f"""<div style="max-width:560px;background:#eef3fb;border-radius:12px;padding:14px 16px;font-size:15px;
                    line-height:1.45;box-shadow:0 1px 2px rgba(0,0,0,.15)">{_texto}</div>"""),
        mo.md(f"<small>Gerou: **{_g['modelo']}** · {_custo} · {_g['segundos']} s · {_g['tokens_entrada']} tokens de entrada e "
              f"{_g['tokens_saida']} de saída</small>"),
        mo.md("**Checagem automática do texto gerado**"),
        mo.md("\n".join(f"- {'✅' if ok else '❌'} {t}" for t, ok in _chk)),
        mo.accordion({"Ver o prompt enviado à IA (montado com os dados deste assinante)":
                      mo.md(f"```text\n{mensagens[0]['content']}\n\n{mensagens[1]['content']}\n```")}),
    ])
    return


if __name__ == "__main__":
    app.run()
