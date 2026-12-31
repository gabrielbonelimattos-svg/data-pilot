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
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&amp;display=swap');
  text { font-family: 'Inter', system-ui, sans-serif; }
  svg {
    /* Derived from --bg and --fg (overridable via --line, --accent, etc.) */
    --_text:          var(--fg);
    --_text-sec:      var(--muted, color-mix(in srgb, var(--fg) 60%, var(--bg)));
    --_text-muted:    var(--muted, color-mix(in srgb, var(--fg) 40%, var(--bg)));
    --_text-faint:    color-mix(in srgb, var(--fg) 25%, var(--bg));
    --_line:          var(--line, color-mix(in srgb, var(--fg) 50%, var(--bg)));
    --_arrow:         var(--accent, color-mix(in srgb, var(--fg) 85%, var(--bg)));
    --_node-fill:     var(--surface, color-mix(in srgb, var(--fg) 3%, var(--bg)));
    --_node-stroke:   var(--border, color-mix(in srgb, var(--fg) 20%, var(--bg)));
    --_group-fill:    var(--bg);
    --_group-hdr:     color-mix(in srgb, var(--fg) 5%, var(--bg));
    --_inner-stroke:  color-mix(in srgb, var(--fg) 12%, var(--bg));
    --_key-badge:     color-mix(in srgb, var(--fg) 10%, var(--bg));
  }

