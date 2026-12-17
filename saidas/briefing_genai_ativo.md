# Briefing de GenAI · Ativo regular

Briefing de negócio que a trilha de Tecnologia usa no prompt do app. Segue os sete campos da Aula 9
(08/12/2026), no mesmo formato do briefing do Esporádico. Versão de 15/12/2026.

## 1. Segmento

- **Quem é:** o Ativo regular. Treina 2,4 vezes por semana e tem 10 meses de casa (medianas). É o maior grupo
  e o de menor risco, mas responde pela mesma fatia das saídas que o Esporádico.
- **Quantos são:** 9.262 assinantes em 30/09/2026 (63% dos 14.753 pagantes, estimativa). Respondem por 39% das
  saídas, e 12% deles saem em 60 dias. Fontes: `notebooks/04b_personas_revisao.ipynb`, células 8, 14 e 26, e
  `segmentos_30set.csv`.
- **Quando a mensagem dispara:** score do modelo M2 de 0,55 ou mais e renovação automática **ainda ligada**.
  São 472 ativos acima do corte na base de 30/09, ou cerca de 236 por mês (`06_modelo_churn.ipynb`, C14 e
  C16). Quem já desligou a renovação vai para o CS (Caminho A), com a oferta do plano.

## 2. Objetivo

Uma ação só: **entrar no desafio do mês nos próximos 14 dias.** Na campanha de 10/08, o desafio reduziu a saída
dos ativos em 3,2 pp contra o controle (IC 95% de −5,7 a −0,8), e o conteúdo não teve efeito (−1,0 pp, sem
significância; `04b`, células 17 e 24). Por isso a mensagem convida para um desafio, e não só para ler um
conteúdo. Ela reconhece a constância, mas não fala em ficar, em renovar nem em cancelar.

## 3. Canal e formato

- **Push:** no máximo 120 caracteres, com um único destino, que abre o desafio no app.
- **E-mail:** repete o convite, com assunto de até 50 caracteres e corpo de até 400. Custo de R$ 0,01 por
  contato.
- Sem oferta. O cupom reduz a saída do ativo (−4,5 pp), mas fica reservado ao CS, para quem já desligou a
  renovação; em massa, custaria cerca de R$ 30 por pessoa contatada.

## 4. Tom de voz

De parceiro de treino, que celebra a constância. Trata a pessoa pelo primeiro nome.

- Soa certo: "Ana, sua constância está em dia. O desafio de dezembro começa agora; topa?"
- Soa errado: "Ana, notamos uma queda no seu engajamento. Não perca seus benefícios."

## 5. Dados permitidos

| Entra no prompt | Pode aparecer no texto? |
| :-- | :-- |
| Primeiro nome | Sim |
| Tipo de treino preferido (ao ar livre ou em ambiente fechado) | Sim |
| Tempo de casa | Sim, de forma genérica ("há quase um ano com a gente") |
| Frequência de treino | Só de forma positiva e genérica ("sua constância") |
| Segmento e score de risco | **Não.** Só servem para o app escolher a mensagem |
| Plano, canal de cobrança, renovação | **Não** |

Fica **fora do prompt**: qualquer dado de saúde (LGPD, art. 11), localização, e-mail e telefone.

## 6. Nunca dizer

- Promessa de resultado (emagrecer, ganhar desempenho, melhorar a saúde).
- Que o engajamento caiu, ou qualquer sinal de que a empresa vê risco.
- Qualquer menção a cancelamento, renovação, cobrança, preço, desconto ou cupom.
- Score, risco ou segmento.
- Fingir ser uma pessoa. A mensagem vem assinada pela Vitaliza.

## 7. Métrica e teste

- **Duas variantes:** (A) desafio do mês sozinho; (B) desafio do mês com um amigo, convidando a pessoa a chamar
  alguém para treinar junto. A variante B testa a indicação sem desconto.
- **Grupo controle:** 20% dos elegíveis, sorteados, sem mensagem.
- **Métricas:** % que entra no desafio em 14 dias (sinal rápido), indicações por 100 contatos (variante B) e
  saída em 60 dias contra o controle (uplift). Decisão na semana 10 (Slide 4).
- **Revisão humana:** o banco de mensagens passa pela aprovação do Rogerio e do Marcos antes do disparo. O
  e-mail traz o link de descadastro.
