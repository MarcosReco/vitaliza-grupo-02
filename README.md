# Projeto Vitaliza · grupo 02

A Vitaliza é um app de assinatura para quem treina. Em 30/09/2026 tem 14.753 assinantes
pagantes: 59% no plano anual, 70% pagando pela loja do celular (onde o cancelamento acontece fora
do app), 62% sem relógio conectado e idade mediana de 47 anos. Quem diz por que entrou fala mais
de saúde (27%) do que de desempenho (15%).

Este projeto estuda a saída desses assinantes (churn): quem sai, por quê e em quem vale a pena agir.
Data de corte da análise: 30/09/2026.

**Revisão pós-correção (12/12/2026):** a trilha de tecnologia foi revista depois da correção do
professor. O que mudou, com os números antigos ao lado, está em `docs/05_Revisao pos-devolutiva.md`
e no notebook `notebooks/05_revisao_pos_devolutiva.ipynb`.

## Pastas

| Pasta | Conteúdo |
|-------|----------|
| `docs/` | Enunciado do case e dicionário de dados. |
| `dados/brutos/` | Arquivos originais do data room. Não alterar, mover ou apagar. |
| `dados/processados/` | Tabelas intermediárias geradas pela limpeza e pelas junções. |
| `notebooks/` | Notebooks de exploração e análise. |
| `src/` | Código Python reutilizável (funções de leitura, limpeza etc.). |
| `saidas/` | Resultados finais: tabelas, gráficos e relatórios. |

A pasta `dados/` não vai para o Git (ver `.gitignore`). Cada integrante guarda os
arquivos localmente.

## Arquivos na raiz

- `AGENTS.md`: regras do projeto para agentes de IA (e para o grupo).
- `CLAUDE.md`: aponta para o `AGENTS.md`.
- `decisoes.md`: registro de toda decisão de limpeza, com motivo, critério e linhas afetadas.
- `.gitignore`: o que fica fora do repositório (dados, `.env`, ambiente virtual, caches).

## Rodar o app no seu computador (Windows)

1. Baixe o projeto: no GitHub, **Code → Download ZIP**, e descompacte (ou `git clone`, se usar o Git).
2. Copie os arquivos do case (data room da Vitaliza) para `dados\brutos\`.
3. Dê dois cliques em **`rodar_app.bat`**.

Na primeira vez ele instala o ambiente e prepara os dados, o que leva alguns minutos; depois abre o app direto.
Se faltar o Python, o `.bat` abre a página de download (versão 3.12 ou mais nova, com "Add python.exe to PATH").
A chave da OpenRouter é opcional: sem ela, a mensagem sai pela regra por chave e só a geração ao vivo fica
desligada. Com ela, crie um arquivo `.env` na pasta com a linha `OPENROUTER_API_KEY=sua-chave`.

## Artefato 2 · Tecnologia

- **Modelo de churn:** `notebooks/06_modelo_churn.ipynb` e `docs/06_Modelo de churn.md` (métricas em `saidas/modelo/metricas.md`).
- **App de retenção** (modelo de churn + banco de mensagens escolhidas pelo Jev): dois cliques em `abrir_app.bat`. Como funciona: `docs/07_App de retencao.md`.
- **Modelo encapsulado (API local):** dois cliques em `abrir_api.bat` (rotas `/saude` e `/prever`).
- Antes da primeira vez: `.venv\Scripts\python src\prepara_base_app.py` e a chave `OPENROUTER_API_KEY` no `.env`.
