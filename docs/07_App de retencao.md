# App de retenção preditivo-generativo

Registro da sétima etapa, a entrega de Tecnologia do Artefato 2 (semana 10). O app junta o modelo de churn do
[`docs/06_Modelo de churn.md`](06_Modelo%20de%20churn.md) com uma IA generativa que escreve a mensagem de
retenção. O código está em `src/`, e o trabalho foi feito no branch `app-v1`.

**Pergunta:** como a equipe de CRM passa do score de um assinante para uma mensagem pronta, no tom certo e sem
quebrar nenhuma regra do briefing?

---

## Como abrir

1. Uma vez, com o ambiente pronto (`criar_ambiente.bat`), gere a base do app:
   `.venv\Scripts\python src\prepara_base_app.py`. O script grava `dados/processados/base_app_30set.csv` e
   confere que o score e a ação são iguais aos do notebook 06.
2. A chave da OpenRouter fica no `.env` da raiz, como `OPENROUTER_API_KEY` (nunca no git).
3. **App:** dois cliques em `abrir_app.bat`, que abre o navegador.
4. **API do modelo:** dois cliques em `abrir_api.bat`, que abre a documentação em http://127.0.0.1:8000/docs.

## O que o app faz

| Passo na tela | O que acontece |
| :-- | :-- |
| 1 · Escolher o assinante | Os três clientes do Board Deck, uma busca na base de 30/09 por persona (maior score primeiro) ou um cliente simulado com controles deslizantes |
| 2 · O que o modelo diz | Score do M2, corte da persona (0,40 nos Esporádicos e 0,55 nas demais), persona, ação (Caminho A, Caminho B com o canal, abaixo do corte ou não acordar) e as variáveis do assinante |
| 3 · Briefing da persona | Os 7 campos da Aula 9: segmento, objetivo, canal e formato, tom, dados permitidos, o que nunca dizer, métrica e teste. O do Esporádico é o da trilha de Negócios, com a fonte na tela |
| 4 · Mensagem gerada | O prompt é montado com o briefing, a persona, o score, o corte, a ação e as variáveis do cliente. No Esporádico, escolhe-se a variante do teste (A: desafio de duas semanas; B: treino de retomada de 20 minutos). A IA escreve, e uma checagem automática confere o texto (termos proibidos, inclusive preço, desconto, renovação e dias em número; até 300 caracteres; `{primeiro_nome}`; um único `{link_treino}`; assinatura da Vitaliza) |

- **Pagante parado:** o app não gera mensagem, mesmo com score alto ("não acordar").
- **Caminho A** (renovação já desligada): a IA escreve um roteiro para o CS, não uma mensagem automática.
- **Caminho B sem oferta:** esporádico por WhatsApp, novato por push de desafio, ativo por push e e-mail. Gatilho: score acima do corte da persona e renovação ligada.
- **Abaixo do corte ou fora da janela:** o app não gera mensagem (risco aceito pelo Conselho).
- Cada geração fica registrada em `saidas/modelo/mensagens_geradas.jsonl`, com modelo, tokens, custo e tempo.

## Mesmo segmento, mesmo corte, mesmo briefing do deck

- **Modelo e corte:** o app e a API leem o `saidas/modelo/modelo_rf.joblib`, com o modelo, as variáveis e os
  cortes gravados pelo notebook 06. O `prepara_base_app.py` confere que os 14.753 scores e ações são iguais aos de
  `scores_30set.csv`.
- **Persona:** o mesmo mapeamento do notebook 04b.
- **Briefing:** o do Esporádico é transcrito em `src/briefings.py` a partir da fonte única, `saidas/briefing_genai_esporadico.md`
  no branch `board-deck-v1` (commit fffadbf), e o app mostra essa fonte na tela e no prompt. Os de Novato e Ativo
  seguem **provisórios**, marcados como tal.

## A IA generativa

**Provedor: OpenRouter**, com uma chave própria do projeto e limite de gasto. A decisão (12/12/2026) busca a
melhor qualidade de texto sem desprezar o custo. Uma chave só dá acesso a vários modelos, e o app deixa comparar.

| Modelo no app | Preço (US$ por milhão de tokens, entrada / saída) | Papel |
| :-- | --: | :-- |
| Claude Sonnet 5.5 | 2 / 10 | **Padrão:** melhor texto em português nos testes |
| Gemini 3.8 Flash | 0,83 / 4,12 | Alternativa mais barata |
| GPT-5.6 Terra | 2 / 12 | Comparação |
| DeepSeek V4 Pro | 0,89 / 1,51 | Modelo aberto |
| Claude Haiku 5.5 | 0,10 / 0,50 | O mais barato |

Medido no cliente (a): o Sonnet 5.5 usou cerca de 1.040 tokens de entrada e 160 de saída, a **US$ 0,0037 por
mensagem**, em 3 a 4 s. O Gemini 3.8 Flash ficou em US$ 0,0008. Os preços são os da lista pública da OpenRouter em
12/12/2026.

**Dados que vão para o prompt:** só o pseudônimo (`user_id`), a persona, o score, o corte, a ação, o plano, o canal
de cobrança, o tempo de casa, o uso e o relógio. Nome, e-mail, idade e cidade não entram. O texto sai com
`{primeiro_nome}`, que o CRM preenche no envio.

## Modelo encapsulado (API)

`src/api_modelo.py`, uma FastAPI local, como no exemplo da Aula 9:

| Rota | Devolve |
| :-- | :-- |
| `GET /saude` | Modelo carregado, número de variáveis, cortes, versão do scikit-learn e população de treino |
| `POST /prever` | Score, persona, corte, se está acima do corte e a ação, para um cliente descrito pelas variáveis |
| `GET /cliente/{user_id}` | O mesmo, para um pagante da base de 30/09 |

Testado com o cliente (a): `/cliente/u_0055bddd` devolve score 0,7998, corte 0,40 e "Caminho B: WhatsApp sem oferta".

## Limites

- **O texto é um rascunho para revisão humana.** O app não envia nada a ninguém.
- **A checagem automática é por palavras-chave.** Ela pega termo proibido, tamanho, link e assinatura, mas não julga o tom: as primeiras 50 mensagens passam por revisão humana.
- **Os briefings de Novato e Ativo são provisórios.**
- **O efeito da mensagem não foi medido.** O teste com grupo controle está no campo 7 do briefing.
