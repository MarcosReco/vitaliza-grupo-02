"""Briefings de retenção no formato de 7 campos da Aula 9.

Campos: segmento, objetivo, canal e formato, tom, dados permitidos, o que nunca dizer, métrica e teste.

O briefing do Esporádico é o da trilha de Negócios (fonte única: `saidas/briefing_genai_esporadico.md` no branch
`board-deck-v1`, commit fffadbf, versão de 12/12/2026), transcrito aqui para o app usá-lo em tempo de execução.
Se a fonte mudar, este arquivo é atualizado. Os briefings de Novato e Ativo seguem provisórios (Tecnologia).
"""

FONTE_ESPORADICO = "board-deck-v1 · saidas/briefing_genai_esporadico.md (commit fffadbf, 12/12/2026)"

# Ofertas: só no Caminho A (CS, renovação já desligada). O Caminho B não leva oferta.
OFERTA_CS = {"anual": "1 mês grátis na renovação do plano anual", "mensal": "30% de desconto por 3 meses no plano mensal"}

VARIANTES = {
    "A": "Desafio curto de duas semanas no tipo de treino preferido da pessoa",
    "B": "Treino leve de retomada, de 20 minutos",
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
        "provisorio": True,
        "fonte": "Tecnologia (provisório)",
        "segmento": "Novato recém-chegado: menos de 4 meses de casa, quase todo mensal; 28% vieram por influenciador. "
                    "Renovação ligada e score acima do corte da persona.",
        "objetivo": "Fixar o hábito com um desafio curto (o desafio reduziu a saída dos novatos em 7,2 pp na campanha de agosto).",
        "canal_formato": "Push de até 120 caracteres, sem oferta.",
        "tom": "Animado e acolhedor, de boas-vindas; sem jargão de atleta.",
        "dados_permitidos": "Primeiro nome ({primeiro_nome}) e tipo de treino preferido. Nenhum dado de saúde.",
        "nunca": ["desconto, cupom, preço, renovação ou cancelamento", "promessa de resultado", "score, risco ou segmento"],
        "metrica_teste": "% que entra no desafio e saída em 60 dias contra o controle.",
    },
    "Ativo regular": {
        "provisorio": True,
        "fonte": "Tecnologia (provisório)",
        "segmento": "Ativo regular: treina toda semana, risco baixo e valor alto. Renovação ligada e score acima do corte.",
        "objetivo": "Reconhecer a constância e convidar para um desafio ou para indicar um amigo; sem desconto em massa.",
        "canal_formato": "Push de até 120 caracteres (o e-mail repete a mensagem), sem oferta.",
        "tom": "De parceiro de treino, que celebra a constância.",
        "dados_permitidos": "Primeiro nome ({primeiro_nome}) e tipo de treino preferido. Nenhum dado de saúde.",
        "nunca": ["desconto, cupom, preço, renovação ou cancelamento", "promessa de resultado", "score, risco ou segmento"],
        "metrica_teste": "Indicações por 100 contatos e saída em 60 dias contra o controle.",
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
