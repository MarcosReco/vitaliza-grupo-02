# Modelo de churn

Registro da sexta etapa, a primeira do Artefato 2 na trilha de tecnologia. O código, com as saídas e os
gráficos, está em [`notebooks/06_modelo_churn.ipynb`](../notebooks/06_modelo_churn.ipynb). As tabelas estão em
`dados/processados/scores_30set.csv` e `saidas/modelo/`, e cada número tem a célula de origem em
[`saidas/modelo/metricas.md`](../saidas/modelo/metricas.md). As decisões estão no [`decisoes.md`](../decisoes.md).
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

## Passo 3 · Desempenho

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
e o sorteio, mas empata com a regressão logística. **O Random Forest não ganha da logística nesta base.** Ficamos
com ele porque é o algoritmo do grupo e porque não perde em nada.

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

- **Custo de um FN:** valor potencial mediano (margem de 12 meses + CAC de R$ 118) = **R$ 474,64**.
- **Custo de um FP:** WhatsApp (R$ 0,40) mais a oferta do CS dada a quem ficaria (R$ 25 no anual, R$ 35,91 no mensal).
- **Tetos:** WhatsApp 1.500, CS 300 e CRM R$ 40 mil por mês. O Caminho A vem antes: 292 atendimentos de CS por mês
  (de 300), a R$ 13,5 mil.

A tabela completa (0,20 a 0,80) está em `saidas/modelo/thresholds.csv`. O custo total é mínimo por volta de 0,25 a
0,35, mas nessa faixa o volume da base de 30/09 estoura o orçamento. **Quem decide o corte geral é o teto.**

| Corte | Recorte | Precisão | Recall | FP | FN | Custo total | Contatos/mês em 30/09 |
| --: | :-- | --: | --: | --: | --: | --: | --: |
| **0,55** | Geral | 19,5% | 36,5% | 1.056 | 446 | R$ 249 mil | 620 |
| **0,45** | Esporádicos | 23,2% | 93,4% | 328 | 7 | R$ 14 mil | 159 |

Com os dois cortes juntos, o mês fica em CS 292 de 300, WhatsApp 660 de 1.500 e **R$ 37,1 mil de R$ 40 mil**.

> **Para o segmento Esporádico, acreditamos que o recall pesa mais porque** cada esporádico perdido leva o seu
> valor potencial (R$ 475), enquanto um contato a mais custa R$ 0,40 de WhatsApp e, no pior caso, R$ 25 a R$ 36 de
> oferta. Como o grupo responde por 38% das saídas, deixar um esporádico de fora custa muito mais que falar com um
> que ficaria. **Queremos verificar** se o WhatsApp, com o relógio como segundo canal, reduz a saída dos esporádicos
> com renovação ligada e score acima de 0,45 contra um grupo controle sorteado, já que push e e-mail não mudaram nada
> nesse grupo na campanha de agosto.

No geral, o corte é mais alto: Ativos e Novatos saem pouco e respondem a push e desafio, que são grátis. Ali a
precisão pesa mais.

## Passo 6 · A base de 30/09

O M2 pontuou os 14.753 pagantes de 30/09. Os Pagantes parados ficam fora de qualquer contato.

| Persona | Pagantes | Podem sair até 29/11 | Caminho A | Elegíveis ao B | Acima do corte | Contatados |
| :-- | --: | --: | --: | --: | --: | --: |
| Esporádico com renovação à vista | 2.630 | 903 | 425 | 478 | 318 | 743 |
| Ativo regular | 9.262 | 5.257 | 125 | 5.132 | 472 | 597 |
| Novato recém-chegado | 2.040 | 1.263 | 35 | 1.228 | 530 | 565 |
| Pagante parado | 821 | 204 | 119 | 85 | 85 | **0** |
| **Total** | 14.753 | 7.627 | 704 | 6.923 | 1.405 | 1.905 |

## Passo 7 · Três clientes reais

| Caso | user_id | Score | Corte | Persona | Plano | Canal | Dias sem treino | Corte | Ação |
| :-- | :-- | --: | --: | :-- | :-- | :-- | --: | :-- | :-- |
| (a) | u_0055bddd | 0,800 | 0,45 | Esporádico com renovação à vista | anual | web_pix | 70 | dentro | Caminho B: WhatsApp + oferta |
| (b) | u_0597e6f3 | 0,550 | 0,55 | Novato recém-chegado | mensal | app_store | 3 | fora, por menos de 0,001 | push e e-mail de rotina: ficou de fora porque o Conselho aceitou esse risco |
| (c) | u_b4613e1b | 0,775 | 0,55 | Pagante parado | anual | web_pix | 85 | acima | nenhum contato: "não acordar" |

## Limites

- **O M2 separa pouco** (ROC-AUC de 0,68). Ele serve para ordenar uma lista curta dentro do teto, não para cravar
  quem sai.
- **O custo do FN é um teto:** supõe que o contato reteria a pessoa. O efeito do WhatsApp e da oferta ainda
  precisa ser medido com grupo controle.
- **Uma janela só** (31/07 → 60 dias), que contém a campanha de 10/08. A janela de 30/09 está fora do case.
- **Novatos:** 530 ficam acima do corte, mas o modelo quase não os separa. Vale avaliar se o desafio por push, que
  é grátis e funcionou na campanha, substitui o WhatsApp com oferta para eles.
- **Relógio e canal de aquisição** vêm do cadastro, um retrato, não um histórico na data do corte.
- **O score ordena o risco; não é a probabilidade de sair** (pesos de classe). A taxa real acima de cada corte está
  na tabela de thresholds.
