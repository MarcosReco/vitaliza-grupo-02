"""Briefings de retenção no formato de 7 campos da Aula 9.

Campos: segmento, objetivo, canal e formato, tom, dados permitidos, o que nunca dizer, métrica e teste.

Os briefings do Esporádico, do Novato e do Ativo são os da trilha de Negócios (fonte única: os arquivos
`saidas/briefing_genai_*.md` no branch `board-deck-v1`), transcritos aqui para o app usá-los em tempo de execução.
Se a fonte mudar, este arquivo é atualizado.
"""

FONTE_ESPORADICO = "board-deck-v1 · saidas/briefing_genai_esporadico.md (commit fffadbf, 12/12/2026)"
FONTE_NOVATO = "board-deck-v1 · saidas/briefing_genai_novato.md (commit 2b66175, 15/12/2026)"
FONTE_ATIVO = "board-deck-v1 · saidas/briefing_genai_ativo.md (commit 2b66175, 15/12/2026)"

# Ofertas: só no Caminho A (CS, renovação já desligada). O Caminho B não leva oferta.
OFERTA_CS = {"anual": "1 mês grátis na renovação do plano anual", "mensal": "30% de desconto por 3 meses no plano mensal"}

VARIANTES = {
    "A": "Desafio curto de duas semanas no tipo de treino preferido da pessoa",
    "B": "Treino leve de retomada, de 20 minutos",
}
# Variantes do teste A/B do Caminho B, por persona (campo 7 de cada briefing).
VARIANTES_POR_PERSONA = {
    "Esporádico com renovação à vista": VARIANTES,
    "Novato recém-chegado": {
        "A": "Desafio de duas semanas no tipo de treino preferido",
        "B": "Desafio de uma semana, com três treinos curtos",
    },
    "Ativo regular": {
        "A": "Desafio do mês, sozinho",
        "B": "Desafio do mês com um amigo: convidar alguém para treinar junto (testa a indicação sem desconto)",
    },
}

BRIEFINGS = {
    "Esporádico com renovação à vista": {
        "provisorio": False,
        "fonte": FONTE_ESPORADICO,
        "segmento": "Esporádico com renovação à vista: treina uma vez a cada duas semanas e está há 21 dias sem treinar "
                    "(medianas); 10 meses de casa; 82% no plano anual. 2.630 assinantes em 30/09/2026, 39% das saídas. "
                    "Dispara com score do M2 acima do corte da persona e renovação automática ainda ligada; quem acaba de "
                    "cruzar a faixa de 8 a 10 dias sem treinar recebe nesse momento. Quem já desligou a renovação vai para o CS.",
        "objetivo": "Uma ação só: registrar um treino nos próximos 7 dias. A mensagem não fala em ficar, em renovar nem em cancelar.",
        "canal_formato": "WhatsApp: no máximo 300 caracteres e um único link ({link_treino}), que abre o treino sugerido no app. "
                         "Assinada pela Vitaliza.",
        "tom": "Próximo, leve e encorajador, como um parceiro de treino. Trata a pessoa pelo primeiro nome. "
               "Soa certo: \"Oi, Ana! Que tal uma corrida leve de 20 minutos esta semana? Separamos um treino para você "
               "voltar no seu ritmo.\" Soa errado: \"Ana, você não treina há 21 dias e está perdendo o que pagou.\"",
        "dados_permitidos": "No texto: primeiro nome ({primeiro_nome}), tipo de treino preferido, tempo de casa de forma genérica "
                            "(\"há quase um ano com a gente\"). Dias sem treinar nunca em número (no máximo \"faz um tempinho\"). "
                            "Segmento e score só definem o tom e nunca aparecem. Fora do prompt: qualquer dado de saúde (LGPD, art. 11), "
                            "localização, e-mail e telefone.",
        "nunca": [
            "promessa de resultado (emagrecer, ganhar desempenho, melhorar a saúde)",
            "pressão ou urgência falsa (\"última chance\", \"só hoje\")",
            "culpa ou cobrança pelo tempo parado",
            "qualquer menção a cancelamento, renovação, cobrança ou preço",
            "desconto ou cupom (na campanha de 10/08, o cupom não mudou a saída do esporádico: −0,2 pp, sem significância)",
            "fingir ser uma pessoa: a mensagem vem assinada pela Vitaliza",
            "score, risco, segmento ou qualquer sinal de que a pessoa foi classificada",
        ],
        "metrica_teste": "Duas variantes: (A) desafio curto de duas semanas no tipo de treino preferido; (B) treino leve de "
                         "retomada, de 20 minutos. Grupo controle: 20% dos elegíveis, sorteados, sem mensagem. Métricas: treino "
                         "registrado em 7 dias e saída em 60 dias contra o controle (uplift); decisão na leitura da semana 6. "
                         "Revisão humana das primeiras 50 mensagens, depois amostra semanal; a pessoa sai da lista respondendo \"sair\".",
    },
    "Novato recém-chegado": {
        "provisorio": False,
        "fonte": FONTE_NOVATO,
        "segmento": "Novato recém-chegado: 27 dias de casa (mediana), 62% no plano mensal; ainda não formou o hábito de treino. "
                    "2.040 assinantes em 30/09/2026, 12% das saídas; 18% saem em 60 dias. Dispara com score do M2 de 0,55 ou mais "
                    "e renovação automática ainda ligada (530 na base de 30/09, cerca de 265 por mês). Dentro do segmento o score "
                    "quase não separa quem sai (AUC de 0,54), por isso o corte é alto. Quem já desligou a renovação vai para o CS.",
        "objetivo": "Uma ação só: entrar num desafio curto e registrar o primeiro treino dele nos próximos 7 dias (na campanha "
                    "de 10/08, o desafio reduziu a saída do novato em 7,2 pp). A mensagem não fala em ficar, em renovar nem em cancelar.",
        "canal_formato": "Push: no máximo 120 caracteres, com um único destino, que abre o desafio no app. Sem oferta.",
        "tom": "Animado e acolhedor, de boas-vindas. Trata a pessoa pelo primeiro nome. Sem jargão de atleta. "
               "Soa certo: \"Ana, que tal um desafio de 2 semanas para pegar o ritmo? O primeiro treino já está separado.\" "
               "Soa errado: \"Ana, você ainda não treinou como deveria. Não desperdice sua assinatura.\"",
        "dados_permitidos": "No texto: primeiro nome ({primeiro_nome}), tipo de treino preferido, tempo de casa de forma genérica "
                            "(\"você chegou há pouco\"). Treinos feitos nunca em número. Segmento e score só servem para escolher a "
                            "mensagem e nunca aparecem; plano, cobrança e renovação também não. Fora do prompt: dado de saúde "
                            "(LGPD, art. 11), localização, e-mail e telefone.",
        "nunca": [
            "promessa de resultado (emagrecer, ganhar desempenho, melhorar a saúde)",
            "pressão, culpa ou urgência falsa",
            "qualquer menção a cancelamento, renovação, cobrança, preço, desconto ou cupom",
            "score, risco ou segmento",
            "fingir ser uma pessoa: a mensagem vem da Vitaliza",
        ],
        "metrica_teste": "Duas variantes: (A) desafio de duas semanas no tipo de treino preferido; (B) desafio de uma semana, com "
                         "três treinos curtos. Grupo controle: 20% dos elegíveis, sorteados, sem mensagem. Métricas: % que entra no "
                         "desafio e treina em 7 dias e saída em 60 dias contra o controle (uplift); decisão na semana 10. "
                         "O banco passa pela aprovação do Rogerio e do Marcos antes do disparo.",
    },
    "Ativo regular": {
        "provisorio": False,
        "fonte": FONTE_ATIVO,
        "segmento": "Ativo regular: treina 2,4 vezes por semana e tem 10 meses de casa (medianas). 9.262 assinantes em 30/09/2026, "
                    "39% das saídas; 12% saem em 60 dias. Dispara com score do M2 de 0,55 ou mais e renovação automática ainda "
                    "ligada (472 na base de 30/09, cerca de 236 por mês). Quem já desligou a renovação vai para o CS.",
        "objetivo": "Uma ação só: entrar no desafio do mês nos próximos 14 dias (na campanha de 10/08, o desafio reduziu a saída "
                    "dos ativos em 3,2 pp; o conteúdo não teve efeito). Reconhece a constância, mas não fala em ficar, em renovar "
                    "nem em cancelar.",
        "canal_formato": "Push de no máximo 120 caracteres, com um único destino, que abre o desafio no app, e e-mail que repete o "
                         "convite, com assunto de até 50 caracteres e corpo de até 400, assinado pela Vitaliza. Sem oferta.",
        "tom": "De parceiro de treino, que celebra a constância. Trata a pessoa pelo primeiro nome. "
               "Soa certo: \"Ana, sua constância está em dia. O desafio de dezembro começa agora; topa?\" "
               "Soa errado: \"Ana, notamos uma queda no seu engajamento. Não perca seus benefícios.\"",
        "dados_permitidos": "No texto: primeiro nome ({primeiro_nome}), tipo de treino preferido, tempo de casa de forma genérica "
                            "(\"há quase um ano com a gente\"), frequência só de forma positiva e genérica (\"sua constância\"). "
                            "Segmento e score nunca aparecem; plano, cobrança e renovação também não. Fora do prompt: dado de saúde "
                            "(LGPD, art. 11), localização, e-mail e telefone.",
        "nunca": [
            "promessa de resultado (emagrecer, ganhar desempenho, melhorar a saúde)",
            "que o engajamento caiu, ou qualquer sinal de que a empresa vê risco",
            "qualquer menção a cancelamento, renovação, cobrança, preço, desconto ou cupom",
            "score, risco ou segmento",
            "fingir ser uma pessoa: a mensagem vem da Vitaliza",
        ],
        "metrica_teste": "Duas variantes: (A) desafio do mês sozinho; (B) desafio do mês com um amigo, que testa a indicação sem "
                         "desconto. Grupo controle: 20% dos elegíveis, sorteados, sem mensagem. Métricas: % que entra no desafio em "
                         "14 dias, indicações por 100 contatos (variante B) e saída em 60 dias contra o controle (uplift); decisão "
                         "na semana 10. O e-mail traz o link de descadastro.",
    },
    "Pagante parado": {
        "provisorio": False,
        "fonte": "notebook 04b (não acordar)",
        "segmento": "Pagante parado: não treina há 12 semanas e paga.",
        "objetivo": "Não acordar: nenhum contato. A campanha de agosto não mudou a saída deles.",
        "canal_formato": "Nenhum.",
        "tom": "—",
        "dados_permitidos": "—",
        "nunca": ["qualquer mensagem"],
        "metrica_teste": "Monitoramento: saída do grupo sem contato.",
    },
}

ROTEIRO_CS = {
    "canal_formato": "Roteiro para o CS ligar ou chamar no WhatsApp (contato humano): abertura, duas perguntas abertas "
                     "sobre o que mudou na rotina, a oferta do plano e o fechamento. Até 120 palavras.",
    "objetivo": "A pessoa já desligou a renovação: entender o motivo e oferecer religar com a oferta do plano antes da expiração.",
}
