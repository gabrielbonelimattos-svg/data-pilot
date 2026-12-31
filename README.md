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
</style>
<defs>
  <marker id="arrowhead" markerWidth="8" markerHeight="5" refX="7" refY="2.5" orient="auto">
    <polygon points="0 0, 8 2.5, 0 5" fill="var(--_arrow)" stroke="var(--_arrow)" stroke-width="0.75" stroke-linejoin="round" />
  </marker>
  <marker id="arrowhead-start" markerWidth="8" markerHeight="5" refX="1" refY="2.5" orient="auto-start-reverse">
    <polygon points="8 0, 0 2.5, 8 5" fill="var(--_arrow)" stroke="var(--_arrow)" stroke-width="0.75" stroke-linejoin="round" />
  </marker>
</defs>
<polyline class="edge" data-from="A" data-to="B" data-style="solid" data-arrow-start="false" data-arrow-end="true" points="194.582,107.80000000000001 242.582,107.80000000000001" fill="none" stroke="var(--_line)" stroke-width="1" marker-end="url(#arrowhead)" />
<polyline class="edge" data-from="B" data-to="C" data-style="solid" data-arrow-start="false" data-arrow-end="true" points="449.7749999999999,107.80000000000001 497.7749999999999,107.80000000000001" fill="none" stroke="var(--_line)" stroke-width="1" marker-end="url(#arrowhead)" />
<polyline class="edge" data-from="C" data-to="D" data-style="solid" data-arrow-start="false" data-arrow-end="true" points="735.3489999999999,107.80000000000001 783.3489999999999,107.80000000000001" fill="none" stroke="var(--_line)" stroke-width="1" marker-end="url(#arrowhead)" />
<polyline class="edge" data-from="D" data-to="E" data-style="solid" data-arrow-start="false" data-arrow-end="true" points="1012.031,107.80000000000001 1036.031,107.80000000000001 1036.031,66.9 1060.031,66.9" fill="none" stroke="var(--_line)" stroke-width="1" marker-end="url(#arrowhead)" />
<polyline class="edge" data-from="D" data-to="F" data-style="solid" data-arrow-start="false" data-arrow-end="true" points="1012.031,107.80000000000001 1036.031,107.80000000000001 1036.031,148.70000000000002 1060.031,148.70000000000002" fill="none" stroke="var(--_line)" stroke-width="1" marker-end="url(#arrowhead)" />
<polyline class="edge" data-from="F" data-to="G" data-style="solid" data-arrow-start="false" data-arrow-end="true" points="1265.742,148.70000000000002 1313.742,148.70000000000002" fill="none" stroke="var(--_line)" stroke-width="1" marker-end="url(#arrowhead)" />
<polyline class="edge" data-from="G" data-to="H" data-style="solid" data-arrow-start="false" data-arrow-end="true" points="1552.057,148.70000000000002 1600.057,148.70000000000002" fill="none" stroke="var(--_line)" stroke-width="1" marker-end="url(#arrowhead)" />
<g class="node" data-id="A" data-label="data/raw/sales.csv" data-shape="rectangle">
  <rect x="40" y="89.35000000000001" width="154.582" height="36.900000000000006" rx="0" ry="0" fill="var(--_node-fill)" stroke="var(--_node-stroke)" stroke-width="0.75" />
  <text x="117.291" y="107.80000000000001" text-anchor="middle" font-size="13" font-weight="500" fill="var(--_text)" dy="4.55">data/raw/sales.csv</text>
</g>
<g class="node" data-id="B" data-label="src/prepare_data.py
(limpeza + sep=';' decimal=',')" data-shape="rectangle">
  <rect x="242.582" y="80.9" width="207.19299999999993" height="53.800000000000004" rx="0" ry="0" fill="var(--_node-fill)" stroke="var(--_node-stroke)" stroke-width="0.75" />
  <text x="346.1785" y="107.80000000000001" text-anchor="middle" font-size="13" font-weight="500" fill="var(--_text)"><tspan x="346.1785" dy="-3.9000000000000012">src/prepare_data.py</tspan><tspan x="346.1785" dy="16.900000000000002">(limpeza + sep=&#39;;&#39; decimal=&#39;,&#39;)</tspan></text>
</g>
<g class="node" data-id="C" data-label="data/processed/sales_clean.csv" data-shape="rectangle">
  <rect x="497.7749999999999" y="89.35000000000001" width="237.57399999999996" height="36.900000000000006" rx="0" ry="0" fill="var(--_node-fill)" stroke="var(--_node-stroke)" stroke-width="0.75" />
  <text x="616.5619999999999" y="107.80000000000001" text-anchor="middle" font-size="13" font-weight="500" fill="var(--_text)" dy="4.55">data/processed/sales_clean.csv</text>
</g>
<g class="node" data-id="D" data-label="src/metrics.py
(cálculos de negócio em Python)" data-shape="rectangle">
  <rect x="783.3489999999999" y="80.9" width="228.682" height="53.800000000000004" rx="0" ry="0" fill="var(--_node-fill)" stroke="var(--_node-stroke)" stroke-width="0.75" />
  <text x="897.6899999999999" y="107.80000000000001" text-anchor="middle" font-size="13" font-weight="500" fill="var(--_text)"><tspan x="897.6899999999999" dy="-3.9000000000000012">src/metrics.py</tspan><tspan x="897.6899999999999" dy="16.900000000000002">(cálculos de negócio em Python)</tspan></text>
</g>
<g class="node" data-id="E" data-label="app.py
(Painel Streamlit + Plotly)" data-shape="rectangle">
  <rect x="1060.031" y="40" width="183.481" height="53.800000000000004" rx="0" ry="0" fill="var(--_node-fill)" stroke="var(--_node-stroke)" stroke-width="0.75" />
  <text x="1151.7714999999998" y="66.9" text-anchor="middle" font-size="13" font-weight="500" fill="var(--_text)"><tspan x="1151.7714999999998" dy="-3.9000000000000012">app.py</tspan><tspan x="1151.7714999999998" dy="16.900000000000002">(Painel Streamlit + Plotly)</tspan></text>
</g>
<g class="node" data-id="F" data-label="src/tools.py
(JSON Schema + despacho)" data-shape="rectangle">
  <rect x="1060.031" y="121.80000000000001" width="205.71099999999998" height="53.800000000000004" rx="0" ry="0" fill="var(--_node-fill)" stroke="var(--_node-stroke)" stroke-width="0.75" />
  <text x="1162.8864999999998" y="148.70000000000002" text-anchor="middle" font-size="13" font-weight="500" fill="var(--_text)"><tspan x="1162.8864999999998" dy="-3.9000000000000012">src/tools.py</tspan><tspan x="1162.8864999999998" dy="16.900000000000002">(JSON Schema + despacho)</tspan></text>
</g>
<g class="node" data-id="G" data-label="src/agent.py
(loop OpenRouter sem framework)" data-shape="rectangle">
  <rect x="1313.742" y="121.80000000000001" width="238.31499999999997" height="53.800000000000004" rx="0" ry="0" fill="var(--_node-fill)" stroke="var(--_node-stroke)" stroke-width="0.75" />
  <text x="1432.8995" y="148.70000000000002" text-anchor="middle" font-size="13" font-weight="500" fill="var(--_text)"><tspan x="1432.8995" dy="-3.9000000000000012">src/agent.py</tspan><tspan x="1432.8995" dy="16.900000000000002">(loop OpenRouter sem framework)</tspan></text>
</g>
<g class="node" data-id="H" data-label="app.py
(Chat Conversa com os Dados)" data-shape="rectangle">
  <rect x="1600.057" y="121.80000000000001" width="221.272" height="53.800000000000004" rx="0" ry="0" fill="var(--_node-fill)" stroke="var(--_node-stroke)" stroke-width="0.75" />
  <text x="1710.693" y="148.70000000000002" text-anchor="middle" font-size="13" font-weight="500" fill="var(--_text)"><tspan x="1710.693" dy="-3.9000000000000012">app.py</tspan><tspan x="1710.693" dy="16.900000000000002">(Chat Conversa com os Dados)</tspan></text>
</g>
</svg>
