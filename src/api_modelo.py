"""Modelo de churn encapsulado numa API local (FastAPI), como pedido na Aula 9 de Tecnologia.

Rodar na raiz do projeto:  .venv\\Scripts\\python -m uvicorn src.api_modelo:app --port 8000
Documentação interativa:   http://127.0.0.1:8000/docs

Rotas:
- GET  /saude              modelo carregado, cortes e versão do scikit-learn
- POST /prever             score, persona, corte e ação para um cliente descrito pelas variáveis
- GET  /cliente/{user_id}  o mesmo para um pagante da base de 30/09
"""
import sys
from pathlib import Path
from typing import Literal, Optional

import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vitaliza_modelo as vm  # noqa: E402

app = FastAPI(title="Vitaliza · modelo de churn (Grupo 2)", version="1.0")


class Cliente(BaseModel):
    segmento: Literal["Ativos ao ar livre", "Ativos em ambiente fechado", "Novatos", "Esporádicos", "Parados"]
    plano: Literal["mensal", "anual"]
    canal: Literal["app_store", "google_play", "web_cartao", "web_pix"]
    treinos_semana: float = Field(ge=0, description="média nas últimas 12 semanas")
    dias_sem_treino: float = Field(ge=0)
    tempo_casa_dias: float = Field(ge=0)
    pct_ar_livre: Optional[float] = Field(None, ge=0, le=1, description="vazio se não treinou nas 12 semanas")
    sessoes_app_mes: float = Field(ge=0)
    treinou_12s: bool
    indicacao: bool
    relogio: bool
    renov_desligada: bool = False
    podia_sair_janela: bool = True

    model_config = {"json_schema_extra": {"example": {
        "segmento": "Esporádicos", "plano": "anual", "canal": "web_pix", "treinos_semana": 0.4, "dias_sem_treino": 70,
        "tempo_casa_dias": 700, "pct_ar_livre": 0.8, "sessoes_app_mes": 2, "treinou_12s": True, "indicacao": False,
        "relogio": True, "renov_desligada": False, "podia_sair_janela": True}}}


def _saida(r: pd.Series) -> dict:
    return {"score": round(float(r["score"]), 4), "persona": r["persona"], "corte": float(r["corte"]),
            "acima_corte": bool(r["acima_corte"]), "acao": r["acao"]}


@app.get("/saude")
def saude():
    p = vm.pacote()
    return {"status": "ok", "modelo": "Random Forest (M2, sem renovação desligada)", "variaveis": len(p["variaveis_principal"]),
            "corte_geral": p["corte_geral"], "corte_esporadicos": p["corte_esporadicos"], "sklearn": p["sklearn"],
            "treino": p["treino"]}


@app.post("/prever")
def prever(c: Cliente):
    d = pd.DataFrame([c.model_dump()])
    return _saida(vm.prever(d).iloc[0])


@app.get("/cliente/{user_id}")
def cliente(user_id: str):
    b = vm.base_30set()
    if user_id not in b.index:
        raise HTTPException(404, f"{user_id} não é pagante em 30/09/2026")
    return {"user_id": user_id, **_saida(b.loc[user_id])}
