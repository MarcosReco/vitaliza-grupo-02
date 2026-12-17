# Briefing de GenAI · Esporádico com renovação à vista

Briefing de negócio que a trilha de Tecnologia usa no prompt do app preditivo-generativo. Segue os sete
campos da Aula 9 (08/12/2026). É a segunda metade do Slide 5 do Board Deck. Versão de 12/12/2026.

## 1. Segmento

- **Quem é:** o Esporádico com renovação à vista. Treina uma vez a cada duas semanas e está há 21 dias sem
  treinar (medianas). Tem 10 meses de casa, e 82% estão no plano anual.
- **Quantos são:** 2.630 assinantes em 30/09/2026 (18% dos 14.753 pagantes). Respondem por 39% das saídas, e
  54% deles saem em 60 dias. Fontes: `notebooks/04b_personas_revisao.ipynb`, células 8 e 14, e
  `segmentos_30set.csv`.
- **Quando a mensagem dispara:** score do modelo M2 de 0,40 ou mais (corte do esporádico: maior recall com precisão de pelo menos 20%; `06_modelo_churn.ipynb`, C14)
  e renovação automática **ainda ligada**. Quem acaba de cruzar a faixa de 8 a 10 dias sem treinar recebe a
  mensagem nesse momento; quem já passou dela entra na primeira rodada. Quem já desligou a renovação vai para
  o CS (contato humano, Caminho A), não para a GenAI.

## 2. Objetivo

Uma ação só: **registrar um treino nos próximos 7 dias.** A mensagem não fala em ficar, em renovar nem em
cancelar.

## 3. Canal e formato

- **WhatsApp:** no máximo 300 caracteres e um único link, que abre o treino sugerido no app. O teto é de
  1.500 mensagens por mês; o plano usa cerca de 176 (Slide 5).
- **Push (alternativa):** no máximo 120 caracteres.

## 4. Tom de voz

Próximo, leve e encorajador, como um parceiro de treino. Trata a pessoa pelo primeiro nome.

- Soa certo: "Oi, Ana! Que tal uma corrida leve de 20 minutos esta semana? Separamos um treino para você
  voltar no seu ritmo."
- Soa errado: "Ana, você não treina há 21 dias e está perdendo o que pagou."

## 5. Dados permitidos

| Entra no prompt | Pode aparecer no texto? |
| :-- | :-- |
| Primeiro nome | Sim |
| Tipo de treino preferido (ao ar livre ou em ambiente fechado) | Sim |
| Tempo de casa | Sim, de forma genérica ("há quase um ano com a gente") |
| Dias sem treinar | Não em número; no máximo "faz um tempinho" |
| Segmento e score de risco | **Não.** Só servem para o modelo escolher o tom e a oferta |
| Plano, canal de cobrança, renovação | **Não** |

Fica **fora do prompt**: peso, frequência cardíaca, sono e qualquer dado de saúde (LGPD, art. 11), além de
localização, e-mail e telefone (minimização).

## 6. Nunca dizer

- Promessa de resultado (emagrecer, ganhar desempenho, melhorar a saúde).
- Pressão ou urgência falsa ("última chance", "só hoje").
- Culpa ou cobrança pelo tempo parado.
- Qualquer menção a cancelamento, renovação, cobrança ou preço.
- Desconto ou cupom: na campanha de 10/08, o cupom não mudou a saída do esporádico (−0,2 pp, sem
  significância; `04b`, célula 17).
- Fingir ser uma pessoa. A mensagem vem assinada pela Vitaliza.

## 7. Métrica e teste

- **Duas variantes:** (A) um desafio curto de duas semanas no tipo de treino preferido; (B) um treino leve de
  retomada, de 20 minutos.
- **Grupo controle:** 20% dos elegíveis, sorteados, sem mensagem.
- **Métricas:** treino registrado em 7 dias (sinal rápido) e saída em 60 dias, comparada com o controle
  (uplift). A leitura do CS sai na semana 6, e a decisão de escalar ou parar as mensagens, na semana 10 (Slide 4).
- **Revisão humana:** as primeiras 50 mensagens geradas passam por revisão antes do disparo. Depois, uma
  amostra semanal. A pessoa pode sair da lista respondendo "sair".
