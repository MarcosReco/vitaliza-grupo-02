# Modelo de churn

Registro da sexta etapa, a primeira do Artefato 2 na trilha de tecnologia. O código, com as saídas e os
gráficos, está em [`notebooks/06_modelo_churn.ipynb`](../notebooks/06_modelo_churn.ipynb). As tabelas estão em
`dados/processados/scores_30set.csv` e `saidas/modelo/`, e cada número tem a célula de origem em
[`saidas/modelo/metricas.md`](../saidas/modelo/metricas.md). As decisões estão no [registro de decisões](../README.md#apêndice--registro-de-decisões).
O trabalho foi feito no branch `modelo-v1`.

**Pergunta:** dá para apontar, com informação de hoje, quem vai sair nos próximos 60 dias, a tempo de agir?
E, se dá, onde colocar o corte para que o contato caiba no orçamento e se pague?

O algoritmo é o **Random Forest**, atribuído ao grupo pelo prof. César. A base de referência é a limpa do grupo
(14.753 pagantes em 30/09, churn de 6,6%, **CAC de R$ 118**).

---

## Passo 1 · População e rótulo

São os mesmos da S5: os pagantes de 31/07/2026, com saída = `assinatura_expirada` entre 01/08 e 29/09. A função
de atributos reproduz o plano e o "podia sair" gravados em 31/07, e nenhuma junção multiplicou linhas.

| Recorte | Pagantes | Saída em 60 dias |
| :-- | --: | --: |
| Pagantes de 31/07 | 14.032 | 10,5% |
| Podiam sair na janela (mensal, ou anual com renovação na janela) | 7.089 | 20,6% |
| … com a renovação desligada em 31/07 | 783 | 96,7% (52% das saídas) |
| … com a renovação ligada em 31/07 | 6.306 | 11,1% |

**Treinamos em quem podia sair.** Dos 6.943 anuais no meio do contrato, só 10 saíram. Se eles entrassem, o modelo
aprenderia que "anual no meio do contrato não sai", algo que a Vitaliza já sabe pela data do contrato.

## Passo 2 · Dois modelos

As variáveis usam só informação até 31/07: treinos por semana, dias sem treino, tempo de casa, % ao ar livre,
aberturas do app, se treinou nas 12 semanas, plano, canal de cobrança, segmento, relógio, indicação e, só no M1, a
renovação desligada.

- **M1**, com a renovação desligada, treinado nos 7.089.
- **M2**, sem ela, treinado nos 6.306 que ainda estão com a renovação ligada. **É o modelo do Caminho B:** prevê
  antes de a pessoa desligar. Quem já desligou é o Caminho A (CS no intervalo até a expiração), que não precisa de
  modelo.

## Passo 3 · Três famílias de modelo antes de escolher

Antes de escolher o algoritmo, testamos as três famílias vistas no curso **nas mesmas condições**: o mesmo split
de 75/25, as mesmas 5 dobras estratificadas e a busca de hiperparâmetros pela PR-AUC, cada família com o seu
tratamento do desbalanceamento (célula C07b). **A regra de escolha foi fixada antes de olhar o resultado:** a maior
PR-AUC média na validação cruzada do M2, que é o modelo da ação. O teste de 25% só confirma.

| Modelo | Família | PR-AUC (CV) | ROC-AUC (CV) | ROC-AUC (teste) | PR-AUC (teste) |
| :-- | :-- | --: | --: | --: | --: |
| **M2** | **Random Forest** | **0,207 ± 0,031** | **0,644** | 0,683 | 0,190 |
| M2 | XGBoost | 0,205 ± 0,030 | 0,642 | 0,659 | 0,205 |
| M2 | Rede neural (MLP) | 0,139 ± 0,015 | 0,558 | 0,548 | 0,132 |
| M1 | Random Forest | 0,742 ± 0,014 | 0,837 | 0,825 | 0,693 |
| M1 | XGBoost | 0,743 ± 0,015 | 0,838 | 0,824 | 0,699 |
| M1 | Rede neural (MLP) | 0,734 ± 0,020 | 0,829 | 0,792 | 0,676 |

- **Random Forest e XGBoost empatam:** no M2, a diferença é de 0,002, contra um desvio de 0,031 entre as dobras.
- **A rede neural fica atrás no M2:** com 18 variáveis tabulares e 7 mil linhas, as árvores rendem mais que uma rede.
- **Escolhido: Random Forest**, pela regra. Também é o mais simples de explicar ao Conselho e não pede padronização.
- **O teto do M2 está nos dados, não no algoritmo:** trocar a família não muda o desempenho.

## Passo 3b · Desempenho do Random Forest

Split de 75% e 25% estratificado, validação cruzada de 5 dobras no treino para escolher os hiperparâmetros (pela
PR-AUC) e pesos de classe `balanced_subsample`. Melhores parâmetros nos dois modelos: profundidade 8, 50% das
variáveis por divisão e 60 pessoas por folha.

| Modelo | Método | ROC-AUC (CV) | ROC-AUC (teste) | PR-AUC (teste) | Sorteio (PR) |
| :-- | :-- | --: | --: | --: | --: |
| M1 | Random Forest | 0,84 ± 0,02 | **0,83** | **0,69** | 0,21 |
| M1 | Regressão logística | 0,84 ± 0,02 | 0,81 | 0,69 | |
| M1 | Regra: dias sem treino | — | 0,75 | 0,48 | |
| M2 | Random Forest | 0,64 ± 0,02 | **0,68** | **0,19** | 0,11 |
| M2 | Regressão logística | 0,64 ± 0,02 | 0,68 | 0,20 | |
| M2 | Regra: dias sem treino | — | 0,61 | 0,18 | |

No corte de 0,50, o M1 acerta 66% de quem aponta e encontra 56% de quem sai. A regra dos 8 dias acerta 50%. O M2
encontra 59% de quem sai, mas só 19% dos apontados saem (a média é 11%).

**O que isso diz.** Quase toda a força do M1 vem do aviso de renovação desligada: sozinho, ele derruba a PR-AUC em
0,32 quando é embaralhado. Sem ele, o comportamento até 31/07 separa pouco. O M2 bate a regra dos dias sem treino
e o sorteio, mas empata com a regressão logística. **Nenhum algoritmo ganha nesta base:** o Random Forest empata com a
logística e com o XGBoost (Passo 3). Ficamos com ele pela regra de escolha fixada antes do teste.

## Passo 4 · Interpretação

**As 5 variáveis mais importantes do M2** (queda da PR-AUC ao embaralhar, no teste): dias sem treino (0,038),
tempo de casa (0,024), treinos por semana (0,008), aberturas do app (0,003) e relógio ou % ao ar livre (0,001).
Segmento, canal, plano e indicação não acrescentam nada além do uso.

**Erros por segmento** (previsões fora da dobra, corte 0,50):

| Segmento | n | Saída real | Acima de 0,50 | Precisão | Recall | ROC-AUC no segmento |
| :-- | --: | --: | --: | --: | --: | --: |
| Ativos ao ar livre | 2.508 | 9,8% | 25% | 16% | 42% | 0,64 |
| Ativos em ambiente fechado | 2.158 | 8,2% | 14% | 14% | 23% | 0,62 |
| Novatos | 969 | 15,0% | 69% | 16% | 76% | **0,54** |
| Esporádicos | 569 | 18,6% | 68% | **24%** | **87%** | **0,67** |
| Parados | 102 | 26,5% | 100% | 26% | 100% | 0,48 |

O modelo separa melhor dentro dos Esporádicos. Nos Novatos ele quase não separa (0,54): marca quase todos pelo
tempo de casa curto.

## Passo 5 · Threshold com economia

> **Revisto em 12/12/2026 com a trilha de Negócios.** A primeira versão contava uma oferta (1 mês grátis ou 30% por 3
> meses) em todo contato do Caminho B e chegava aos cortes de 0,45 (esporádicos) e 0,55 (geral). Agora **o Caminho B
> não leva oferta**: na campanha de agosto, o cupom não mudou a saída do esporádico (−0,2 pp, sem significância), e o
> briefing de GenAI proíbe desconto. As ofertas ficam só no CS do Caminho A.

| Persona | Canal no Caminho B | Custo de um FP |
| :-- | :-- | --: |
| Esporádico com renovação à vista | WhatsApp sem oferta | R$ 0,40 |
| Novato recém-chegado | push de desafio (o único efeito medido nele: −7,2 pp) | R$ 0,00 |
| Ativo regular | push e e-mail | R$ 0,01 |
| Pagante parado | nenhum ("não acordar") | — |

- **Custo de um FN:** valor potencial mediano (margem de 12 meses + CAC de R$ 118) = **R$ 474,64**.
- **Tetos:** WhatsApp 1.500, CS 300 e CRM R$ 40 mil por mês. O Caminho A vem antes: 292 atendimentos de CS por mês
  (de 300), a R$ 13,5 mil.

A tabela completa (0,20 a 0,80) está em `saidas/modelo/thresholds.csv`; a curva, em `saidas/modelo/custo_threshold.png`.

**Uma escolha, não uma lista.** Sem a oferta, o corte de **menor custo** cai para o piso: 0,25 nos esporádicos (recall
de 100%, precisão de 18,8%) e 0,20 em novatos e ativos (precisão de 10,6%, igual à média). Com o contato quase de
graça, a conta manda falar com quase todos. **Não adotamos esse corte**, porque o custo de um falso positivo não é só o
do canal: há o cansaço com mensagens, o opt-out, a minimização de dados da LGPD e o risco de "acordar" quem ficaria. A
decisão, tomada com a trilha de Negócios, segue duas regras:

| Recorte | Regra | Corte | Precisão | Recall | FP | FN | Contatos por mês em 30/09 |
| :-- | :-- | --: | --: | --: | --: | --: | --: |
| **Esporádicos** (WhatsApp) | maior recall com precisão de pelo menos 20% | **0,40** | 21,1% | 95,3% | 377 | 5 | 176 WhatsApps |
| Novatos e Ativos (push e e-mail) | 0,55: não mandar push a quem o modelo não distingue | **0,55** | 16,9% | 26,5% | 744 | 418 | 501 pushes |

O mês fica em CS 292 de 300, WhatsApp 176 de 1.500, Caminho B a R$ 72,76 e **R$ 13,6 mil de R$ 40 mil** no total.
O teto não aperta mais: o que limita a lista é a regra de precisão.

> **Para o segmento Esporádico, acreditamos que o recall pesa mais porque** cada esporádico perdido leva o seu
> valor potencial (R$ 475), enquanto um WhatsApp a mais custa R$ 0,40. Como o grupo responde por 38% das saídas,
> deixar um esporádico de fora custa centenas de vezes mais que falar com um que ficaria. Por isso o corte é o de
> maior recall que ainda mantém pelo menos 1 em cada 5 contatados entre os que sairiam. **Queremos verificar** se o
> WhatsApp sem oferta, nas duas variantes do briefing (desafio de duas semanas e treino de retomada de 20 minutos),
> faz o esporádico registrar um treino em 7 dias e reduz a saída em 60 dias, contra 20% de controle sorteado.

Nos Novatos e Ativos, a **precisão** pesa mais: o modelo quase não distingue quem sai, e push em excesso cansa.

## Passo 6 · A base de 30/09

O M2 pontuou os 14.753 pagantes de 30/09. O gatilho do Caminho B é **score acima do corte da persona e renovação
ligada**. Para quem acaba de cruzar a faixa de 8 a 10 dias sem treinar, o contato sai nesse momento; quem já passou
dela entra na primeira rodada. Os Pagantes parados ficam fora de qualquer contato.

| Persona | Pagantes | Podem sair até 29/11 | Caminho A (CS) | Elegíveis ao B | Acima do corte | Contatados |
| :-- | --: | --: | --: | --: | --: | --: |
| Esporádico com renovação à vista | 2.630 | 903 | 425 | 478 | 352 | 777 |
| Ativo regular | 9.262 | 5.257 | 125 | 5.132 | 472 | 597 |
| Novato recém-chegado | 2.040 | 1.263 | 35 | 1.228 | 530 | 565 |
| Pagante parado | 821 | 204 | 119 | 85 | 85 | **0** |
| **Total** | 14.753 | 7.627 | 704 | 6.923 | 1.439 | 1.939 |

## Passo 7 · Três clientes reais

| Caso | user_id | Score | Corte | Persona | Plano | Canal | Dias sem treino | Corte | Ação |
| :-- | :-- | --: | --: | :-- | :-- | :-- | --: | :-- | :-- |
| (a) | u_0055bddd | 0,80 | 0,40 | Esporádico com renovação à vista | anual | web_pix | 70 | dentro | Caminho B: WhatsApp sem oferta |
| (b) | u_b083cd64 | 0,38 | 0,40 | Esporádico com renovação à vista | mensal | app_store | 6 | fora | sem contato do Caminho B: ficou de fora porque o Conselho aceitou esse risco |
| (c) | u_b4613e1b | 0,78 | 0,55 | Pagante parado | anual | web_pix | 85 | acima | nenhum contato: "não acordar" |

## Limites

- **O M2 separa pouco** (ROC-AUC de 0,68). Ele serve para ordenar uma lista curta dentro do teto, não para cravar
  quem sai.
- **O custo do FN é um teto:** supõe que o contato reteria a pessoa. Com o contato quase de graça, isso empurra o
  corte de menor custo para o piso; por isso o corte final segue a regra de precisão. O efeito do WhatsApp sem oferta
  ainda precisa ser medido com grupo controle.
- **Uma janela só** (31/07 → 60 dias), que contém a campanha de 10/08. A janela de 30/09 está fora do case.
- **Novatos:** 530 ficam acima do corte de 0,55, mas o modelo quase não os separa (AUC de 0,54 no segmento). Eles
  recebem push de desafio, que é grátis e funcionou na campanha.
- **Relógio e canal de aquisição** vêm do cadastro, um retrato, não um histórico na data do corte.
- **O score ordena o risco; não é a probabilidade de sair** (pesos de classe). A taxa real acima de cada corte está
  na tabela de thresholds.
