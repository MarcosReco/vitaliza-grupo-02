# Pasta `saidas/` · o que é cada arquivo

Aqui ficam os resultados do projeto: os documentos entregues e as tabelas e gráficos que os notebooks e scripts
geram. A pasta reúne as duas entregas do módulo. **Para a avaliação final, comece pela primeira seção.**

Os arquivos `.html` são páginas: baixe e abra no navegador (o GitHub mostra só o código delas).

## 1. Artefato 2 · entrega final (20/12/2026)

| Arquivo | O que é |
| :-- | :-- |
| `board_deck.html` | **Board Deck** (Negócios): os 6 slides do Plano de Intervenção de Risco para o Conselho |
| `anexos_board_deck.html` | Anexos do Board Deck: diário de decisões (Anexo A) e registro de uso de IA (Anexo B) |
| `roi_board_deck.xlsx` | Planilha do ROI: premissas em amarelo; troque um valor e o resto recalcula |
| `apresentacao_executiva.html` | **Apresentação executiva** (Tecnologia), em 3 slides: do dado à mensagem, o modelo e o corte, o banco de mensagens com o Jev |
| `briefing_genai_esporadico.md`, `briefing_genai_novato.md`, `briefing_genai_ativo.md` | Briefings de 7 campos que Negócios escreveu para cada persona; o app os usa no prompt da IA generativa |

O **app de retenção** não fica nesta pasta: para abri-lo, dê dois cliques em `rodar_app.bat`, na raiz do
projeto. Como ele funciona está em `docs/07_App de retencao.md`.

## 2. Modelo de churn e app · `modelo/`

| Arquivo | O que é |
| :-- | :-- |
| `modelo_rf.joblib` | O modelo treinado (Random Forest), que o app e a API carregam |
| `metricas.md` | Métricas do modelo, com a célula do notebook 06 que gera cada número |
| `roc.png`, `pr.png`, `importancia.png`, `score_por_persona.png`, `custo_threshold.png` | Gráficos do notebook 06: curvas ROC e de precisão × recall, variáveis mais importantes, score por persona e custo de cada corte |
| `thresholds.csv` | Os cortes testados, com precisão, recall e custo de cada um |
| `tres_clientes.csv` | Os três clientes do Board Deck: um que recebe mensagem, um abaixo do corte e um pagante parado |
| `banco_mensagens.json` | O banco de mensagens: textos escritos pela IA generativa, com as checagens e a revisão humana de cada um |
| `app_cliente_a_slide.png` | Captura do app para o cliente (a), usada no Board Deck e na apresentação |
| `comparacao_genai.csv`, `comparacao_genai_resumo.csv`, `comparacao_genai_cega.md` | Comparação de 5 modelos de IA generativa: medidas automáticas e notas cegas dos avaliadores |
| `ao_vivo_amostra.csv`, `ao_vivo_lado_a_lado.csv`, `ao_vivo_vs_banco.json` | Geração ao vivo × banco revisado: amostra de 60 mensagens, custo e mensagens lado a lado (pedido do professor; análise em `docs/07_App de retencao.md`) |

## 3. Artefato 1 e a revisão pós-devolutiva

Ficam para mostrar o caminho: a entrega de 15/11 e o que mudou depois da correção do professor.

| Arquivo ou pasta | O que é |
| :-- | :-- |
| `entrega_s5.html` | Entrega parcial da semana 5 (Tecnologia), com a seção 4.6 da revisão |
| `relatorio_negocios.html` | Customer Segmentation Report (Negócios), da semana 5 |
| `eda/` | Gráficos da análise exploratória (notebook 02) |
| `segmentacao/` e `perfis.md` | Segmentação original de 31/07: escolha do número de grupos e perfil de cada segmento (notebook 03) |
| `personas/` | Personas, matriz valor × risco, efeito da campanha de agosto e orçamento (notebook 04) |
| `revisao/` e `perfis_v2.md` | Revisão pós-devolutiva: gráficos e perfis refeitos (notebook 05) |
| `personas_v2/` | Personas refeitas com os segmentos revistos (notebook 04b) |

O que mudou na revisão, com os números antigos ao lado, está em `docs/05_Revisao pos-devolutiva.md`.
