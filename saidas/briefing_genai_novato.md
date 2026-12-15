# Briefing de GenAI · Novato recém-chegado

Briefing de negócio que a trilha de Tecnologia usa no prompt do app. Segue os sete campos da Aula 9
(08/12/2026), no mesmo formato do briefing do Esporádico. Versão de 15/12/2026.

## 1. Segmento

- **Quem é:** o Novato recém-chegado. Tem 27 dias de casa (mediana), e 62% estão no plano mensal. Ainda não
  formou o hábito de treino.
- **Quantos são:** 2.040 assinantes em 30/09/2026 (14% dos 14.753 pagantes, estimativa). Respondem por 12% das
  saídas, e 18% deles saem em 60 dias. Fontes: `notebooks/04b_personas_revisao.ipynb`, células 8, 14 e 26, e
  `segmentos_30set.csv`.
- **Quando a mensagem dispara:** score do modelo M2 de 0,55 ou mais e renovação automática **ainda ligada**.
  São 530 novatos acima do corte na base de 30/09, ou cerca de 265 por mês (`06_modelo_churn.ipynb`, C14 e
  C16). Quem já desligou a renovação vai para o CS (Caminho A).
- **Limite do modelo:** dentro do segmento, o score quase não separa quem sai (AUC de 0,54; `06`, C14). Por isso
  o corte é alto: a mensagem não custa nada, mas push em excesso cansa quem acabou de chegar.

## 2. Objetivo

Uma ação só: **entrar num desafio curto e registrar o primeiro treino dele nos próximos 7 dias.** É a única ação
com efeito medido no novato: na campanha de 10/08, o desafio reduziu a saída em 7,2 pp contra o controle (IC 95%
de −13,7 a −0,7; `04b`, célula 17). A mensagem não fala em ficar, em renovar nem em cancelar.

## 3. Canal e formato

- **Push:** no máximo 120 caracteres, com um único destino, que abre o desafio no app. Custo de R$ 0 por envio.
- Sem oferta. O cupom também reduziu a saída do novato (−7,3 pp), mas custa R$ 35,91 por pessoa; o desafio
  entrega o mesmo efeito de graça.

## 4. Tom de voz

Animado e acolhedor, de boas-vindas. Trata a pessoa pelo primeiro nome. Sem jargão de atleta.

- Soa certo: "Ana, que tal um desafio de 2 semanas para pegar o ritmo? O primeiro treino já está separado."
- Soa errado: "Ana, você ainda não treinou como deveria. Não desperdice sua assinatura."

## 5. Dados permitidos

| Entra no prompt | Pode aparecer no texto? |
| :-- | :-- |
| Primeiro nome | Sim |
| Tipo de treino preferido (ao ar livre ou em ambiente fechado) | Sim |
| Tempo de casa | Sim, de forma genérica ("você chegou há pouco") |
| Treinos feitos até agora | Não em número |
| Segmento e score de risco | **Não.** Só servem para o app escolher a mensagem |
| Plano, canal de cobrança, renovação | **Não** |

Fica **fora do prompt**: qualquer dado de saúde (LGPD, art. 11), localização, e-mail e telefone.

## 6. Nunca dizer

- Promessa de resultado (emagrecer, ganhar desempenho, melhorar a saúde).
- Pressão, culpa ou urgência falsa.
- Qualquer menção a cancelamento, renovação, cobrança, preço, desconto ou cupom.
- Score, risco ou segmento.
- Fingir ser uma pessoa. A mensagem vem assinada pela Vitaliza.

## 7. Métrica e teste

- **Duas variantes:** (A) desafio de duas semanas no tipo de treino preferido; (B) desafio de uma semana, com
  três treinos curtos.
- **Grupo controle:** 20% dos elegíveis, sorteados, sem mensagem.
- **Métricas:** % que entra no desafio e treina em 7 dias (sinal rápido) e saída em 60 dias contra o controle
  (uplift). Decisão de escalar ou parar na semana 10, junto com as outras personas (Slide 4).
- **Revisão humana:** o banco de mensagens passa pela aprovação do Rogerio e do Marcos antes do disparo. A
  pessoa pode sair da lista pelas configurações de notificação.
