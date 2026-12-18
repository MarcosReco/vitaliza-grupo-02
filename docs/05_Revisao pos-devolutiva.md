# Revisão pós-devolutiva (trilha de tecnologia)

Registro do que mudamos depois da correção da entrega parcial (semana 5). O código, com as saídas e os
gráficos, está em [`notebooks/05_revisao_pos_devolutiva.ipynb`](../notebooks/05_revisao_pos_devolutiva.ipynb);
o perfil revisto, em [`saidas/perfis_v2.md`](../saidas/perfis_v2.md); as decisões, no
[registro de decisões](../README.md#apêndice--registro-de-decisões). O trabalho foi feito no branch `devolutiva-tecnologia`.

**O que não mudamos:** o notebook `03_segmentacao.ipynb`, o `segmentos_31jul.csv` e o `perfis.md` ficam como foram
entregues. As tabelas novas têm o sufixo `_v2` ou a data de 30/09, e a página mostra o número antigo ao lado do
novo.

---

## O que a correção apontou e o que fizemos

| # | Ponto da correção | O que fizemos | Mudou número? |
| :-- | :-- | :-- | :-- |
| 1 | 3.1 · O registro diz que as contas de teste saem pelo e-mail, mas o script removia pelo plano `cortesia` | `src/normaliza_datas.py` usa só o e-mail, nas três tabelas; a cortesia vira conferência, com aviso | Não. As três tabelas processadas saíram idênticas byte a byte |
| 2 | 3.3 · Quem não treinou recebeu 0% ao ar livre e 0 minuto | Marca `treinou_12s`; os 833 sem treino são **Parados por regra**; o k-means roda nos 13.199 que treinaram | Sim, pouco (abaixo) |
| 3 | 3.3 · Minutos por treino quase não variam | Testado com e sem: sai | Sim, junto com o item 2 |
| 4 | 3.2 · A exploração não usou as variáveis, a população e a janela do k-means | As seis variáveis exploradas em 31/07, nas 12 semanas do agrupamento, com comentário de cada distribuição | Não |
| 5 | 3.2 e 3.4 · A base e os segmentos não foram descritos além do modelo | Perfil por plano, canal, aquisição, relógio, sistema, idade, objetivo do onboarding e suporte | Não. É informação nova |
| 6 | 2.1 · Falta a ponte entre 31/07 e 30/09 | 14.032 − 1.494 + 2.215 = 14.753 | Não |
| 7 | 2.1 e 3.3 · Os segmentos não foram aplicados a 30/09 | O mesmo modelo de 31/07 classifica os 14.753 de 30/09 | Não. É tabela nova |
| 8 | 3.5 · O limiar de 8 dias saiu de um só trimestre | Refeito em três janelas: o gatilho vira uma faixa de 8 a 10 dias | Sim |

Achado na revisão, fora da correção: o campo `sistema` tinha cinco grafias (`android`, `Android`, `ios`, `iOS`,
`IOS`). Padronizado em `android` e `ios`, com o original em `sistema_original`.

## Passo 2 · Quem são os 14.032 assinantes de 31/07

- **Plano e cobrança:** 59% no anual; 70% pagam pela loja (App Store 36%, Google Play 34%).
- **Aquisição:** orgânico 32%, anúncio pago 28%, indicação 15%, influenciador 15%, parceria corporativa 10%.
- **Relógio:** 62% sem relógio conectado.
- **Objetivo declarado no onboarding** (texto livre, agrupado por palavras-chave em seis temas): 30% sem resposta
  útil; saúde física e mental somam 27%, à frente de desempenho (15%) e de estética e peso (12%).
- **Idade:** mediana de 47 anos. **Suporte:** 9% abriram chamado nas 12 semanas.

**As variáveis do agrupamento, na mesma população e janela do k-means:** o % de treinos ao ar livre tem **dois
picos**, perto de 15% e de 80%, com quase ninguém no meio. Essa é a divisão entre os dois grupos de ativos, que
agora aparece antes do agrupamento. Os minutos por treino têm um pico só, entre 40 e 50 minutos.

## Passos 3 e 4 · O k-means sem o zero artificial

| k (só quem treinou) | Silhueta com minutos | Silhueta sem minutos | Queda da inércia (sem minutos) | Rand mínimo (sem minutos) |
| --: | --: | --: | --: | --: |
| 2 | 0,23 | 0,26 | — | 0,95 |
| 3 | 0,21 | 0,24 | 17% | 0,96 |
| **4** | 0,22 | **0,26** | **16%** | **0,97** |
| 5 | 0,22 | 0,23 | 10% | 0,50 |
| 6 | 0,21 | 0,24 | 11% | 0,94 |
| 7 | 0,20 | 0,23 | 7% | 0,96 |

- Sem os 833, a silhueta do k = 2 cai de **0,55 para 0,26**: era o zero que a inflava.
- Sem os minutos, a silhueta sobe em todos os k, e os grupos de k = 4 quase não mudam (Rand de 0,952 entre as
  versões). **Os minutos saem.**
- **k = 4 entre quem treinou**: empata com k = 2 na silhueta, tem o cotovelo e é o mais estável; o k = 2 juntaria
  novatos de um mês e esporádicos de um ano. Com outra semente, Rand de 1,000.
- Com os Parados por regra, continuam **cinco segmentos**.

## Passo 5 · Antes e depois

| Segmento | % da base (S5 → revisto) | Saída 60d, quem podia sair | % das saídas |
| :-- | --: | --: | --: |
| Ativos ao ar livre | 33,8% → 34,0% | 13,0% → 12,5% | 22,7% → 22,2% |
| Ativos em ambiente fechado | 28,0% → 27,8% | 11,0% → 10,7% | 16,7% → 16,1% |
| Novatos | 11,9% → 11,5% | 18,1% → 17,7% | 12,9% → 12,3% |
| **Esporádicos** | 20,4% → 20,7% | **51,8% → 54,0%** | **36,6% → 38,4%** |
| Parados | 6,0% → 5,9% | 66,9% → 66,9% | 11,0% → 11,0% |

Só 295 assinantes (2,1%) trocaram de segmento, e a ordem dos riscos é a mesma. O número que muda a mensagem é o
dos Esporádicos: **38% das saídas** (eram 37%) e **54% de saída** entre quem podia sair (eram 52%).

## Passo 6 · Quem são as pessoas de cada segmento

| Segmento | Anual | Relógio | Indicação | Influenciador | Desempenho como objetivo | Abriu chamado |
| :-- | --: | --: | --: | --: | --: | --: |
| Ativos ao ar livre | 53% | 33% | 16% | 14% | 20% | **16%** |
| Ativos em ambiente fechado | 50% | 35% | 15% | 14% | 5% | 3% |
| Novatos | 38% | 41% | 13% | **28%** | 16% | 6% |
| Esporádicos | **82%** | **50%** | 16% | 13% | 20% | 9% |
| Parados | 99% | 37% | 13% | 13% | 19% | 2% |

- O canal de cobrança não distingue ninguém: cerca de 70% pagam pela loja em todos os segmentos.
- **Ativos ao ar livre:** quase metade dos chamados é técnica, sobre GPS e rota gravada errada. Produto vem antes de
  conteúdo.
- **Ativos em ambiente fechado:** entram por saúde, não por desempenho, e quase não reclamam. Conteúdo novo é o que
  segura.
- **Novatos:** o dobro de vindos por influenciador. A boas-vindas deve conversar com a promessa do influenciador.
- **Esporádicos:** o grupo com mais relógio. O relógio é o canal mais direto com eles.
- **Parados:** quase não procuram o suporte. Não reclamam: pararam.

**Pista para o artefato 2:** os 953 chamados sobre GPS e rota vieram todos de Android e só em maio e junho de 2026.
Quem reclamou e ficou até 31/07 não saiu mais que os outros (19% contra 21%), mas quem saiu antes de 31/07 não está
nesta base. Vale testar se a falha explica parte da alta do churn no 2º trimestre.

## Passo 7 · Da base de 31/07 à de 30/09

| Ponte | Assinantes |
| :-- | --: |
| Pagantes em 31/07 | 14.032 |
| (−) saíram até 30/09 | 1.494 |
| (+) entraram e seguem ativos em 30/09 | 2.215 |
| (=) pagantes em 30/09 | 14.753 |

Outros 63 entraram depois de 31/07 e saíram antes de 30/09.

Em 30/09, o **mesmo modelo** (mesma escala, mesmos centros) classifica a base: Ativos ao ar livre 34,4%, Ativos em
ambiente fechado 28,4%, Novatos 13,8%, Esporádicos 17,8% e Parados 5,6%. Dos 12.538 que estão nas duas bases, 73,8%
ficaram no mesmo segmento. Em 30/09 não há saída para medir (é o corte do case): essa base é a que o modelo de
previsão do artefato 2 vai pontuar.

## Passo 8 · O limiar em três janelas

| Janela | Média | 7 dias | 8 dias | 9 dias | 10 dias |
| :-- | --: | --: | --: | --: | --: |
| 31/03 → 2º trimestre | 19,6% | 21% | 22% | **31%** | 29% |
| 30/06 → 3º trimestre (S5) | 16,7% | 14% | **22%** | 22% | 25% |
| 31/07 → 60 dias | 10,5% | 11% | 11% | 12% | **20%** |

O salto do 8º dia da S5 não se repete no mesmo dia nas outras janelas. O que se repete é o desenho: até uma
semana sem treinar, a saída fica perto da média, e o salto forte aparece entre o 8º e o 10º dia. **O gatilho deixa
de ser "a partir de 8 dias" e vira "de 8 a 10 dias sem treinar":** a Vitaliza começa a olhar no 8º dia e age até o
10º. Em 30/09, 682 pagantes (4,6%) estão nessa faixa, 245 deles esporádicos.

## Limites

- A segmentação continua fraca (silhueta de 0,26): os grupos se tocam nas bordas.
- O tema do objetivo vem de palavras-chave num texto livre; 30% não deram resposta útil.
- A pista do GPS é associação, não causa.
