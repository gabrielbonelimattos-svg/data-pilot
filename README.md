🧭 Data Pilot

Painel de vendas em Python (Streamlit + Plotly + Pandas) com um agente de IA conversacional conectado diretamente à API do OpenRouter — sem framework de agentes. Você pergunta em português, o modelo decide qual ferramenta chamar, o Python calcula os números exatos e a IA apenas explica o resultado.

Regra de ouro: o Python calcula, a IA só explica. Isso permite usar modelos gratuitos (openrouter/free) sem risco de números inventados.


📌 O que o Data Pilot faz

A aplicação tem dois menus na barra lateral:

📊 Painel

Cards de KPIs: Receita Total, Pedidos Concluídos, Ticket Médio, Clientes Únicos, Taxa de Cancelamento e Receita Média por Cliente (melhoria).
Filtros por Categoria e Período.
Gráfico interativo de Receita por Mês (Plotly).
Gráfico interativo das Top 5 Cidades que Mais Vendem (Plotly) (melhoria).
Tabela expansível com os dados filtrados e botão para download em CSV (; e vírgula decimal).

💬 Conversa com os Dados

Chat em linguagem natural ligado ao OpenRouter (openrouter/free).
O modelo recebe a lista de ferramentas em JSON Schema e escolhe sozinho qual função Python executar pelo nome.
Cada resposta exibe um painel auditável (Ferramentas acionadas) mostrando exatamente qual função foi chamada, quais argumentos foram enviados e qual JSON o Python devolveu.
Botões de perguntas sugeridas para testar rapidamente.



🗂️ Origem dos dados e preparação

Os dados de data/raw/sales.csv são sintéticos, gerados de forma determinística por src/generate_sample_data.py para simular vendas reais de uma loja brasileira ao longo de 2025 (com categorias, cidades, clientes recorrentes, sazonalidade mensal, datas em formatos mistos YYYY-MM-DD/DD/MM/YYYY, espaços extras, variações de status e registros duplicados propositais).

Você pode substituir data/raw/sales.csv pelo sales.csv das aulas (mantendo as colunas esperadas) e rodar python -m src.prepare_data novamente.

O pipeline em src/prepare_data.py realiza:

Leitura do CSV bruto com pandas;
Conversão de datas mistas (YYYY-MM-DD e DD/MM/YYYY);
Padronização de status (concluido, cancelado, pendente), categoria e cidade;
Remoção de linhas inválidas e duplicadas (por pedido_id);
Criação da coluna derivada receita = quantidade * preco_unitario;
Gravação de data/processed/sales_clean.csv com ; como separador e , como decimal — e leitura exatamente no mesmo formato (load_clean_data).



🏗️ Arquitetura em camadas

<img width="1861" height="216" alt="download" src="https://github.com/user-attachments/assets/251e6fd1-759a-43a6-a3b9-c8939c522fa6" />
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1861.329 215.60000000000002" width="1861.329" height="215.60000000000002" style="--bg:#18181B;--fg:#F4F4F5;--line:#71717A;--muted:#A1A1AA;--surface:#27272A;--border:#3F3F46;background:var(--bg)">



📁 Estrutura do projeto


text
data-pilot/
├── .env.example                 # Modelo de variáveis de ambiente (versionado)
├── .gitignore                   # Impede versionar .env, .venv e cache
├── README.md                    # Documentação do projeto
├── requirements.txt             # Dependências Python
├── app.py                       # Interface Streamlit (Painel + Chat)
├── data/
│   ├── raw/
│   │   └── sales.csv            # Base bruta de vendas
│   └── processed/
│       └── sales_clean.csv      # Base limpa (sep=';' e decimal=',')
├── docs/
│   ├── painel.png               # Print do painel em execução
│   └── conversa.png             # Print do menu de conversa com os dados
├── src/
│   ├── __init__.py
│   ├── config.py                # Caminhos e variáveis de ambiente (.env)
│   ├── generate_sample_data.py  # Gerador determinístico de sales.csv
│   ├── prepare_data.py          # Limpeza, padronização e CSV limpo
│   ├── metrics.py               # Funções puras de métricas de negócio
│   ├── tools.py                 # Descrições (schema) e execução das ferramentas
│   └── agent.py                 # Loop de tool calling direto com o OpenRouter
└── tests/
    └── test_data_pilot.py       # Testes das camadas e consistência painel vs. chat
