"""Briefings de retenção no formato de 7 campos da Aula 9.

Campos: segmento, objetivo, canal e formato, tom, dados permitidos, o que nunca dizer, métrica e teste.
O briefing do Esporádico é PROVISÓRIO até chegar a versão da trilha de Negócios (Board Deck).
"""

OFERTA = {"anual": "1 mês grátis na renovação do plano anual", "mensal": "30% de desconto por 3 meses no plano mensal"}

NUNCA_COMUM = [
    "score, risco, probabilidade, modelo, algoritmo, previsão ou qualquer sinal de que a pessoa foi classificada",
    "o nome do segmento ou da persona (\"esporádico\", \"parado\" etc.)",
    "a palavra \"cancelar\" ou \"cancelamento\"; culpa, cobrança ou pressão (\"você sumiu\", \"última chance\")",
    "números exatos de monitoramento (\"há 70 dias sem treinar\"), idade, sexo, saúde ou valores pagos",
    "promessa que o briefing não autoriza (outra oferta, outro prazo, brinde)",
]

BRIEFINGS = {
    "Esporádico com renovação à vista": {
        "provisorio": True,
        "segmento": "Esporádico com renovação à vista: treina de vez em quando, tem tempo de casa, 82% no anual; "
                    "metade tem relógio conectado. Renovação automática ainda ligada e score acima do corte de 0,45.",
        "objetivo": "Trazer a pessoa de volta a um treino nos próximos 7 dias, antes da renovação, e manter a renovação ligada.",
        "canal_formato": "WhatsApp, uma mensagem de até 450 caracteres, com uma pergunta ou convite e a oferta do plano.",
        "tom": "Próximo e leve, de quem conhece a rotina da pessoa; nada de vendedor. Português do Brasil, 2ª pessoa (você).",
        "dados_permitidos": "Primeiro nome (como {primeiro_nome}), plano, tempo de casa em meses, tipo de treino que mais faz "
                            "(ao ar livre ou em ambiente fechado), se tem relógio conectado, a oferta do plano.",
        "nunca": NUNCA_COMUM,
        "metrica_teste": "Saída em 60 dias e % que treina em 7 dias, contra um grupo controle sorteado sem contato "
                         "(hipótese do Slide 4: o WhatsApp reduz a saída dos esporádicos acima do corte).",
    },
    "Novato recém-chegado": {
        "provisorio": True,
        "segmento": "Novato recém-chegado: menos de 4 meses de casa, quase todo mensal; 28% vieram por influenciador.",
        "objetivo": "Fixar o hábito nas primeiras semanas com um desafio curto (o desafio reduziu a saída dos novatos na campanha de agosto).",
        "canal_formato": "Push de até 120 caracteres; no Caminho B, WhatsApp de até 450 caracteres.",
        "tom": "Animado e acolhedor, de boas-vindas; sem jargão de atleta.",
        "dados_permitidos": "Primeiro nome ({primeiro_nome}), tempo de casa, tipo de treino que mais faz, se tem relógio.",
        "nunca": NUNCA_COMUM,
        "metrica_teste": "% que completa o desafio e saída em 60 dias contra o controle.",
    },
    "Ativo regular": {
        "provisorio": True,
        "segmento": "Ativo regular: treina toda semana, risco baixo e valor alto.",
        "objetivo": "Reconhecer a constância e convidar para um desafio ou para indicar um amigo; sem desconto em massa.",
        "canal_formato": "Push de até 120 caracteres; no Caminho B, WhatsApp de até 450 caracteres.",
        "tom": "De parceiro de treino, que celebra a constância.",
        "dados_permitidos": "Primeiro nome ({primeiro_nome}), tempo de casa, tipo de treino que mais faz, se tem relógio.",
        "nunca": NUNCA_COMUM,
        "metrica_teste": "Indicações por 100 contatos e saída em 60 dias contra o controle.",
    },
    "Pagante parado": {
        "provisorio": False,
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
    "canal_formato": "Roteiro para o CS ligar ou chamar no WhatsApp: abertura, duas perguntas abertas sobre o que mudou "
                     "na rotina, a oferta do plano e o fechamento. Até 120 palavras.",
    "objetivo": "A pessoa já desligou a renovação: entender o motivo e oferecer religar com a oferta do plano antes da expiração.",
}
