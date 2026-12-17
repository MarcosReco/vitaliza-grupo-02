# App de retenção preditivo-generativo

Registro da sétima etapa, a entrega de Tecnologia do Artefato 2 (semana 10). O app junta o modelo de churn do
[`docs/06_Modelo de churn.md`](06_Modelo%20de%20churn.md) com um banco de mensagens escrito por uma IA generativa e com o **Jev**, um modelo de decisão que escolhe no banco a mensagem
de cada assinante (mudança de 15/12/2026; antes, a IA escrevia na hora). O código está em `src/`, e o trabalho foi feito no branch `app-v1`.

**Pergunta:** como a equipe de CRM passa do score de um assinante para uma mensagem pronta, no tom certo e sem
quebrar nenhuma regra do briefing?

---

## Como abrir

1. Uma vez, com o ambiente pronto (`criar_ambiente.bat`), gere a base do app:
   `.venv\Scripts\python src\prepara_base_app.py`. O script grava `dados/processados/base_app_30set.csv` e
   confere que o score e a ação são iguais aos do notebook 06.
2. A chave da OpenRouter fica no `.env` da raiz, como `OPENROUTER_API_KEY` (nunca no git).
   Sem a chave, ou se a OpenRouter recusar a chamada (limite de gastos, falta de crédito ou de conexão), o passo 4
   continua funcionando: decide a regra por chave, o texto aprovado mais próximo do perfil, e o app avisa o motivo.
   Só a geração ao vivo do passo 5 depende da chave.
3. **App:** dois cliques em `abrir_app.bat`, que abre o navegador.
4. **API do modelo:** dois cliques em `abrir_api.bat`, que abre a documentação em http://127.0.0.1:8000/docs.

## O que o app faz

| Passo na tela | O que acontece |
| :-- | :-- |
| 1 · Escolher o assinante | Os três clientes do Board Deck, uma busca na base de 30/09 por persona (maior score primeiro) ou um cliente simulado com controles deslizantes |
| 2 · O que o modelo diz | Score do M2, corte da persona (0,40 nos Esporádicos e 0,55 nas demais), persona, ação (Caminho A, Caminho B com o canal, abaixo do corte ou não acordar) e as variáveis do assinante |
| 3 · Briefing da persona | Os 7 campos da Aula 9: segmento, objetivo, canal e formato, tom, dados permitidos, o que nunca dizer, métrica e teste. O do Esporádico é o da trilha de Negócios, com a fonte na tela |
| 4 · Mensagem escolhida pelo Jev | O código filtra o banco pelas regras (persona, ação, variante do teste, plano) e manda ao Jev o perfil do assinante (persona, segmento, score, corte, ação, tipo de treino e tempo de casa) e os textos candidatos. O Jev devolve a escolha, a probabilidade de cada opção e a confiança; abaixo de 60% de confiança, vale a regra por chave. No Esporádico, escolhe-se a variante do teste (A: desafio de duas semanas; B: treino de retomada de 20 minutos). Uma checagem automática confere o texto escolhido (termos proibidos, inclusive preço, desconto, renovação e dias em número; até 300 caracteres; `{primeiro_nome}`; um único `{link_treino}`; assinatura da Vitaliza) |

- **Pagante parado:** o app não gera mensagem, mesmo com score alto ("não acordar").
- **Caminho A** (renovação já desligada): o banco tem um roteiro de CS por persona e plano, não uma mensagem automática.
- **Caminho B sem oferta:** esporádico por WhatsApp, novato por push de desafio, ativo por push e e-mail. Gatilho: score acima do corte da persona e renovação ligada.
- **Abaixo do corte ou fora da janela:** o app não gera mensagem (risco aceito pelo Conselho).
- Cada geração fica registrada em `saidas/modelo/mensagens_geradas.jsonl`, com modelo, tokens, custo e tempo.

## Mesmo segmento, mesmo corte, mesmo briefing do deck

- **Modelo e corte:** o app e a API leem o `saidas/modelo/modelo_rf.joblib`, com o modelo, as variáveis e os
  cortes gravados pelo notebook 06. O `prepara_base_app.py` confere que os 14.753 scores e ações são iguais aos de
  `scores_30set.csv`.
- **Persona:** o mesmo mapeamento do notebook 04b.
- **Briefing:** os três briefings do Caminho B são da trilha de Negócios, transcritos em `src/briefings.py` a partir das
  fontes únicas no branch `board-deck-v1`: `saidas/briefing_genai_esporadico.md` (commit fffadbf) e
  `saidas/briefing_genai_novato.md` e `saidas/briefing_genai_ativo.md` (commit 2b66175, 15/12/2026). O app mostra a fonte
  na tela e no prompt. Cada persona tem duas variantes do teste A/B. O Ativo recebe push e e-mail: o texto vem em três
  partes (push de até 120 caracteres, assunto de até 50 e corpo de até 400), e a checagem confere cada uma.
- **Mudança de briefing em 15/12/2026.** O do Novato mudou pouco, e as mensagens aprovadas continuam: servem às duas
  variantes. O do Ativo mudou de objetivo (de "indicar um amigo" para "entrar no desafio do mês em 14 dias"; a indicação
  virou a variante B). As 12 mensagens antigas do Ativo ficaram no banco marcadas como `substituida`, fora da escolha,
  e `src/gera_banco.py --persona "Ativo regular"` gerou 24 novas (m55 a m78, US$ 0,48). A frase de descadastro foi
  tirada do fim dos e-mails (o link vai no rodapé da ferramenta), e o Rogerio aprovou as 24.
- **Quem aprova.** De m01 a m54, ficou no ar o que Rogerio e Marcos aprovaram (issue #5). Desde 15/12/2026, mensagem
  nova é aprovada só pelo Rogerio. Hoje são **45 mensagens no ar** de 78 geradas (US$ 0,75 no total); nas 66
  combinações de perfil, 45 têm o texto exato e 21 caem no vizinho, sem nenhuma sem candidata.

## Banco de mensagens e Jev

**Por que mudou (15/12/2026, decisão do Rogerio).** Escrever cada mensagem na hora custava pouco, mas cada texto
saía diferente, ninguém o revisava antes do envio e o app dependia da IA generativa no ar. Agora o trabalho é dividido:

| Etapa | Quem faz | Quando | Custo |
| :-- | :-- | :-- | --: |
| Escrever o banco | IA generativa (Claude Sonnet 5.5, via OpenRouter), com o prompt do briefing de 7 campos, que leva segmento, score e variáveis de um assinante típico de cada combinação | Uma vez (`src/gera_banco.py`) | US$ 0,25 por 54 textos |
| Filtrar o banco | Checagem automática (até 3 tentativas por texto) | Na geração | — |
| Aprovar o banco | Rogerio e Marcos | Uma vez, antes do primeiro disparo | — |
| Aplicar as regras | Código: persona, ação, variante do teste, plano; Parado e abaixo do corte não recebem nada | A cada assinante | — |
| Escolher o texto | **Jev** (`typesafe/jev-1.13`, via OpenRouter), pergunta do tipo *choice* com um texto por opção (`src/jev_escolha.py`) | A cada assinante | cerca de US$ 0,00007, em 0,5 s |

**O banco** (`saidas/modelo/banco_mensagens.json`) cobre o Esporádico (WhatsApp, variantes A e B × 3 tipos de treino
× 5 faixas de tempo de casa = 30), o Novato (push, 6), o Ativo (push e e-mail, 12) e o roteiro de CS do Caminho A
(3 personas × 2 planos = 6). Dos 54 textos, 51 passaram nas checagens na primeira geração. Os 3 reprovados eram um
push de Novato (fica fora) e os dois roteiros de CS do Esporádico (m49 e m50): o prompt do Caminho A herdava do
briefing do Esporádico a proibição de falar em desconto e renovação, e o roteiro saía sem a oferta. O prompt foi
corrigido em 15/12/2026 e só essas duas mensagens foram geradas de novo (US$ 0,01); hoje 53 de 54 passam.

**Revisão humana e regra de fechamento.** Fica no ar só o que os dois avaliadores aprovaram. O banco foi fechado
em 15/12/2026: o Rogerio aprovou 33 das 53 mensagens que passaram nas checagens, o Marcos aprovou 36 (issue #5) e
**23 ficaram no ar**. O motivo de cada reprovação está em `revisao_humana`, no próprio banco; o mais comum foi
"repetitivo". O filtro vem ligado no `jev_escolha.py` (`VITALIZA_EXIGIR_REVISAO=0` o desliga, só para teste).

Com o banco fechado, todo grupo de persona, ação, variante e plano tem pelo menos uma candidata: o Jev nunca fica
sem opção. Das 54 combinações de perfil do banco, 23 têm o texto exato aprovado; nas outras 31, a regra por chave (a
que vale quando o Jev fica abaixo de 60% de confiança) cai no texto aprovado mais próximo: mesmo tipo de treino e a
faixa de tempo de casa vizinha.

**O que vai para o Jev:** persona, segmento, score, corte, ação, tipo de treino preferido e tempo de casa em faixa,
além dos textos candidatos. Nada de nome, contato, `user_id` nem dado de saúde.

**Medido em 15/12/2026, base de 30/09:**

| Assinante | Variante | Candidatos | Escolha do Jev | Confiança | Quem decidiu |
| :-- | :-- | --: | :-- | --: | :-- |
| (a) u_0055bddd, esporádico, ar livre, quase um ano | A | 15 | m03 (ar livre, quase um ano) | 79% | Jev |
| (a) u_0055bddd | B | 15 | m18 (ar livre, quase um ano) | 74% | Jev |
| u_5bdd1a03, esporádico, ar livre, mais de um ano | A | 15 | m04 (ar livre, mais de um ano) | 80% | Jev |
| u_22d2336d, esporádico, ar livre, bastante tempo | B | 15 | preferia m18 | 19% | Regra por chave (m20) |

Quando o perfil tem um texto que bate, o Jev o acha com confiança alta e concorda com a regra por chave. Quando
vários textos servem quase igual, ele fica indeciso e diz isso: a confiança baixa é a informação de que a escolha
não importa muito, e aí a regra decide.

**Comparação dos modelos que escrevem o banco** (`src/compara_modelos.py`, 15/12/2026): Haiku 5.5, Gemini 3.8
Flash e GPT-5.6 Terra passaram em 100% das checagens; Sonnet 5.5 em 93%; DeepSeek V4 Pro foi descartado. Com as notas
cegas do Rogerio e do Marcos, nenhum modelo passou na regra (média ≥ 4), e o Sonnet continua escrevendo o banco
(`decisoes.md`); para trocar, basta rodar `gera_banco.py --modelo` com outro.


### Geração ao vivo (passo 5 do app)

Além da escolha no banco, o app tem o botão **"Gerar com a IA para este assinante, agora"**. Ele chama a IA generativa
(OpenRouter; Claude Sonnet 5.5 por padrão, com os outros modelos da comparação num seletor) com o mesmo prompt que
escreveu o banco, montado na hora com os dados do assinante: persona e segmento, score e corte do modelo, ação,
tipo de treino, tempo de casa, tempo sem treinar e o briefing de 7 campos. O app mostra o texto, a checagem
automática, o custo e o prompt enviado. No teste com o cliente (a), em 15/12/2026, o texto saiu com 218 caracteres,
passou em todas as checagens e custou US$ 0,004 em 2,1 s.

O texto gerado ao vivo **não** é enviado ao cliente: serve para comparar com a mensagem do banco e para cobrir um
perfil que o banco ainda não tem. Só vai ao cliente o que passou pela revisão humana. Cada geração fica registrada
em `saidas/modelo/mensagens_geradas.jsonl`, com `origem: geracao_ao_vivo`.

## Geração ao vivo × banco revisado: como escolhemos

Pedido do professor Cesar (Tecnologia), por e-mail, em 17/12/2026: manter as duas versões no repositório, registrar o
processo de escolha e pôr números na comparação. As duas versões estão no código: a geração ao vivo em `src/genai.py`
(passo 5 do app) e o banco revisado com o Jev em `saidas/modelo/banco_mensagens.json` e `src/jev_escolha.py`
(passo 4). A comparação está em `src/compara_ao_vivo_vs_banco.py`.

**Como chegamos aqui**

| Data | O que aconteceu | Commit |
| :-- | :-- | :-- |
| 12/12/2026 | Primeira versão: o app escrevia uma mensagem na hora para cada assinante, com o prompt montado com o segmento, o score e as variáveis dele | `1c55ced` |
| 15/12/2026 | Comparação de 5 modelos de IA generativa, com checagens automáticas e nota cega de dois avaliadores; o Sonnet 5.5 fica | `5725fa0` |
| 15/12/2026 | Mudança para o banco: a IA escreve os textos uma vez, o grupo revisa, e o Jev escolhe o texto de cada assinante | `a0bd012` |
| 15/12/2026 | A geração ao vivo volta como passo 5 do app, ao lado da escolha do Jev, para comparar e cobrir perfil novo | `e72193a` |
| 17/12/2026 | Esta comparação com números | este PR |

**Custo.** Medido em 60 mensagens geradas ao vivo com o Claude Sonnet 5.5: em média
1504 tokens de entrada e 121 de saída. Pela tabela da OpenRouter
(US$ 2 por milhão de entrada e US$ 10 por milhão de saída), isso dá US$ 0,0042 por mensagem, o mesmo valor que a
OpenRouter cobrou. O volume vem da planilha de ROI (`saidas/roi_board_deck.xlsx`): 176 WhatsApps e 501 pushes e
e-mails por mês, 677 mensagens.

| | Ao vivo | Banco revisado + Jev |
| :-- | --: | --: |
| Custo para montar | — | US$ 0,75 uma vez (78 textos escritos, 45 aprovados) |
| Custo por mensagem | US$ 0,0042 | US$ 0,00007 (escolha do Jev) |
| Custo por mês (677 mensagens) | US$ 2,85 | US$ 0,05 |
| Custo em 12 meses | US$ 34,24 | US$ 1,32 |

Para o Jev, vale o mesmo US$ 0,00007 por escolha do Board Deck e da planilha de ROI (decisão do Rogerio, 17/12/2026). O custo real varia com o número de candidatas: nas três escolhas desta comparação, foi de US$ 0,000025 (novato) a US$ 0,00009 (ativo, 12 candidatas), média de US$ 0,00005. O banco se paga em cerca de 8 dias de envio. Nos dois casos o custo de IA é pequeno perto do resto do ROI; a
diferença que pesa é a revisão humana, descrita abaixo.

**Fugas do briefing.** O professor pediu para contar as mensagens que prometem preço ou desconto ou citam dado de
saúde. A amostra tem 60 assinantes reais do Caminho B, 20 por persona, sorteados com semente fixa
(42), cada um com a variante A ou B sorteada.

| | Ao vivo (amostra de 60) | Banco |
| :-- | --: | --: |
| Prometeu preço ou desconto | 0 | 0 por construção |
| Citou dado de saúde | 0 | 0 por construção |
| Fora do formato do canal (tamanho, link, assinatura) | 1 (um push de novato com 122 caracteres, limite 120) | 0: o que reprova não entra |
| Presume o gênero ("bem-vindo!") | 8 de 20 novatos | só o que o grupo aprovou |

As fugas foram contadas de dois jeitos: por uma lista de termos de preço, desconto e saúde e pela leitura de cada
um dos 60 textos (colunas `auto_*` e `leitura_*` em `saidas/modelo/ao_vivo_amostra.csv`). Nenhum dos dois achou
fuga. O resultado é zero porque o prompt já proíbe esses temas e só passa os dados que o briefing permite: com esse
prompt, o risco da geração ao vivo não está no conteúdo, mas em não ter ninguém olhando antes do envio. Na amostra
isso apareceu uma vez no formato (um push 2 caracteres acima do limite) e oito vezes no tom ("bem-vindo!" para
quem pode ser mulher), coisas que a revisão humana do banco pega e o envio automático não.

A leitura também achou um erro na própria checagem: a palavra "separado" casava com o termo proibido "parado", e
10 pushes de novato foram reprovados à toa. A regra foi corrigida em `src/genai.py` (`\bparad[oa]s?\b`); nenhuma
mensagem do banco tinha sido reprovada por isso.

**As duas mensagens para os mesmos assinantes** (variante A; o esporádico é o cliente (a) do Board Deck)

| Assinante | Banco + Jev | Ao vivo |
| :-- | :-- | :-- |
| `u_0055bddd` · Esporádico · score 0,80 · ao ar livre · há quase um ano | m03 (Jev, 75%)<br>Oi, {primeiro_nome}! Há quase um ano com a gente, que tal um desafio curto de duas semanas de treino ao ar livre? Separamos o primeiro treino, no seu ritmo: {link_treino} Vitaliza 💚 (Para sair da lista, responda "sair".) | Oi, {primeiro_nome}! Há quase um ano com a gente, que tal um desafio curto de duas semanas de treinos ao ar livre? Pode ser corrida, pedal ou caminhada, no seu ritmo. Separamos o primeiro treino para você: {link_treino} Vitaliza |
| `u_443f49aa` · Novato · score 0,56 · ao ar livre · chegou há pouco | m31 (Jev, 100%)<br>{primeiro_nome}, bora um desafio ao ar livre? Topa uma corrida, pedal ou caminhada hoje? | {primeiro_nome}, que tal um desafio de 2 semanas ao ar livre para pegar o ritmo? O primeiro treino já está separado. |
| `u_175d171d` · Ativo · score 0,57 · ao ar livre · há alguns meses | m55 (Jev, 91%)<br>PUSH: {primeiro_nome}, o desafio do mês começou e tem tudo a ver com seu treino ao ar livre. Topa entrar?<br>ASSUNTO: {primeiro_nome}, o desafio do mês começou<br>E-MAIL: Oi, {primeiro_nome}! Sua constância nesses meses com a gente é de dar orgulho. O desafio do mês já está aberto no app e combina com quem curte treinar ao ar livre, seja corrida, pedal ou caminhada. Que tal entrar nos próximos dias? É só abrir o desafio no app e começar. Bora? Um abraço, Vitaliza. | PUSH: {primeiro_nome}, sua constância no ar livre está em dia! O desafio do mês começou. Topa entrar?<br>ASSUNTO: {primeiro_nome}, o desafio do mês começou<br>E-MAIL: Oi, {primeiro_nome}! Corrida, pedal, caminhada: há alguns meses você mantém uma constância que dá gosto de ver. O desafio do mês já começou e tem tudo a ver com o seu ritmo. Abra o app, entre no desafio e bora seguir se movimentando ao ar livre. Topa? Um abraço, Vitaliza |

**O que se ganha e o que se perde.** A geração ao vivo escreve um texto único para cada pessoa, mas, com o briefing
limitando os dados que o texto pode usar (primeiro nome, tipo de treino e tempo de casa), ela usa as mesmas
informações que a chave do banco. Por isso as duas mensagens ficam parecidas, e a personalização extra é pequena.
O banco perde a variação de texto e só cobre as combinações que foram escritas e aprovadas (hoje, 45 textos para 66
combinações, 21 delas servidas pelo vizinho mais próximo). Em troca, ganha revisão humana antes de qualquer envio,
custo menor e um texto previsível, que o grupo sabe o que promete.

**Decisão.** O banco revisado com o Jev fica como a versão que envia. A geração ao vivo fica no app (passo 5) para
comparar e para escrever o rascunho de um perfil que o banco ainda não cobre, que entra no banco depois da revisão.

## Modelo encapsulado (API)

`src/api_modelo.py`, uma FastAPI local, como no exemplo da Aula 9:

| Rota | Devolve |
| :-- | :-- |
| `GET /saude` | Modelo carregado, número de variáveis, cortes, versão do scikit-learn e população de treino |
| `POST /prever` | Score, persona, corte, se está acima do corte e a ação, para um cliente descrito pelas variáveis |
| `GET /cliente/{user_id}` | O mesmo, para um pagante da base de 30/09 |

Testado com o cliente (a): `/cliente/u_0055bddd` devolve score 0,7998, corte 0,40 e "Caminho B: WhatsApp sem oferta".

## Limites

- **Só fica no ar o que passou pela revisão humana.** O app não envia nada a ninguém.
- **A checagem automática é por palavras-chave.** Ela pega termo proibido, tamanho, link e assinatura, mas não julga o tom: por isso o banco passa por revisão humana.
- **O efeito da mensagem não foi medido.** O teste com grupo controle está no campo 7 do briefing.
- **O Jev escolhe, não escreve.** Se nenhum texto do banco servir para um perfil novo, o banco precisa ganhar a combinação que falta.
