# Vitaliza · Plano de Inteligência de Retenção · Grupo 02

**MBA Inteli, Módulo 2.** Leonardo Molan, Marcos Antonio, Roberto Araujo, Rogerio Barreto e Vitor Fortunato.
Base de análise: 14.753 assinantes pagantes em 30/09/2026 (case v1).

Este repositório conta como o grupo partiu de um data room bruto e chegou a uma recomendação ao Conselho da Vitaliza,
acompanhada de um modelo que aponta quem vai sair e de um app que decide o que dizer a cada assinante. O texto segue a
ordem em que o trabalho aconteceu: o problema, os erros e as correções pelo caminho, as decisões e o que fica para quem
decidir. O registro completo de decisões, linha a linha, está no [Apêndice](#apêndice--registro-de-decisões).

> **Leitura rápida (5 minutos).** Leia o [Board Deck](saidas/board_deck.html) (6 slides) e a seção 6 deste arquivo.
> **Leitura completa (30 minutos).** Siga as partes na ordem.

## Sumário

1. [O problema](#1-o-problema)
2. [O que estamos entregando](#2-o-que-estamos-entregando)
3. [Primeiro ato · Arrumar a base e entender quem sai](#3-primeiro-ato--arrumar-a-base-e-entender-quem-sai)
4. [Segundo ato · A devolutiva e o que corrigimos](#4-segundo-ato--a-devolutiva-e-o-que-corrigimos)
5. [Terceiro ato · Do segmento ao score](#5-terceiro-ato--do-segmento-ao-score)
6. [Quarto ato · Do score à mensagem: banco com o Jev e geração ao vivo](#6-quarto-ato--do-score-à-mensagem-banco-com-o-jev-e-geração-ao-vivo)
7. [O artefato de Negócios em detalhe](#7-o-artefato-de-negócios-em-detalhe)
8. [O artefato de Tecnologia em detalhe](#8-o-artefato-de-tecnologia-em-detalhe)
9. [O que erramos, o que acertamos](#9-o-que-erramos-o-que-acertamos)
10. [Limites e próximos passos](#10-limites-e-próximos-passos)
11. [Como rodar](#11-como-rodar)
12. [Organização do repositório](#12-organização-do-repositório)
13. [Apêndice · Registro de decisões](#apêndice--registro-de-decisões)

---

## 1. O problema

A Vitaliza é um app de assinatura para quem treina. Em 30/09/2026, tinha 14.753 assinantes pagantes: 59% no plano anual,
70% pagando pela loja do celular, 62% sem relógio conectado e idade mediana de 47 anos. Quem diz por que entrou fala mais
de saúde (27%) do que de desempenho (15%).

O churn subiu: média de **6,6% ao mês em 2026**, contra 5,6% em 2025. São cerca de 930 cancelamentos por mês, e cada
um custa um CAC de R$ 118 para ser reposto, ou **R$ 110 mil por mês** só para manter a base do mesmo tamanho. Dois
terços das saídas passam pela App Store ou pelo Google Play, onde a Vitaliza não vê o botão de cancelar.

O Conselho pediu uma resposta para uma pergunta:

> **Em qual caminho investir o Plano de Inteligência de Retenção: reagir quando o assinante pede para sair (Caminho A)
> ou prever a saída e agir antes (Caminho B)?**

O teto de CRM é de R$ 40 mil por mês. A margem por mensalidade da loja é de R$ 29,72.

---

## 2. O que estamos entregando

O módulo tem duas trilhas, que se encontram no mesmo ponto: o assinante que vai receber, ou não, uma mensagem.

| Trilha | Pergunta que responde | Entrega principal | Onde está |
| :-- | :-- | :-- | :-- |
| **Negócios** | O que o Conselho deve aprovar, quanto custa e o que pode dar errado? | Board Deck de 6 slides, anexos A, B e C, planilha de ROI e briefings da IA generativa por persona | [`saidas/board_deck.html`](saidas/board_deck.html), [`saidas/anexos_board_deck.html`](saidas/anexos_board_deck.html), [`saidas/roi_board_deck.xlsx`](saidas/roi_board_deck.xlsx), `saidas/briefing_genai_*.md` |
| **Tecnologia** | Dá para apontar quem vai sair a tempo de agir, e o que dizer a cada um? | Modelo de churn (Random Forest), app de retenção, API do modelo e apresentação executiva de 3 slides | [`notebooks/06_modelo_churn.ipynb`](notebooks/06_modelo_churn.ipynb), [`src/app_retencao.py`](src/app_retencao.py), [`src/api_modelo.py`](src/api_modelo.py), [`saidas/apresentacao_executiva.html`](saidas/apresentacao_executiva.html) |

As duas trilhas usam os mesmos números. O corte do score que está no deck é o que o app aplica; o briefing que
Negócios escreveu é o que o app manda para a IA; o volume de mensagens da planilha de ROI é o que o modelo põe acima
do corte. Os arquivos `.html` são páginas: baixe e abra no navegador, porque o GitHub mostra só o código delas. O
índice de tudo o que está em `saidas/` fica em [`saidas/README.md`](saidas/README.md).

**A linha do tempo**

| Data | Marco |
| :-- | :-- |
| 07/11/2026 | Limpeza da base: fusos, contas de teste, regra de quem é pagante |
| 11/11 e 12/11/2026 | Análise exploratória, segmentação e personas |
| 15/11/2026 | **Artefato 1** entregue: Customer Segmentation Report (Negócios) e entrega parcial de Tecnologia |
| 12/12/2026 | Revisão depois da devolutiva dos professores |
| 12/12 a 17/12/2026 | **Artefato 2**: modelo de churn, app de retenção, Board Deck e planilha de ROI |

---

## 3. Primeiro ato · Arrumar a base e entender quem sai

### Antes de analisar, contar certo

O primeiro teste do grupo foi simples: a base limpa precisa reproduzir os números do enunciado. Testamos três regras
para dizer quando uma assinatura termina. Só uma, a do evento `assinatura_expirada`, bate exatamente com 14.237 (31/03),
14.319 (31/08) e 14.753 (30/09). A regra sugerida em aula, que também encerrava a assinatura no reembolso e no
chargeback, deixava de fora 4 contas que seguiram pagando.

No caminho, a base mostrou outros problemas:

- **Dois fusos no mesmo arquivo.** As lojas gravam em UTC, e o site, no horário de Brasília. Sem a conversão, 44 eventos
  de 30/09 pareciam ser de outubro, depois do corte.
- **O uso mensal contava só o app.** O `uso_mensal.csv` ignorava cerca de 30% dos treinos, os que vinham do Garmin e
  do Apple Health. Passamos a medir pelo `atividades.parquet`. O Garmin também gravava em UTC: corrigimos 207.954
  treinos.
- **Contas de teste.** 60 contas da própria empresa, com e-mail `@vitaliza.com.br`. Sem elas, os ativos caem de 14.813
  para 14.753, o número do enunciado.
- **Campos sujos.** 606 datas de nascimento padrão do sistema (1900 e 2031), sete grafias para dois sexos e 19.750
  valores de pagamento gravados como texto.

### O que a exploração mostrou

- **O aviso que antecede a saída.** A renovação automática desligada é a variável que mais separa quem sai: 94% dos
  anuais e 99% dos mensais que a desligaram saíram. Tratamos esse aviso como sinal, não como causa. Ele virou a base
  do Caminho A.
- **Uma comparação enganosa.** Comparados direto, o anual parece sair menos que o mensal (10,9% contra 24,7%). Mas o
  anual só pode sair na renovação. Entre quem podia sair, o anual sai mais: 46,4% contra 24,7%.
- **Dias sem treinar.** Até 7 dias sem treinar, a saída fica abaixo da média; no 8º dia, salta para 22%. Esse limiar
  depois foi revisto (seção 4).

### Segmentar e transformar em decisão

O k-means com as quatro variáveis da aula (treinos por semana, dias sem treino, tempo de casa e % ao ar livre), mais
aberturas do app e minutos por treino, separou cinco grupos. Dos cinco, saíram **quatro personas**, cada uma com uma
decisão:

| Persona | Pagantes em 30/09 | Sai em 60 dias | % das saídas | Valor por pessoa | Decisão |
| :-- | --: | --: | --: | --: | :-- |
| Esporádico com renovação à vista | 2.630 (18%) | 54% | 39% | R$ 322 | **Priorizar** |
| Ativo regular | 9.262 (63%) | 12% | 39% | R$ 364 | **Proteger** |
| Novato recém-chegado | 2.040 (14%) | 18% | 12% | R$ 475 | **Manter** |
| Pagante parado | 821 (6%) | 67% | 11% | R$ 322 | **Não acordar** |

A campanha de agosto, que tinha grupo controle, deu as primeiras provas de efeito. O desafio reduziu a saída do novato
em 7,2 pontos. O cupom não mudou nada no esporádico (−0,2 ponto, sem significância). No parado, quem recebeu mensagem
saiu mais que o controle (+8 pontos), o que deu origem à decisão de não acordar quem não usa. O cupom em massa foi
descartado: reter uma pessoa custava de R$ 502 a R$ 726, mais do que ela vale.

Esse foi o **Artefato 1**, entregue em 15/11/2026.

---

## 4. Segundo ato · A devolutiva e o que corrigimos

A devolutiva dos professores apontou falhas que o grupo não tinha visto. Em 12/12/2026, refizemos as etapas afetadas
no notebook [`05_revisao_pos_devolutiva.ipynb`](notebooks/05_revisao_pos_devolutiva.ipynb). Os números antigos ficaram
ao lado dos novos em [`docs/05_Revisao pos-devolutiva.md`](docs/05_Revisao%20pos-devolutiva.md).

| O que estava errado | Por que importava | O que fizemos |
| :-- | :-- | :-- |
| O registro dizia que as contas de teste saíam pelo e-mail, mas o script as removia pelo plano `cortesia` | O critério documentado não era o executado; os dois coincidiam nesta base por acaso | Um critério só, o e-mail, nas três tabelas; o plano virou conferência com aviso |
| Quem não treinou recebia 0% ao ar livre e 0 minuto por treino | Medidas que não existem para essa pessoa. O k-means isolava o grupo pelo zero e inflava a silhueta (0,55 caía para 0,26 sem eles) | Os 833 sem treino viraram **Parados por regra**; o k-means passou a rodar só em quem treinou |
| Minutos por treino quase não variavam entre os grupos | Variável que só acrescentava ruído | Retirada; ficou k = 4, mais os Parados (5 segmentos) |
| Segmentos só em 31/07 | O deck precisa falar da base de 30/09 | A base de 30/09 foi classificada pelo mesmo modelo de 31/07, sem treinar de novo, para "Esporádico" significar o mesmo nas duas datas |
| O limiar de 8 dias sem treino saiu de uma janela só | Um número de uma janela pode ser acaso | Refeito em três janelas: o salto aparece entre o 8º e o 10º dia. O gatilho virou uma faixa de 8 a 10 dias |

**O que ficou de pé.** Mesmo com 295 assinantes (2,1%) trocando de segmento, as quatro personas, a matriz de valor e
risco e as prioridades se mantiveram. A revisão reforçou uma decisão: o cupom nos ativos de ambiente fechado deixou de
ser significativo (−3,4 pontos, IC de −6,8 a +0,1), mais um argumento contra o cupom em massa.

**Os números do case.** No meio do módulo, circulou uma versão 2 do case, com outra base (27.901 pagantes) e outro CAC
(R$ 142). Na aula de 01/12, o professor de Negócios pediu para esquecer qualquer versão 2, e todo o trabalho seguiu na
v1: 14.753 pagantes e CAC de R$ 118.

---

## 5. Terceiro ato · Do segmento ao score

O segmento descreve grupos, mas não diz quem vai sair. Para o Caminho B, era preciso um número por assinante.

### Em quem treinar

O primeiro teste foi treinar o modelo na base toda. A AUC chegou a 0,88, mas pelo motivo errado: dos 6.943 anuais no
meio do contrato, só 10 saíram, e o modelo aprendia a data do contrato, que a Vitaliza já sabe. Treinamos então nos
**7.089 pagantes que podiam sair** na janela.

### Dois modelos, uma pergunta para cada caminho

- **M1**, com o aviso de renovação desligada, separa bem (PR-AUC de 0,69), mas quase toda a força vem do próprio aviso.
  Quem já desligou a renovação vai direto para o CS, sem modelo: é o Caminho A.
- **M2**, sem o aviso, treinado só em quem está com a renovação ligada (6.306 pagantes), responde à pergunta do Caminho
  B: quem vai sair antes de desligar? **É o modelo principal.**

### Três algoritmos, uma regra fixada antes

O Random Forest foi atribuído ao grupo pelo professor de Tecnologia, mas competiu com o XGBoost e uma rede neural (MLP)
nas mesmas condições: split 75/25, as mesmas 5 dobras e busca de hiperparâmetros pela PR-AUC. A regra foi escrita antes
do resultado: vence a maior PR-AUC média na validação cruzada do M2.

| Modelo (M2) | PR-AUC (CV) | ROC-AUC (CV) |
| :-- | --: | --: |
| **Random Forest** | **0,207 ± 0,031** | 0,644 |
| XGBoost | 0,205 ± 0,030 | 0,642 |
| Rede neural (MLP) | 0,139 ± 0,015 | 0,558 |
| Sorteio (referência) | 0,11 | 0,50 |

O Random Forest e o XGBoost empatam. O limite está nas variáveis, não no algoritmo. As que mais pesam são dias sem
treino, tempo de casa e treinos por semana; segmento, canal e plano não acrescentam nada além do uso. **O score separa
pouco:** ele ordena uma fila curta, e o sinal forte continua sendo a renovação desligada.

### O corte: o erro que ensinou mais

A primeira versão do corte pôs a oferta no custo de cada contato. Os cortes saíram em 0,55 no geral e 0,45 nos
esporádicos, com R$ 37,1 mil por mês, perto do teto. A revisão com a trilha de Negócios mostrou que o Caminho B não leva
oferta: o cupom não mudou a saída do esporádico, e o briefing proíbe desconto. Sem a oferta, o contato fica quase de graça
(R$ 0,40 o WhatsApp), e o corte foi refeito:

| Persona | Corte | Precisão | Recall | Ação acima do corte |
| :-- | --: | --: | --: | :-- |
| Esporádico | **0,40** | 21% | 95% | WhatsApp sem oferta |
| Novato e Ativo | **0,55** | 17% | 27% | Push (e e-mail no Ativo) |
| Parado | — | — | — | Nenhum contato |

O 0,40 é o maior recall com precisão de pelo menos 20%. O corte de menor custo cairia para 0,25, mas não foi adotado:
seriam 85 contatos a mais para pegar 5 saídas a mais, e o custo de um contato errado inclui cansaço, descadastro,
exposição de dados e o risco de acordar quem ficaria. No mês, isso dá **292 atendimentos de CS, 176 WhatsApps e 501
pushes e e-mails**, R$ 13,6 mil de R$ 40 mil.

---

## 6. Quarto ato · Do score à mensagem: banco com o Jev e geração ao vivo

Com o score, sabemos **quem** contatar. Falta decidir **o que dizer**. Aqui o grupo testou mais, errou mais e tomou a
decisão que mais pesa para o Conselho.

### As duas formas de produzir a mensagem

| | Geração ao vivo | Banco revisado + Jev |
| :-- | :-- | :-- |
| Como funciona | Na hora do envio, a IA generativa (Claude Sonnet 5.5) escreve um texto único para o assinante, com o segmento, o score e as variáveis dele no prompt | A IA generativa escreve os textos **uma vez**, a partir dos briefings de Negócios. O grupo revisa e aprova. No envio, o **Jev**, um modelo de decisão, escolhe no banco o texto que melhor serve àquele assinante |
| Quem olha antes de enviar | Ninguém | O grupo, antes de o texto entrar no banco |
| Onde está no app | Passo 5 | Passo 4 |
| Código | [`src/genai.py`](src/genai.py) | [`saidas/modelo/banco_mensagens.json`](saidas/modelo/banco_mensagens.json) e [`src/jev_escolha.py`](src/jev_escolha.py) |

O Jev (`typesafe/jev-1.13`) não escreve: escolhe numa lista e devolve a probabilidade de cada opção. As regras de
negócio (persona, ação, variante do teste A/B, plano) ficam no código, que filtra as candidatas antes. Quando a
confiança do Jev fica abaixo de 60%, vale uma regra fixa: o texto aprovado mais próximo do perfil.

### Como chegamos às duas

1. **12/12 · Começamos pela geração ao vivo.** Parecia o caminho natural: um texto sob medida para cada assinante.
2. **15/12 · Comparamos cinco modelos de IA generativa.** Haiku 5.5, Sonnet 5.5, GPT-5.6 Terra, Gemini 3.8 Flash e
   DeepSeek V4 Pro, com 30 mensagens, checagens automáticas e nota cega de dois avaliadores, sem IA como juíza. A
   regra, fixada antes, era o modelo mais barato com 100% das checagens e nota média de pelo menos 4. **Nenhum passou.**
   As médias ficaram entre 2,92 e 3,92, e a concordância entre os avaliadores foi de só 0,17: textos idênticos
   receberam notas diferentes. A nota de um texto isolado era ruído demais para decidir.
3. **15/12 · A lição virou o banco.** Se a qualidade não dá para garantir modelo a modelo, ela precisa ser garantida
   por gente, antes do envio. A IA escreveu 78 textos (US$ 0,75 no total, uma vez). O grupo leu cada um, reprovou
   os repetidos e os que fugiam do briefing, e aprovou 45. Nenhum perfil ficou sem mensagem: 45 combinações têm o texto exato, e 21 caem no vizinho
   mais próximo. O Sonnet 5.5 ficou como o modelo que escreve.
4. **15/12 · A geração ao vivo voltou.** A rubrica pede um app que chame a IA generativa com o segmento, o score e as
   variáveis no prompt. Ela voltou ao app ao lado do banco, para comparar e para rascunhar perfis novos, sem enviar a
   ninguém.
5. **17/12 · Números para decidir.** A pedido do professor de Tecnologia, as duas versões foram medidas lado a lado.

### Por que deixamos as duas

O grupo poderia ter entregado só uma. Escolheu manter as duas funcionando, medidas com o mesmo volume, porque a
escolha entre elas não é técnica: é uma troca entre personalização, controle e custo. Quem aprova o orçamento e responde
pelo risco de marca é o Conselho. O papel do grupo foi pôr os números na mesa:

| | Ao vivo | Banco revisado + Jev |
| :-- | --: | --: |
| Custo para montar | — | US$ 0,75, uma vez |
| Custo por mensagem | US$ 0,0042 | US$ 0,00007 (escolha do Jev) |
| Custo por mês (677 mensagens) | US$ 2,85 | US$ 0,05 |
| Custo em 12 meses | US$ 34,24 | US$ 1,32 |
| Prometeu preço ou desconto (amostra de 60) | 0 | 0, por construção |
| Citou dado de saúde | 0 | 0, por construção |
| Saiu do formato do canal | 1 (push com 122 caracteres; o limite é 120) | 0: o que reprova não entra |
| Presumiu o gênero ("bem-vindo!") | 8 de 20 novatos | Só o que o grupo aprovou |
| Texto único por pessoa | Sim | Não: 45 textos para 66 combinações |

**Como ler a tabela.** O custo de IA é pequeno nos dois casos perto dos R$ 15,1 mil do plano. Com o briefing limitando
os dados que o texto pode usar, a geração ao vivo usa as mesmas informações que a chave do banco, e as mensagens ficam
parecidas: a personalização extra é pequena. O risco dela não está no conteúdo (zero fugas de preço ou saúde), e sim em
não ter ninguém olhando antes do envio, o que apareceu no formato e no tom.

**A recomendação do grupo:** o banco revisado com o Jev envia, e a geração ao vivo fica para comparar e para escrever o
rascunho de cada perfil novo, que entra no banco depois da revisão. Se o Conselho preferir o texto único por pessoa,
a geração ao vivo já está pronta, e o custo de mudar é o da tabela. A comparação completa, com as mensagens lado a lado
para os mesmos assinantes, está em [`docs/07_App de retencao.md`](docs/07_App%20de%20retencao.md).

---

## 7. O artefato de Negócios em detalhe

### O Board Deck: a resposta ao Conselho

O [Board Deck](saidas/board_deck.html) responde à pergunta do Conselho em seis slides. Cada slide abre com uma pergunta
e um número.

| Slide | Pergunta | O que responde |
| :-- | :-- | :-- |
| 1 · Diagnóstico | O que está acontecendo e por que agir agora? | R$ 110 mil por mês em aquisição só para repor quem sai; churn de 6,6% ao mês, e a Vitaliza só enxerga 1 de cada 3 saídas a tempo de agir |
| 2 · Quem cancela | O que os dados dizem? | 39% das saídas vêm dos esporádicos, 1 em cada 5 pagantes; quatro personas, quatro decisões |
| 3 · As duas apostas | O que cada caminho entrega? | 2 de 3 saídas passam pela loja, onde o Caminho A não chega. A é mais rápido e mais barato; B é o único que alcança quem sai pela loja |
| 4 · A recomendação | O que vocês propõem? | Caminho faseado: agir já no aviso de renovação desligada (52% das saídas dão esse aviso) e prever a saída antes dele até a semana 10 |
| 5 · Plano e métricas | Quanto custa, quanto volta e como acompanhamos? | +72% de ROI no cenário realista, com R$ 15,1 mil por mês; playbook por persona e KPIs contra grupo controle |
| 6 · Riscos | O que pode dar errado e qual é o plano B? | Quatro riscos com sinal e plano B; o mais grave é o CS não segurar o esporádico |

**A recomendação: um caminho faseado.**

- **Semana 4.** O CS liga para o esporádico entre o aviso de renovação desligada e o fim do período pago, até 300
  atendimentos por mês, com grupo controle sorteado.
- **Semana 6.** Primeira leitura do piloto contra o controle.
- **Semana 10.** Score semanal no ar, mensagem escolhida pelo app no banco aprovado, e a decisão de escalar ou parar
  pelo uplift.

### O playbook por persona

| Persona | Gatilho | Canal e oferta | Custo por contato | Métrica contra o controle |
| :-- | :-- | :-- | :-- | :-- |
| Esporádico | Renovação desligada; ou score ≥ 0,40 | CS com oferta (anual: 1 mês grátis; mensal: 30% por 3 meses); ou WhatsApp do banco, sem oferta | R$ 18 + oferta; R$ 0,40 | Religa em 15 dias; treina em 7 |
| Novato | Score ≥ 0,55 | Push de desafio de duas semanas | ≈ R$ 0 | Treina em 7 dias |
| Ativo regular | Score ≥ 0,55 | Push e e-mail com o desafio do mês | R$ 0,01 | Entra no desafio em 14 dias |
| Pagante parado | Nenhum | Lista de exclusão | R$ 0 | Churn igual ao do controle |

### A planilha de ROI

A [planilha](saidas/roi_board_deck.xlsx) tem fórmulas: as células amarelas são premissas, e o resto recalcula. Um
cancelamento evitado vale R$ 474,64 (12 meses de margem mais o CAC que não precisa ser gasto). O custo do mês é de
R$ 15.083, somando o CS com a oferta, as mensagens, a IA e R$ 1.500 de infraestrutura.

| Cenário | Reversão no CS · nas mensagens | Cancelamentos evitados | ROI | Payback |
| :-- | :-- | --: | --: | --: |
| Pessimista | 10% · 0% | 28 | −11% | 14 meses |
| Realista | 15% · 10% | 54 | +72% | 5,3 meses |
| Otimista | 25% · 25% | 101 | +218% | 1,1 mês |

O plano só perde dinheiro se o CS reverter menos de 11,25% de quem desligou a renovação. É isso que a leitura da semana
6 confere.

### Os briefings da IA generativa

Negócios escreveu um briefing de sete campos para cada persona que recebe mensagem: segmento, objetivo, canal e
formato, tom, dados permitidos, o que nunca dizer, e métrica e teste. O briefing do esporádico, por exemplo, pede
um treino em 7 dias, por WhatsApp de até 300 caracteres, em tom de parceiro de treino, sem cupom, preço, dado de saúde
ou urgência, com duas variantes contra 20% de controle. Os três briefings estão em `saidas/briefing_genai_*.md`, e o
app os usa no prompt.

### Os anexos

- **Anexo A, diário de decisões:** as oito decisões que sustentam o deck, com as que mudaram depois de uma aula ou da
  devolutiva.
- **Anexo B, registro de uso de IA:** cada ferramenta de IA usada, para quê, o que ela propôs e o que o grupo fez com
  a proposta. As escolhas de segmento, corte, caminho e premissas do ROI são do grupo.
- **Anexo C, do score à mensagem:** três clientes reais e o que a Vitaliza faz com cada um. Um esporádico acima do
  corte recebe WhatsApp; um esporádico com score de 0,38, logo abaixo do corte, fica sem contato por risco aceito; e
  um parado com score de 0,78 fica sem contato, para não ser acordado.

---

## 8. O artefato de Tecnologia em detalhe

### Do dado bruto à mensagem, em quatro etapas

| Etapa | O que faz | Onde está |
| :-- | :-- | :-- |
| 1 · Base | Limpa e junta o data room; 14.753 pagantes em 30/09 | [`src/normaliza_datas.py`](src/normaliza_datas.py), [`docs/01_Limpeza de Base.md`](docs/01_Limpeza%20de%20Base.md), notebook 02 |
| 2 · Segmentos | k-means em quem treinou, Parados por regra | Notebooks [`03`](notebooks/03_segmentacao.ipynb), [`04`](notebooks/04_personas.ipynb), [`04b`](notebooks/04b_personas_revisao.ipynb) e [`05`](notebooks/05_revisao_pos_devolutiva.ipynb) |
| 3 · Score | Random Forest (M2) com corte por persona | [`notebooks/06_modelo_churn.ipynb`](notebooks/06_modelo_churn.ipynb), [`docs/06_Modelo de churn.md`](docs/06_Modelo%20de%20churn.md), [`saidas/modelo/metricas.md`](saidas/modelo/metricas.md) |
| 4 · Ação | App que lê o score, aplica o corte e escolhe a mensagem; API do modelo | [`src/app_retencao.py`](src/app_retencao.py), [`src/api_modelo.py`](src/api_modelo.py), [`docs/07_App de retencao.md`](docs/07_App%20de%20retencao.md) |

Cada número do modelo aponta para a célula do notebook que o gera, em `saidas/modelo/metricas.md`.

### O app de retenção

O app lê o mesmo modelo, o mesmo corte e o mesmo briefing do deck. Na tela, o fluxo tem cinco passos:

1. **Escolher o assinante:** os três clientes do deck, uma busca na base de 30/09 por persona ou um cliente simulado.
2. **O que o modelo diz:** score, corte da persona, persona, ação e as variáveis do assinante.
3. **Briefing da persona:** os sete campos escritos por Negócios, com a fonte na tela.
4. **Mensagem escolhida pelo Jev:** a escolha no banco aprovado, com a probabilidade de cada opção e a confiança, e uma
   checagem automática do texto (termos proibidos, tamanho, link e assinatura).
5. **Geração ao vivo:** o mesmo assinante, com o prompt montado na hora, para comparar.

O pagante parado não recebe mensagem, mesmo com score alto. Quem já desligou a renovação recebe um roteiro de CS, não
uma mensagem automática. Cada geração fica registrada com modelo, tokens, custo e tempo.

### O modelo encapsulado

A API local, em FastAPI, expõe as rotas `/saude` e `/prever`, para que o app ou um CRM peçam o score de um assinante.
Abre com dois cliques em `abrir_api.bat`.

### A apresentação executiva

A [apresentação de Tecnologia](saidas/apresentacao_executiva.html) tem três slides, como o professor pediu: o problema
em dados e as quatro etapas; o modelo e o corte; e do score à mensagem.

---

## 9. O que erramos, o que acertamos

O trabalho não seguiu uma linha reta. Os erros abaixo, todos registrados no Apêndice, mudaram o resultado final.

| O que tentamos | O que deu errado | O que ficou |
| :-- | :-- | :-- |
| Regra de fim de assinatura sugerida em aula | Não reproduzia os números do enunciado | Só `assinatura_expirada` encerra a assinatura |
| Contas de teste removidas pelo plano | O critério executado não era o documentado | Um critério só, o e-mail, com o plano como conferência |
| Zero para quem não treinou | Inflava a silhueta e criava um grupo artificial | Parados por regra, fora do k-means |
| Limiar de 8 dias sem treino | Saiu de uma janela só | Faixa de 8 a 10 dias, confirmada em três janelas |
| Modelo treinado na base toda | AUC de 0,88 pelo motivo errado: aprendia a data do contrato | Treino em quem podia sair; M2 sem o aviso de renovação |
| Corte com a oferta no custo do contato | Cortes altos e orçamento quase no teto | Caminho B sem oferta; 0,40 no esporádico e 0,55 nos demais |
| Um cliente com score de 0,54998 para ilustrar "abaixo do corte" | Aparecia igual ao corte de 0,55 | Outro esporádico, visivelmente abaixo (0,38 para o corte de 0,40) |
| Escolher a IA generativa pela nota cega | Nenhum modelo passou, e os avaliadores concordaram pouco (0,17) | Banco revisado por pessoas; o Sonnet 5.5 escreve |
| Roteiro de CS do esporádico com o briefing do Caminho B | Herdou a proibição de desconto, que vale só para a mensagem automática | Prompt do Caminho A corrigido; dois roteiros novos aprovados |
| Checagem de termos proibidos por palavra | "Separado" casava com "parado", e 10 pushes foram reprovados à toa | Regra corrigida para a palavra inteira |
| Checagem que reprovava "7 dias" no texto | Falso positivo vindo do próprio objetivo do briefing | Regra mantida, porque mudar a checagem depois de ver o resultado enviesaria a comparação |

Três hábitos atravessaram o trabalho: **fixar a regra antes de ver o resultado** (escolha do algoritmo, do modelo de IA
e do corte), **reproduzir o número oficial antes de analisar**, e **registrar a alternativa descartada** ao lado de
cada decisão.

---

## 10. Limites e próximos passos

- **O score separa pouco** (AUC de 0,64 na validação cruzada). Ele ordena a fila; o sinal forte é a renovação desligada.
  No novato, quase não separa (AUC de 0,54 no segmento).
- **Uma janela só.** O modelo foi treinado em 31/07 e envelhece. O plano prevê retreino trimestral.
- **Associação, não causa.** O efeito das mensagens ainda não foi medido. O teste com grupo controle está no campo 7 de
  cada briefing, e só o uplift decide escalar.
- **48% das saídas não dão o aviso de renovação desligada.** É para esses casos que o Caminho B existe.
- **LGPD.** Dado de saúde fica fora do prompt (art. 11), e a oferta nunca é decidida pelo score (art. 20).

---

## 11. Como rodar

**O app, no Windows:**

1. Baixe o projeto: no GitHub, **Code → Download ZIP**, e descompacte (ou use `git clone`).
2. Copie os arquivos do case (data room da Vitaliza) para `dados\brutos\`.
3. Dê dois cliques em **`rodar_app.bat`**.

Na primeira vez, o script instala o ambiente e prepara os dados, o que leva alguns minutos; depois, o app abre direto.
Se faltar o Python, o `.bat` abre a página de download (versão 3.12 ou mais nova, com "Add python.exe to PATH"). A chave
da OpenRouter é opcional: sem ela, a mensagem sai pela regra por chave, e só a geração ao vivo fica desligada. Com ela,
crie um arquivo `.env` na pasta com a linha `OPENROUTER_API_KEY=sua-chave`.

**A API do modelo:** dois cliques em `abrir_api.bat`.

**Os notebooks:** ative o ambiente (`.venv\Scripts\Activate.ps1` no PowerShell) e rode `jupyter lab`. Para recriar o
ambiente do zero: `py -m venv .venv` e depois `.venv\Scripts\python -m pip install -r requirements.txt`.

---

## 12. Organização do repositório

| Pasta ou arquivo | Conteúdo |
| :-- | :-- |
| `docs/` | Enunciado do case, dicionário de dados e um documento por etapa (01 a 07) |
| `dados/brutos/` | Arquivos originais do data room. Não alterar, mover nem apagar. Fora do Git |
| `dados/processados/` | Tabelas intermediárias geradas pela limpeza e pelas junções. Fora do Git |
| `notebooks/` | Notebooks de 02 (exploração) a 06 (modelo de churn) |
| `src/` | Código reutilizável: limpeza, modelo, app, API, banco de mensagens e comparações |
| `saidas/` | Resultados finais: deck, anexos, ROI, apresentação, gráficos e tabelas ([índice](saidas/README.md)) |
| `AGENTS.md` | Regras do projeto para o grupo e para os agentes de IA |
| `rodar_app.bat`, `abrir_api.bat` | Atalhos para abrir o app e a API |

A pasta `dados/` não vai para o Git (ver `.gitignore`): cada integrante guarda os arquivos localmente.

---

## Apêndice · Registro de decisões

Toda decisão de limpeza, análise, modelo e app, com o motivo, o critério e as linhas afetadas, na ordem em que foi
tomada. As linhas marcadas como **substituídas** foram mantidas, com a decisão nova logo abaixo, para mostrar o que
mudou e por quê.

| Data | Arquivo | Problema | Decisão | Critério | Linhas afetadas | Quem |
|------|---------|----------|---------|----------|-----------------|------|
| 07/11/2026 | assinaturas.csv | 60 contas de teste: e-mail `@vitaliza.com.br` em `usuarios.csv`, `plano_atual = cortesia`, `canal_cobranca = interno`, todas ativas e sem nenhum evento: não pagam | Remover **Substituída em 12/12/2026, após a correção do professor (ver abaixo).** | E-mail `@vitaliza.com.br` (critério da aula 2). Conferido em 11/11: são exatamente as 60 de `plano_atual == "cortesia"`. Sem elas, os ativos caem de 14.813 para 14.753, o número do enunciado | 60 removidas (32.643 → 32.583) | Rogerio |
| 07/11/2026 | eventos_assinatura.csv | Horários em dois fusos: lojas em UTC (terminados em "Z"), site em horário de Brasília | Corrigir: nova coluna `data_hora_brt` com tudo em Brasília (`America/Sao_Paulo`); `data_hora` original e `origem_fuso` mantidas para rastreio | Termina em "Z" → converter de UTC; senão → já é BRT. Horário de verão: abolido em 2019, não afeta dados de 2024–2026 | 186.323 convertidas; 89.242 mantidas | Rogerio |
| 07/11/2026 | eventos_assinatura.csv | 44 eventos pareciam posteriores ao corte (`2026-10-01T…Z`), mas em Brasília são de 30/09/2026 | Manter (consequência da conversão acima) | `data_hora_brt` < 01/10/2026 00:00 | 44 mantidas | Rogerio |
| 07/11/2026 | assinaturas.csv | `inicio` e `data_fim` só têm data, sem hora nem fuso | Manter sem conversão | Conferido contra `assinatura_expirada`: as 17.830 datas de fim batem com o dia em Brasília (1.406 não bateriam com o dia em UTC) | 0 | Rogerio |
| 07/11/2026 | assinaturas.csv | `data_fim` em branco | Manter a linha com a data vazia | Branco = assinatura ainda ativa; apagar essas linhas apagaria todos os ativos | 14.753 mantidas | Rogerio |
| 07/11/2026 | eventos_assinatura.csv | `plano` em branco em 6.734 eventos `renovacao_automatica_desligada` (além dos eventos de teste, que não têm plano) | Marcar para investigar; não preencher | O plano pode ser recuperado do `assinaturas.csv` se a análise precisar | 0 (só registro) | Rogerio |
| 11/11/2026 | eventos_assinatura.csv | Qual evento encerra a assinatura: só `assinatura_expirada` ou também `reembolso` e `chargeback` (regra sugerida no roteiro da aula 2) | Fim = `assinatura_expirada` | Só essa regra reproduz exatamente 14.237 (31/03), 14.319 (31/08) e 14.753 (30/09). Todo reembolso expira no mesmo dia; 4 chargebacks não encerraram a assinatura | 4 contas seguem ativas | Grupo |
| 11/11/2026 | eventos_assinatura.csv | Grupos da análise exploratória | Base = pagava em 30/06/2026; saiu = `assinatura_expirada` entre 01/07 e 30/09; ficou = o resto | Mesma função validada nos três números acima; taxa de 16,7% perto de três meses de churn (18,5%) | 14.059 na base: 2.343 saíram, 11.716 ficaram | Grupo |
| 11/11/2026 | uso_mensal.csv | O `uso_mensal` soma só os treinos de origem `app`; ignora Garmin e Apple Health (~30% dos treinos) | Medir treinos pelo `atividades.parquet`; do `uso_mensal`, usar só `sessoes_app` | Abr–jun/2026: uso_mensal 98.789 / 100.371 / 87.383 × só app 100.561 / 101.801 / 88.884 × todos 143.311 / 146.061 / 126.504 | 0 (escolha de fonte) | Grupo |
| 11/11/2026 | atividades.parquet | Treinos do Garmin em UTC (pico às 9h e 5.828 antes das 5h; app e Apple Health com pico às 6h) | Corrigir: −3h nos treinos de origem `garmin` (coluna `inicio_brt`, no notebook) | Mesmo padrão das lojas no log de assinaturas | 207.954 | Grupo |
| 11/11/2026 | atividades.parquet | Desde 15/04/2026, tipos em inglês (`run`, `walk`, `ride`, `strength`) convivem com os em português | Corrigir: traduzir para `corrida`, `caminhada`, `pedal`, `forca`; `hiit` fica como tipo próprio | Evitar partir "ao ar livre" em dois nomes | 376.930 | Grupo |
| 11/11/2026 | atividades.parquet | Treinos com duração 0 (3.649) ou acima de 4h (1.597) | Manter e marcar | Poucos; não mudam medianas | 0 | Grupo |
| 11/11/2026 | assinantes_30jun.csv | Plano e canal: retrato de 01/10 ou histórico | Usar o último evento pago até 30/06 | Evitar vazamento; conferido: nenhum plano mudou entre 30/06 e 01/10 | 0 | Grupo |
| 11/11/2026 | assinantes_30jun.csv | Ausências após as junções | Sem treino no período = 0 treino; sem evento de intenção = renovação ligada; sem chamado = 0; sem treino em 2026 = 181 dias sem treino e marca `sem_treino_2026` | A ausência tem significado conhecido em cada caso; nenhuma junção multiplicou linhas | 746 sem treino abr–jun; 336 sem treino em 2026 | Grupo |
| 11/11/2026 | análise exploratória | Comparar planos: o anual só pode sair na renovação | Comparar só quem podia sair (mensal, ou anual com renovação entre 01/07 e 30/09) | Sem o filtro, anual 10,9% × mensal 24,7%; com o filtro, anual 46,4% × mensal 24,7% | 6.278 anuais fora da comparação de planos | Grupo |
| 11/11/2026 | análise exploratória | `renovacao_desligada` é a variável que mais separa (Spearman 0,30) | Tratar como sinal antecipado da saída, não como motivo | 94% (anual) e 99% (mensal) de quem a desligou até 30/06 saiu | 0 | Grupo |
| 11/11/2026 | usuarios.csv | As mesmas 60 contas de teste (e-mail `@vitaliza.com.br`) | Remover, com o mesmo critério usado em `assinaturas.csv` | E-mail `@vitaliza.com.br` | 60 removidas (64.948 → 64.888) | Grupo |
| 11/11/2026 | usuarios.csv | 606 datas de nascimento impossíveis: 412 em 1900-01-01 e 194 em 2031-05-12, datas padrão do sistema (idade fora de 10–100 anos em 30/09/2026) | Corrigir: tratar como faltante (`idade` vazia) e marcar em `nascimento_invalido` | São campos não preenchidos gravados com valor padrão, não pessoas reais com essas idades (achado também da aula de 29/10) | 606 | Grupo |
| 11/11/2026 | usuarios.csv | `sexo` com sete grafias para dois valores (F, Fem, feminino, M, Masc, masculino) | Corrigir: padronizar em F/M; original mantido em `sexo_original` | Mesma informação, grafias diferentes | 24.803 regrafadas; 3.140 vazias mantidas | Grupo |
| 11/11/2026 | usuarios.csv | Contas sem nascimento (3.298) ou sem sexo (3.140) | Manter a linha com o campo vazio (diferente da base master da aula, que removeu essas contas) | Idade e sexo descrevem, mas não decidem a saída; remover tiraria pagantes reais da contagem | 0 | Grupo |
| 11/11/2026 | análise exploratória | Mediana de 6 dias sem treino entre quem saiu: é limiar de risco? | Usar **8 dias** como limiar **Substituída em 12/12/2026, após a correção do professor (ver abaixo).** | Dia a dia: 0–7 dias, saída de 11–15% (abaixo da média de 16,7%); no 8º dia, 22% | 0 | Grupo |
| 11/11/2026 | segmentação | População da segmentação | Pagantes ativos em 31/07/2026 pela regra validada | O slide fala em ~11.700 linhas, mas na aula de 05/11 esse número era o tamanho de um grupo numa base de ~20 mil contas | 14.032 | Grupo |
| 11/11/2026 | segmentação | Variáveis do k-means | As quatro da aula (treinos/semana, dias sem treino, tempo de casa, % ao ar livre) + aberturas do app/mês + minutos por treino; plano, canal e idade ficam fora **Substituída em 12/12/2026, após a correção do professor (ver abaixo).** | Aberturas separaram na EDA e não dependem de relógio; minutos por treino separam intensidade de frequência; categorias não são distância | 6 variáveis | Grupo |
| 11/11/2026 | segmentação | Escala das variáveis | log nas assimétricas, corte nos percentis 1 e 99, z-score | Mesma sequência da aula de 05/11; sem isso, o tempo de casa decidiria os grupos | 14.032 | Grupo |
| 11/11/2026 | segmentação | Sem treino nas 12 semanas | 0 treino, 0% ao ar livre, 0 minuto por treino **Substituída em 12/12/2026, após a correção do professor (ver abaixo).** | A ausência significa não ter treinado | 833 | Grupo |
| 11/11/2026 | segmentação | Semente e inicialização | `n_init = 10`, `random_state = 42`; silhueta em amostra de 6.000 com a mesma semente | Reprodutibilidade; com outra semente (7), Rand ajustado = 1,000 | 0 | Grupo |
| 11/11/2026 | segmentação | Número de grupos | k = 5 | Silhueta 0,29 (maior de k = 3 a 7); cotovelo em 5 (queda de 17% → 10%); Rand ≥ 0,97; separa novatos e esporádicos, que pedem ações diferentes. k = 3 (aula) e k = 4 testados e registrados no notebook | 0 | Grupo |
| 11/11/2026 | segmentação | Idade no agrupamento | Fora; só descreve | Com idade, a silhueta cai de 0,295 para 0,234 e os grupos quase não mudam (Rand 0,985); mediana de 46–47 anos em todos os segmentos | 0 | Grupo |
| 12/11/2026 | pagamentos.csv | 19.750 valores gravados como texto ("R$ 34,90", "R$ 299,90", "R$ 239,90") no meio de números | Corrigir na leitura: tirar "R$ " e trocar vírgula por ponto; o bruto não muda | O valor é o mesmo, só muda o formato; sem isso a soma do valor pago quebra | 19.750 convertidas | Grupo |
| 12/11/2026 | personas | Quantas personas | 4: os dois segmentos de ativos viram o "Ativo regular" | O guia do aluno pede 3 a 4 para a semana 5; os dois ativos têm risco baixo, valor alto e a mesma decisão | 8.675 assinantes juntados | Grupo |
| 12/11/2026 | personas | Critério de valor | Potencial: margem de 12 meses (receita líquida do canal menos R$ 4,20/mês) + CAC de R$ 118 | Roteiro da Aula 5 pede critério declarado; números do enunciado. Valor presente (já pago) calculado para comparar | 0 | Grupo |
| 12/11/2026 | personas | Gatilho do esporádico | Aviso de renovação desligada, não critério da persona | Com ele, 96% saem; sem ele, 17,6%. Chega antes da saída, então não é vazamento | 451 esporádicos | Grupo |
| 12/11/2026 | campanha_ago26.csv | Como medir o efeito da campanha | Saída de 10/08 a 29/09 entre quem podia sair, cada mensagem contra o controle do mesmo segmento, IC de 95% | Sorteio conferido: cada segmento tem a mesma proporção nos quatro grupos | 13.778 pagantes de 31/07 na campanha | Grupo |
| 12/11/2026 | personas | Novato: A validar ou Manter | Manter | Sai menos que a média (−2,9 pp) e o desafio reduz a saída em 7,4 pp (IC −13,9 a −0,9) | 0 | Grupo |
| 12/11/2026 | personas | Cupom em massa | Não usar | Funciona nos ativos, mas reter uma pessoa custa R$ 502 a R$ 726, mais do que ela vale | 0 | Grupo |
| 12/12/2026 | src/normaliza_datas.py | Correção 3.1: o registro dizia "contas de teste pelo e-mail", mas o script removia as assinaturas pelo plano `cortesia` | Um critério só, o e-mail `@vitaliza.com.br`, aplicado às três tabelas; a cortesia vira conferência com aviso | Os dois critérios pegam as mesmas 60 contas nesta base, mas só o e-mail é o critério documentado. Alternativa descartada: manter os dois filtros, que deixaria de avisar se divergissem | 0 (tabelas idênticas byte a byte) | Rogerio e Marcos |
| 12/12/2026 | usuarios.csv | `sistema` com cinco grafias (android, Android, ios, iOS, IOS) | Padronizar em android/ios; original em `sistema_original` | Mesma regra usada no sexo | 64.888 linhas com o campo padronizado (35.114 android, 29.774 ios) | Rogerio e Marcos |
| 12/12/2026 | segmentação | Correção 3.3: quem não treinou recebia 0% ao ar livre e 0 minuto, medidas que não existem para essa pessoa, e o k-means isolava esse grupo pelo zero | Marca `treinou_12s`; os sem treino são Parados por regra; o k-means roda só em quem treinou | Sem os 833, a silhueta do k = 2 cai de 0,55 para 0,26: era o zero que a inflava. Alternativa descartada: imputar a mediana, que inventaria um hábito que a pessoa não tem | 833 parados por regra; 13.199 no k-means | Rogerio e Marcos |
| 12/12/2026 | segmentação | Correção 3.3: minutos por treino quase não variam entre os grupos | Retirar a variável | Sem ela, a silhueta sobe em todos os k e os grupos de k = 4 quase não mudam (Rand 0,952); mediana entre 41 e 47 min nos grupos | 0 | Rogerio e Marcos |
| 12/12/2026 | segmentação | Quantos grupos entre quem treinou | k = 4, mais os Parados por regra (5 segmentos) | Silhueta 0,26 (empata com k = 2), cotovelo em 4, Rand mínimo 0,97 (k = 5 cai para 0,50). Alternativa descartada: k = 2, que junta novatos de um mês e esporádicos de um ano | 295 assinantes (2,1%) mudaram de segmento em relação à S5 | Rogerio e Marcos |
| 12/12/2026 | segmentação | Correção 2.1/3.3: segmentos só em 31/07 | Classificar a base de 30/09 com o mesmo modelo de 31/07 (mesma escala e mesmos centros), sem treinar de novo | Assim "Esporádico" significa o mesmo nas duas datas. Alternativa descartada: rodar o k-means de novo em 30/09, que mudaria a definição de cada grupo | 14.753 classificados (`segmentos_30set.csv`) | Rogerio e Marcos |
| 12/12/2026 | análise exploratória | Correção 3.5: o limiar de 8 dias saiu de uma só janela | Gatilho vira faixa de 8 a 10 dias sem treinar | Refeito em três janelas: o salto aparece no 9º dia (2º tri), no 8º (3º tri) e no 10º (60 dias após 31/07). Na base de 30/09 não há saída para medir | 682 pagantes de 30/09 na faixa | Rogerio e Marcos |
| 12/12/2026 | onboarding.csv | Objetivo em texto livre, com 17 mil formas de escrever | Agrupar por palavras-chave em seis temas; texto sem sentido vira "sem resposta útil" | Regras de palavra-chave no notebook 05, em ordem de prioridade. Limite: 30% sem resposta útil | 63.929 respostas | Rogerio e Marcos |
| 12/12/2026 | personas | Personas feitas sobre os segmentos de 15/11, revistos após a correção | Refazer as personas com `segmentos_31jul_v2.csv` (notebook 04b), sem mudar o 04 original | Mesmo código do 04, trocando só a entrada. As 4 personas, a matriz e as prioridades se mantêm; o cupom nos ativos de ambiente fechado deixa de ser significativo (−3,4 pp, IC −6,8 a +0,1), o que reforça "sem cupom em massa". CAC mantido em R$ 118 (valor do case nesta entrega) | 14.032 pagantes; 295 trocaram de segmento | Rogerio e Marcos |
| 12/12/2026 | modelo de churn | Em qual população treinar: os 14.032 pagantes de 31/07 ou os 7.089 que podiam sair na janela | Treinar nos 7.089 que podiam sair | Dos 6.943 anuais no meio do contrato, só 10 saíram: o modelo aprenderia a data do contrato, que a Vitaliza já sabe, e esconderia o sinal de uso. Alternativa descartada: a base toda, que dá AUC maior (0,88) pelo motivo errado | 6.943 fora do treino | Rogerio e Marcos |
| 12/12/2026 | modelo de churn | A renovação desligada prevê 97% das saídas e já é o Caminho A | Dois modelos: M1 com a renovação desligada (7.089) e M2 sem ela, treinado só em quem está com a renovação ligada (6.306). O M2 é o modelo principal, do Caminho B | O M2 responde à pergunta do Caminho B: quem vai sair antes de desligar. Quem já desligou vai para o CS sem modelo | 783 com renovação desligada fora do M2 | Rogerio e Marcos |
| 12/12/2026 | modelo de churn | Hiperparâmetros e classe minoritária | Random Forest com 300 árvores, `class_weight = balanced_subsample`, grade de 12 combinações escolhida pela PR-AUC em 5 dobras; split 75/25 estratificado; semente 42 | O peso espalha os scores de 0 a 1 e dá sentido ao corte de 0,20 a 0,80. O score ordena o risco, não é probabilidade | 0 | Rogerio e Marcos |
| 12/12/2026 | modelo de churn | % ao ar livre de quem não treinou nas 12 semanas | Valor −1 e a marca `treinou_12s` | A medida não existe para quem não treinou (mesmo princípio da correção 3.3); o −1 separa esse caso nas árvores sem inventar um hábito | 833 em 31/07 | Rogerio e Marcos |
| 12/12/2026 | modelo de churn | Corte do score (threshold) | Geral 0,55 e Esporádicos 0,45 **Substituída em 12/12/2026, após a revisão com a trilha de Negócios (ver abaixo).**: o menor custo total (FN = valor potencial mediano de R$ 474,64 com CAC de R$ 118; FP = WhatsApp + oferta) entre os cortes que cabem nos tetos | O custo mínimo fica em 0,25 a 0,35, mas o volume estoura os R$ 40 mil: quem decide o corte geral é o teto. Nos Esporádicos, o recall pesa mais (93% no corte de 0,45). Com os dois cortes: CS 292 de 300, WhatsApp 660 de 1.500, R$ 37,1 mil | 1.405 acima do corte em 30/09 (85 parados, que não recebem contato) | Rogerio e Marcos |
| 12/12/2026 | modelo de churn | Pagantes parados com score alto | Nenhum contato, mesmo acima do corte | Persona "não acordar" (04b): a campanha não mudou a saída deles e o contato pode lembrar a pessoa de cancelar | 821 em 30/09 | Rogerio e Marcos |
| 12/12/2026 | app de retenção | Provedor da IA generativa do app | OpenRouter, com uma chave própria do projeto e limite de gasto | Escolha pela melhor qualidade de texto sem desprezar o custo: uma chave dá acesso a vários modelos, e o app pode comparar a mensagem de mais de um para o mesmo cliente. Cada mensagem tem poucas centenas de tokens; o custo da demonstração fica em centavos. Só vão para o prompt dados pseudonimizados (user_id, segmento, score, plano, uso) | 0 | Rogerio e Marcos |
| 12/12/2026 | app de retenção | Modelo padrão da IA generativa | Claude Sonnet 5.5 via OpenRouter, com Gemini 3.8 Flash, GPT-5.6 Terra, DeepSeek V4 Pro e Haiku 5.5 no seletor | Melhor texto em português nos testes, a US$ 0,0037 por mensagem (medido no cliente u_0055bddd). Alternativa descartada: o mais barato (Haiku), porque a qualidade do texto pesa mais que uma diferença de frações de centavo | 0 | Rogerio e Marcos |
| 12/12/2026 | app de retenção | O que o prompt pode levar | Só o pseudônimo, a persona, o score, o corte, a ação, o plano, o canal, o tempo de casa, o uso e o relógio; o texto sai com `{primeiro_nome}` | Nome, e-mail, idade e cidade não saem do projeto; o score e o segmento entram marcados como "[interno]" e o briefing proíbe citá-los | 0 | Rogerio e Marcos |
| 12/12/2026 | app de retenção | Pagante parado e cliente abaixo do corte | Parado: o app não gera mensagem. Abaixo do corte: push de rotina, sem oferta. Renovação desligada: roteiro para o CS | As mesmas regras de ação do notebook 06 (célula C15), lidas do mesmo `modelo_rf.joblib` | 0 | Rogerio e Marcos |
| 12/12/2026 | modelo de churn | O Caminho B levava oferta no custo do falso positivo | Caminho B sem oferta: esporádico por WhatsApp (R$ 0,40), novato por push de desafio (R$ 0), ativo por push e e-mail (R$ 0,01); a oferta fica só no CS do Caminho A | Na campanha de agosto, o cupom não mudou a saída do esporádico (−0,2 pp, sem significância, 04b, célula 17), e o briefing de GenAI de Negócios proíbe desconto. No novato, o desafio foi o único efeito medido (−7,2 pp) | 0 | Rogerio e Marcos |
| 12/12/2026 | modelo de churn | Corte do score sem a oferta | Esporádicos: 0,40, o maior recall com precisão de pelo menos 20% (precisão 21,1%, recall 95,3%). Novatos e Ativos: 0,55 (precisão 16,9%, recall 26,5%) | O corte de menor custo cai para o piso (0,25 e 0,20), porque o contato fica quase de graça; ele é mostrado como referência (C14 e `custo_threshold.png`), mas não é adotado: o custo de um FP inclui cansaço, opt-out, minimização da LGPD e o risco de acordar quem ficaria. Mês: CS 292 de 300, WhatsApp 176 de 1.500, R$ 13,6 mil de R$ 40 mil | 1.439 acima do corte em 30/09 (85 parados, sem contato); 1.939 contatados (A + B) | Rogerio e Marcos |
| 12/12/2026 | modelo de churn | O cliente (b) tinha score de 0,54998, que aparece igual ao corte | Escolher o esporádico com o maior score pelo menos 0,02 abaixo do corte (u_b083cd64, score 0,38 para o corte de 0,40) | O Conselho precisa ver alguém visivelmente abaixo do corte para entender o risco aceito | 0 | Rogerio e Marcos |
| 12/12/2026 | app de retenção | Briefing do Esporádico no app | Transcrito em `src/briefings.py` da fonte única da trilha de Negócios (`board-deck-v1:saidas/briefing_genai_esporadico.md`, commit fffadbf), sem a marca provisória e com a fonte na tela; Negócios avisa se mudar | O app precisa do texto em tempo de execução; copiar o .md criaria duas fontes | 0 | Rogerio e Marcos |
| 12/12/2026 | app de retenção | Checagem do texto gerado | WhatsApp do esporádico: até 300 caracteres, um único `{link_treino}`, assinatura da Vitaliza, sem preço, desconto, renovação, cobrança nem dias em número; variantes A e B escolhidas na tela | Regras do campo 3 e do campo 6 do briefing de Negócios | 0 | Rogerio e Marcos |
| 14/12/2026 | modelo de churn | Algoritmo do modelo de churn | Random Forest, depois de competir com XGBoost e rede neural (MLP) no mesmo split e nas mesmas 5 dobras; regra fixada antes: maior PR-AUC média na CV do M2 | M2: RF 0,207 ± 0,031, XGBoost 0,205 ± 0,030 (empate), MLP 0,139. O teto está nas variáveis, não no algoritmo (notebook 06, C07b) | 0 | Rogerio e Marcos |
| 14/12/2026 | app de retenção | Escolha do modelo de GenAI da mensagem | Regra fixada antes do resultado: o modelo mais barato que passe em 100% das checagens automáticas e tenha nota média ≥ 4 (notas cegas de 1 a 5 do Rogerio e do Marcos, sem LLM como juiz). Até a nota sair, o padrão segue Claude Sonnet 5.5 | 5 modelos do seletor × 3 esporádicos acima do corte × variantes A e B = 30 mensagens (`src/compara_modelos.py`). Aguarda recarga da OpenRouter | 0 | Rogerio e Marcos |
| 15/12/2026 | app de retenção | Resultado automático da comparação de GenAI (antes das notas) | Passam em 100% das checagens: Haiku 5.5 (US$ 0,0004 por mensagem), Gemini 3.8 Flash (US$ 0,0014) e GPT-5.6 Terra (US$ 0,0024). Sonnet 5.5: 93% (US$ 0,0040). DeepSeek V4 Pro: 1 mensagem em 6 (o raciocínio esgota os tokens), descartado | As 2 reprovações do Sonnet vieram de "nos próximos 7 dias", o objetivo do briefing, que a checagem de dias em número pega: é um falso positivo, mas a checagem não foi mudada depois do resultado. A escolha final espera as notas cegas (`saidas/modelo/comparacao_genai_cega.md`) | 25 mensagens, US$ 0,06 no total | Rogerio e Marcos |
| 15/12/2026 | app de retenção | Como a mensagem chega ao assinante | Banco de mensagens escrito uma vez pela IA generativa (54 textos, 51 aprovados nas checagens, US$ 0,25) e escolha por assinante feita pelo Jev (`typesafe/jev-1.13`), com as regras de negócio no código e a regra por chave quando a confiança fica abaixo de 60%. Sem geração na hora | Texto revisável antes do envio, o mesmo texto por célula do teste A/B, nenhuma dependência da IA generativa no envio e escolha a cerca de US$ 0,00007 em 0,5 s. Decisão do Rogerio, que preferiu o Jev puro ao modelo híbrido | (a): Jev escolhe m03 com 79% de confiança | Rogerio e Marcos |
| 15/12/2026 | app de retenção | Modelo que escreve o banco de mensagens | Claude Sonnet 5.5 continua, por decisão do Rogerio; o banco não é refeito | Nenhum modelo passou na regra (média ≥ 4 com 100% das checagens). Médias dos dois avaliadores: Haiku 3,92; Sonnet 3,83; GPT 3,67; Gemini 2,92; DeepSeek 4,00 com 1 só mensagem válida. A nota de um texto isolado é ruidosa: concordância de 0,17 entre os avaliadores, e os itens 12 e 23, de texto idêntico, receberam notas diferentes. A qualidade fica garantida pela revisão humana do banco, e como o banco é escrito uma vez, a diferença de custo é de centavos (Anexo B) | 25 mensagens com nota dos dois avaliadores | Rogerio e Marcos |
| 15/12/2026 | app de retenção | Fechamento do banco de mensagens | Fica no ar só o que os dois avaliadores aprovarem (filtro pronto em `jev_escolha.py`, ligado depois da revisão do Marcos, issue #5). Rogerio aprovou 31 de 51. A regra por chave passa a cair no texto aprovado mais próximo quando a combinação exata foi reprovada | Com as aprovações do Rogerio, 52 de 54 combinações têm candidata (31 exatas, 21 vizinhas); faltam só os roteiros de CS do Esporádico | 20 mensagens reprovadas, a maioria por repetição | Rogerio e Marcos |
| 15/12/2026 | app de retenção | Roteiro de CS do Esporádico (m49 e m50) | Corrigir o prompt do Caminho A e gerar de novo só essas duas mensagens, que esperam a revisão dos dois | O prompt herdava do briefing do Esporádico a proibição de desconto e renovação, que vale para a mensagem automática do Caminho B, não para o CS; sem isso, os 425 esporádicos do Caminho A ficavam sem roteiro | US$ 0,01 | Rogerio e Marcos |
| 15/12/2026 | app de retenção | Banco de mensagens fechado | Ficam no ar as 23 mensagens aprovadas pelo Rogerio e pelo Marcos (issue #5); filtro ligado por padrão no `jev_escolha.py` | Regra combinada: só o que os dois aprovaram. Cobertura: nenhum grupo sem candidata; 23 das 54 combinações com texto exato, 31 caem no vizinho | Menos variedade de texto; Jev com 8 candidatas no cliente (a) em vez de 15 | Rogerio e Marcos |
| 15/12/2026 | apresentação executiva | Tamanho da apresentação de Tecnologia | Enxugada de 6 para 3 slides: o problema em dados e as etapas técnicas; o modelo e o corte; do score à mensagem | O professor pediu "dois ou três slides" (Aula 4 de Tecnologia, transcrição de 05/11); os 6 slides do guia são o Board Deck, de Negócios | Os slides antigos de segmentos e gatilho viram uma tabela e uma nota no slide 1; o detalhe fica na documentação | Rogerio |
| 15/12/2026 | app de retenção | Briefings do Novato e do Ativo | Passam a ser os de Negócios (board-deck-v1, commit 2b66175), com variantes A/B por persona. Novato: mensagens aprovadas continuam (servem às duas variantes). Ativo: objetivo vira "entrar no desafio do mês em 14 dias", com push + e-mail; as 12 mensagens antigas ficam marcadas como substituídas e 24 novas vão à revisão | Briefing escrito pelo negócio (rubrica de Negócios, Alinhamento ambidestro); no 04b o desafio reduziu a saída do ativo em 3,2 pp e o conteúdo não teve efeito | US$ 0,48 para gerar as 24; até a revisão, o Ativo do Caminho B fica sem mensagem no app | Negócios, Rogerio e Marcos |
| 15/12/2026 | app de retenção | Quem aprova o banco de mensagens | Daqui para frente, só o Rogerio, na sessão; o que Rogerio e Marcos decidiram em m01 a m54 fica como está. Aprovadas as 24 do Ativo (m55 a m78), sem a frase de descadastro | Decisão do Rogerio | Banco com 45 mensagens no ar; nenhum perfil sem candidata | Rogerio |
| 15/12/2026 | app de retenção | Geração ao vivo no app | Volta um botão que chama a IA generativa com o prompt montado na hora para o assinante (segmento, score, corte e variáveis), ao lado da escolha do Jev no banco | O guia do aluno pede um app que consome uma API de IA generativa para gerar o texto, e a rubrica (Integração Preditivo-Generativo, 40%) pede o prompt com segmento, score e variáveis | O texto ao vivo não vai ao cliente; só o que passou pela revisão humana | Rogerio |
| 17/12/2026 | app de retenção | Geração ao vivo × banco revisado, com números | A pedido do professor Cesar, as duas versões ficam no repositório e a comparação vai para o doc 07: US$ 0,0042 por mensagem ao vivo (US$ 2,85 por mês para 677 mensagens) contra US$ 0,75 uma vez + US$ 0,05 por mês no banco (Jev a US$ 0,00007 por escolha, o mesmo do Board Deck); 0 de 60 mensagens ao vivo prometeram preço ou desconto ou citaram saúde, 1 saiu do formato e 8 presumiram o gênero | Com o briefing restringindo os dados, a personalização extra da geração ao vivo é pequena, e o banco garante revisão humana antes do envio | O banco segue como a versão que envia; a geração ao vivo fica no passo 5 para comparar e rascunhar perfis novos | Rogerio |
