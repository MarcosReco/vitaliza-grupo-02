"""Núcleo do modelo de churn do Grupo 2, usado pela API e pelo app de retenção.

Carrega o `saidas/modelo/modelo_rf.joblib` (gerado pelo notebook 06) e reproduz a mesma matriz de
variáveis, o mesmo corte e a mesma regra de ação do notebook. Nada aqui treina modelo.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
MODELO = RAIZ / "saidas" / "modelo" / "modelo_rf.joblib"
BASE_APP = RAIZ / "dados" / "processados" / "base_app_30set.csv"

ORDEM = ["Ativos ao ar livre", "Ativos em ambiente fechado", "Novatos", "Esporádicos", "Parados"]
PERSONA = {"Ativos ao ar livre": "Ativo regular", "Ativos em ambiente fechado": "Ativo regular",
           "Novatos": "Novato recém-chegado", "Esporádicos": "Esporádico com renovação à vista",
           "Parados": "Pagante parado"}
CANAIS = ["app_store", "google_play", "web_cartao", "web_pix"]

# Variáveis que o cliente traz (as mesmas do notebook 06, passo 2)
CAMPOS = ["segmento", "plano", "canal", "treinos_semana", "dias_sem_treino", "tempo_casa_dias",
          "pct_ar_livre", "sessoes_app_mes", "treinou_12s", "indicacao", "relogio",
          "renov_desligada", "podia_sair_janela"]


@lru_cache(maxsize=1)
def pacote() -> dict:
    return joblib.load(MODELO)


def matriz(d: pd.DataFrame, com_renov: bool = False) -> pd.DataFrame:
    """Mesma matriz do notebook 06 (célula C05)."""
    x = pd.DataFrame(index=d.index)
    for c in ["treinos_semana", "dias_sem_treino", "tempo_casa_dias", "sessoes_app_mes"]:
        x[c] = d[c].astype(float)
    x["pct_ar_livre"] = d["pct_ar_livre"].astype(float).fillna(-1.0)
    x["treinou_12s"] = d["treinou_12s"].astype(bool).astype(int)
    x["anual"] = (d["plano"] == "anual").astype(int)
    x["indicacao"] = d["indicacao"].astype(bool).astype(int)
    x["relogio"] = d["relogio"].astype(bool).astype(int)
    for c in CANAIS:
        x[f"canal_{c}"] = (d["canal"] == c).astype(int)
    for s in ORDEM:
        x[f"seg_{s}"] = (d["segmento"] == s).astype(int)
    if com_renov:
        x["renov_desligada"] = d["renov_desligada"].astype(bool).astype(int)
    return x


def acao(persona: str, segmento: str, renov_desligada: bool, podia_sair: bool, acima: bool) -> str:
    """Mesma regra do notebook 06 (célula C15). O canal do Caminho B vem do modelo_rf.joblib e não leva oferta."""
    if persona == "Pagante parado":
        return "nenhum contato (não acordar)"
    if podia_sair and renov_desligada:
        return "Caminho A: CS com oferta, no intervalo até a expiração"
    if acima:
        return f"Caminho B: {pacote()['canal_b'][segmento]}"
    if not podia_sair:
        return "fora da janela (anual no meio do contrato)"
    return "abaixo do corte: sem contato do Caminho B (risco aceito)"


def prever(d: pd.DataFrame) -> pd.DataFrame:
    """Score do modelo principal (M2), corte, persona e ação para cada linha de `d`."""
    p = pacote()
    d = d.copy()
    x = matriz(d, com_renov=False)[p["variaveis_principal"]]
    d["score"] = p["modelo_principal"].predict_proba(x)[:, 1]
    d["persona"] = d["segmento"].map(PERSONA)
    d["corte"] = np.where(d["segmento"] == "Esporádicos", p["corte_esporadicos"], p["corte_geral"])
    elegivel = d["podia_sair_janela"].astype(bool) & ~d["renov_desligada"].astype(bool)
    d["acima_corte"] = elegivel & (d["score"] >= d["corte"])
    d["acao"] = [acao(r.persona, r.segmento, bool(r.renov_desligada), bool(r.podia_sair_janela), bool(r.acima_corte))
                 for r in d.itertuples()]
    return d


@lru_cache(maxsize=1)
def base_30set() -> pd.DataFrame:
    """Base de 30/09 com as variáveis do modelo (gerada por src/prepara_base_app.py) já pontuada."""
    b = pd.read_csv(BASE_APP).set_index("user_id")
    return prever(b)
