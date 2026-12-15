# Métricas do modelo de churn · Grupo 2

Gerado por `notebooks/06_modelo_churn.ipynb`. A coluna **Origem** indica a célula `[Cnn]` que produz o número.

## População e rótulo

| Número | Valor | Origem |
| :-- | --: | :-- |
| Pagantes em 31/07/2026 | 14.032 | C04 |
| Saída em 60 dias, base toda | 10,5% | C04 |
| Podiam sair na janela (treino do M1) | 7.089 | C04 |
| Saída entre quem podia sair | 20,6% | C04 |
| Podiam sair com a renovação ligada (treino do M2) | 6.306 | C05 |
| Saída com a renovação ligada | 11,1% | C05 |
| Saída com a renovação desligada | 96,7% | C04 |

## Três famílias de modelo (mesmo split e mesmas dobras; escolha pela PR-AUC média na CV do M2)

| Modelo | Família | PR-AUC CV | ROC-AUC CV | ROC-AUC teste | PR-AUC teste | Origem |
| :-- | :-- | --: | --: | --: | --: | :-- |
| M2 (sem renovação desligada) | Random Forest | 0,207 ± 0,031 | 0,644 | 0,683 | 0,190 | C07b |
| M2 (sem renovação desligada) | XGBoost | 0,205 ± 0,030 | 0,642 | 0,659 | 0,205 | C07b |
| M2 (sem renovação desligada) | Rede neural (MLP) | 0,139 ± 0,015 | 0,558 | 0,548 | 0,132 | C07b |
| M1 (com renovação desligada) | Random Forest | 0,742 ± 0,014 | 0,837 | 0,825 | 0,693 | C07b |
| M1 (com renovação desligada) | XGBoost | 0,743 ± 0,015 | 0,838 | 0,824 | 0,699 | C07b |
| M1 (com renovação desligada) | Rede neural (MLP) | 0,734 ± 0,020 | 0,829 | 0,792 | 0,676 | C07b |

Escolhido: **Random Forest** (C07b).

## Desempenho (teste de 25%, estratificado)

| Modelo | Método | ROC-AUC CV | PR-AUC CV | ROC-AUC teste | PR-AUC teste | Origem |
| :-- | :-- | --: | --: | --: | --: | :-- |
| M1 (com renovação desligada) | Random Forest | 0.837 ± 0.015 | 0.742 ± 0.014 | 0,825 | 0,693 | C07 |
| M1 (com renovação desligada) | Regressão logística | 0.835 ± 0.015 | 0.740 ± 0.017 | 0,813 | 0,693 | C07 |
| M1 (com renovação desligada) | Regra: dias sem treino | — | — | 0,748 | 0,482 | C07 |
| M1 (com renovação desligada) | Sorteio (saída média) | — | — | 0,500 | 0,206 | C07 |
| M2 (sem renovação desligada) | Random Forest | 0.644 ± 0.018 | 0.207 ± 0.031 | 0,683 | 0,190 | C07 |
| M2 (sem renovação desligada) | Regressão logística | 0.637 ± 0.019 | 0.195 ± 0.023 | 0,682 | 0,202 | C07 |
| M2 (sem renovação desligada) | Regra: dias sem treino | — | — | 0,613 | 0,182 | C07 |
| M2 (sem renovação desligada) | Sorteio (saída média) | — | — | 0,500 | 0,112 | C07 |

Fora da dobra, na população toda: M1 ROC-AUC 0,831 e PR-AUC 0,724; M2 ROC-AUC 0,655 e PR-AUC 0,192 (C11).

## Matriz de confusão no teste

| Modelo | Regra | VP | FP | FN | VN | Precisão | Recall | Origem |
| :-- | :-- | --: | --: | --: | --: | --: | --: | :-- |
| M1 (com renovação desligada) | Random Forest, score ≥ 0,50 | 206 | 105 | 159 | 1303 | 66,2% | 56,4% | C08 |
| M1 (com renovação desligada) | Logística, score ≥ 0,50 | 200 | 63 | 165 | 1345 | 76,0% | 54,8% | C08 |
| M1 (com renovação desligada) | 8+ dias sem treino | 194 | 192 | 171 | 1216 | 50,3% | 53,2% | C08 |
| M2 (sem renovação desligada) | Random Forest, score ≥ 0,50 | 103 | 429 | 73 | 972 | 19,4% | 58,5% | C08 |
| M2 (sem renovação desligada) | Logística, score ≥ 0,50 | 122 | 570 | 54 | 831 | 17,6% | 69,3% | C08 |
| M2 (sem renovação desligada) | 8+ dias sem treino | 48 | 202 | 128 | 1199 | 19,2% | 27,3% | C08 |

## Variáveis mais importantes (queda da PR-AUC ao embaralhar, teste)

| Modelo | Variável | Queda | Origem |
| :-- | :-- | --: | :-- |
| M2 | dias_sem_treino | 0,038 | C10 |
| M2 | tempo_casa_dias | 0,024 | C10 |
| M2 | treinos_semana | 0,008 | C10 |
| M2 | sessoes_app_mes | 0,003 | C10 |
| M2 | pct_ar_livre | 0,001 | C10 |
| M1 | renov_desligada | 0,315 | C10 |
| M1 | dias_sem_treino | 0,028 | C10 |
| M1 | tempo_casa_dias | 0,014 | C10 |
| M1 | pct_ar_livre | 0,003 | C10 |
| M1 | sessoes_app_mes | 0,001 | C10 |

## Economia e cortes

| Número | Valor | Origem |
| :-- | --: | :-- |
| Custo de um FN, esporádicos (valor potencial mediano, CAC R$ 118) | R$ 474,64 | C12 |
| Custo de um FN, novatos e ativos | R$ 474,64 | C12 |
| Custo de um FP (Caminho B, sem oferta) | WhatsApp R$ 0,40 (esporádico) · push R$ 0 (novato) · push e e-mail R$ 0,01 (ativo) | C12 |
| Corte de Novatos e Ativos (decisão: 0,55) | 0,55 | C14 |
| Corte de menor custo, só referência (esporádicos / novatos e ativos) | 0,25 / 0,20 | C14 |
| Precisão / recall no corte de Novatos e Ativos | 16,9% / 26,5% | C13, C14 |
| Corte dos Esporádicos (maior recall com precisão de 20% ou mais) | 0,40 | C14 |
| Precisão / recall no corte dos Esporádicos | 21,1% / 95,3% | C13, C14 |
| Caminho A: atendimentos de CS por mês | 292 de 300 | C12 |
| Caminho B: WhatsApps por mês (esporádicos) | 176 de 1.500 | C14 |
| Caminho B: push e e-mail por mês (novatos e ativos) | 501 | C14 |
| Custo do Caminho B no mês | R$ 72,76 | C14 |
| Custo do mês (A + B) | R$ 13.583 de R$ 40.000 | C14 |

## Base de 30/09/2026 (14.753 pagantes), por persona

| Persona | Pagantes | Podem sair até 29/11 | Caminho A | Elegíveis ao B | Acima do corte | Contatados | Origem |
| :-- | --: | --: | --: | --: | --: | --: | :-- |
| Esporádico com renovação à vista | 2.630 | 903 | 425 | 478 | 352 | 777 | C15 |
| Ativo regular | 9.262 | 5.257 | 125 | 5.132 | 472 | 597 | C15 |
| Novato recém-chegado | 2.040 | 1.263 | 35 | 1.228 | 530 | 565 | C15 |
| Pagante parado | 821 | 204 | 119 | 85 | 85 | 0 | C15 |
| Total | 14.753 | 7.627 | 704 | 6.923 | 1.439 | 1.939 | C15 |

## Três clientes de 30/09

| Caso | user_id | Score | Corte | Persona | Plano | Canal | Dias sem treino | Corte | Ação | Origem |
| :-- | :-- | --: | --: | :-- | :-- | :-- | --: | :-- | :-- | :-- |
| (a) | u_0055bddd | 0,800 | 0,40 | Esporádico com renovação à vista | anual | web_pix | 70 | dentro (acima) | Caminho B: WhatsApp sem oferta | C16 |
| (b) | u_b083cd64 | 0,380 | 0,40 | Esporádico com renovação à vista | mensal | app_store | 6 | fora (abaixo) | abaixo do corte: sem contato do Caminho B (risco aceito) | C16 |
| (c) | u_b4613e1b | 0,775 | 0,55 | Pagante parado | anual | web_pix | 85 | dentro (acima) | nenhum contato (não acordar) | C16 |
