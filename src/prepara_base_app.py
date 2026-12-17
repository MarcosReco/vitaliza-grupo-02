"""Gera dados/processados/base_app_30set.csv: os 14.753 pagantes de 30/09 com as variáveis do modelo.

Mesma regra de atributos do notebook 06 (célula C03), no corte de 30/09/2026. No fim, confere que o
score calculado pelo núcleo do app é igual ao do `scores_30set.csv` gravado pelo notebook.
Uso: python src/prepara_base_app.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vitaliza_modelo as vm  # noqa: E402

PROC = vm.RAIZ / "dados" / "processados"
CORTE = pd.Timestamp("2026-10-01")
JANELA = pd.Timedelta(days=60)

seg = pd.read_csv(PROC / "segmentos_30set.csv").set_index("user_id")
eventos = pd.read_csv(PROC / "eventos_assinatura.csv", parse_dates=["data_hora_brt"])
usuarios = pd.read_csv(PROC / "usuarios.csv", usecols=["user_id", "canal_aquisicao", "relogio_conectado"]).set_index("user_id")
n0 = len(seg)

antes = eventos[eventos["data_hora_brt"] < CORTE].sort_values("data_hora_brt")
seg["plano"] = antes[antes["plano"].notna()].groupby("user_id")["plano"].last().reindex(seg.index)
seg["canal"] = antes[antes["canal_cobranca"].notna()].groupby("user_id")["canal_cobranca"].last().reindex(seg.index)
aviso = antes[antes["evento"].isin(["renovacao_automatica_desligada", "renovacao_automatica_religada"])].groupby("user_id")["evento"].last()
seg["renov_desligada"] = aviso.reindex(seg.index).eq("renovacao_automatica_desligada")
anual = antes[antes["evento"].isin(["assinatura_iniciada", "renovacao"]) & (antes["plano"] == "anual")]
prox = anual.groupby("user_id")["data_hora_brt"].max() + pd.DateOffset(years=1)
seg["podia_sair_janela"] = (seg["plano"] == "mensal") | prox.reindex(seg.index).between(CORTE, CORTE + JANELA, inclusive="left")
seg = seg.join(usuarios)
seg["indicacao"] = seg["canal_aquisicao"].eq("indicacao")
seg["relogio"] = seg["relogio_conectado"].ne("nenhum")
assert len(seg) == n0
print(f"pagantes de 30/09: {n0:,} linhas antes e {len(seg):,} depois das junções")

saida = seg[[c for c in vm.CAMPOS] + ["relogio_conectado", "canal_aquisicao"]]
saida.reset_index().to_csv(vm.BASE_APP, index=False)

vm.base_30set.cache_clear()
b = vm.base_30set()
if (PROC / "scores_30set.csv").exists():  # só existe depois de rodar o notebook 06
    ref = pd.read_csv(PROC / "scores_30set.csv").set_index("user_id")
    igual = np.allclose(b["score"], ref.loc[b.index, "score_m2"]) and (b["acao"] == ref.loc[b.index, "acao"]).all()
    print(f"gravado {vm.BASE_APP.relative_to(vm.RAIZ)} | score e ação iguais aos do notebook 06: {igual}")
else:
    print(f"gravado {vm.BASE_APP.relative_to(vm.RAIZ)} | {len(b):,} assinantes pontuados (sem o notebook 06 para comparar)")
