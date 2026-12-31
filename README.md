[README.md](https://github.com/user-attachments/files/37044398/README.md)
# 🧭 Data Pilot

Painel de vendas em Python (**Streamlit** + **Plotly** + **Pandas**) com um **agente de IA conversacional** conectado diretamente à API do **OpenRouter** — **sem framework de agentes**. Você pergunta em português, o modelo decide qual ferramenta chamar, **o Python calcula os números exatos** e a IA apenas explica o resultado.

> **Regra de ouro:** o Python calcula, a IA só explica. Isso permite usar modelos gratuitos (`openrouter/free`) sem risco de números inventados.

---

## 📌 O que o Data Pilot faz

A aplicação tem dois menus na barra lateral:

1. **📊 Painel**
   - Cards de KPIs: **Receita Total**, **Pedidos Concluídos**, **Ticket Médio**, **Clientes Únicos**, **Taxa de Cancelamento** e **Receita Média por Cliente** *(melhoria)*.
   - Filtros por **Categoria** e **Período**.
   - Gráfico interativo de **Receita por Mês** (Plotly).
   - Gráfico interativo das **Top 5 Cidades que Mais Vendem** (Plotly) *(melhoria)*.
   - Tabela expansível com os dados filtrados e botão para download em CSV (`;` e vírgula decimal).

2. **💬 Conversa com os Dados**
   - Chat em linguagem natural ligado ao OpenRouter (`openrouter/free`).
   - O modelo recebe a lista de ferramentas em JSON Schema e escolhe sozinho qual função Python executar pelo nome.
   - Cada resposta exibe um painel auditável (`Ferramentas acionadas`) mostrando exatamente qual função foi chamada, quais argumentos foram enviados e qual JSON o Python devolveu.
   - Botões de perguntas sugeridas para testar rapidamente.

---

## 🗂️ Origem dos dados e preparação

Os dados de `data/raw/sales.csv` são **sintéticos**, gerados de forma determinística por [`src/generate_sample_data.py`](src/generate_sample_data.py) para simular vendas reais de uma loja brasileira ao longo de **2025** (com categorias, cidades, clientes recorrentes, sazonalidade mensal, datas em formatos mistos `YYYY-MM-DD`/`DD/MM/YYYY`, espaços extras, variações de status e registros duplicados propositais).

> Você pode substituir `data/raw/sales.csv` pelo `sales.csv` das aulas (mantendo as colunas esperadas) e rodar `python -m src.prepare_data` novamente.

O pipeline em [`src/prepare_data.py`](src/prepare_data.py) realiza:
- Leitura do CSV bruto com `pandas`;
- Conversão de datas mistas (`YYYY-MM-DD` e `DD/MM/YYYY`);
- Padronização de `status` (`concluido`, `cancelado`, `pendente`), `categoria` e `cidade`;
- Remoção de linhas inválidas e duplicadas (por `pedido_id`);
- Criação da coluna derivada `receita = quantidade * preco_unitario`;
- Gravação de `data/processed/sales_clean.csv` com **`;` como separador** e **`,` como decimal** — e leitura exatamente no mesmo formato (`load_clean_data`).

---

## 🏗️ Arquitetura em camadas

```mermaid
flowchart LR
    A["data/raw/sales.csv"] --> B["src/prepare_data.py\n(limpeza + sep=';' decimal=',')"]
    B --> C["data/processed/sales_clean.csv"]
    C --> D["src/metrics.py\n(cálculos de negócio em Python)"]
    D --> E["app.py\n(Painel Streamlit + Plotly)"]
    D --> F["src/tools.py\n(JSON Schema + despacho)"]
    F --> G["src/agent.py\n(loop OpenRouter sem framework)"]
    G --> H["app.py\n(Chat Conversa com os Dados)"]
```

---

## 📁 Estrutura do projeto

```text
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
```

---

## 🚀 Como instalar, configurar e rodar

### 1. Pré-requisitos
- Python 3.10+ (recomendado usar ambiente virtual `.venv`)
- Conta gratuita no [OpenRouter](https://openrouter.ai/) para obter uma chave de API

### 2. Clonar e instalar dependências

```bash
git clone https://github.com/seu-usuario/data-pilot.git
cd data-pilot
python -m venv .venv
```

Ative o ambiente virtual:
- **Windows (PowerShell):**
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```
- **Linux / macOS:**
  ```bash
  source .venv/bin/activate
  ```

Instale os pacotes:
```bash
pip install -r requirements.txt
```

### 3. Configurar o `.env`

Copie `.env.example` para `.env`:
- **Windows (PowerShell):**
  ```powershell
  Copy-Item .env.example .env
  ```
- **Linux / macOS:**
  ```bash
  cp .env.example .env
  ```

Edite `.env` e informe sua chave do OpenRouter:
```env
OPENROUTER_API_KEY=sk-or-v1-sua-chave-aqui
OPENROUTER_MODEL=openrouter/free
OPENROUTER_SITE_URL=https://github.com/seu-usuario/data-pilot
OPENROUTER_APP_NAME=Data Pilot
```

> ⚠️ **Segurança:** o arquivo `.env` já está no `.gitignore`. Apenas o `.env.example` deve ser enviado ao GitHub.

### 4. Preparar os dados (opcional — os arquivos já estão incluídos)

```bash
python -m src.generate_sample_data
python -m src.prepare_data
```

### 5. Executar o app

Sempre execute com `streamlit run` (e não com `python app.py`):

```bash
streamlit run app.py
```

### 6. Rodar os testes automatizados

```bash
pytest -v
```

---

## 🛠️ Ferramentas que o modelo pode chamar

Todas as ferramentas abaixo executam funções de [`src/metrics.py`](src/metrics.py) (garantindo que os números do chat batam exatamente com os do painel). Por padrão, todas calculam sobre **pedidos concluídos**, exceto `obter_taxa_cancelamento`, que considera `cancelados / total de pedidos`.

| Ferramenta | O que calcula | Parâmetros |
|---|---|---|
| `obter_receita_total` | Receita total em reais dos pedidos concluídos | `categoria?`, `data_inicio?`, `data_fim?` |
| `obter_total_pedidos` | Quantidade de pedidos concluídos | `categoria?`, `data_inicio?`, `data_fim?` |
| `obter_ticket_medio` | Receita total ÷ pedidos concluídos | `categoria?`, `data_inicio?`, `data_fim?` |
| `obter_clientes_unicos` | Clientes distintos com pedidos concluídos | `categoria?`, `data_inicio?`, `data_fim?` |
| `obter_taxa_cancelamento` | Percentual de pedidos cancelados sobre o total | `categoria?`, `data_inicio?`, `data_fim?` |
| `obter_receita_media_por_cliente` *(nova)* | Receita total ÷ clientes únicos (ARPU) | `categoria?`, `data_inicio?`, `data_fim?` |
| `obter_receita_por_mes` | Série mensal de receita e pedidos (`YYYY-MM`) | `categoria?`, `data_inicio?`, `data_fim?` |
| `obter_top_cidades` *(nova)* | Ranking das cidades que mais vendem | `limite?` (padrão `5`), `categoria?`, `data_inicio?`, `data_fim?` |
| `obter_receita_por_categoria` | Receita e pedidos agrupados por categoria | `data_inicio?`, `data_fim?` |
| `obter_resumo_por_periodo` *(nova)* | Todos os KPIs consolidados em um intervalo de datas | `data_inicio` *(obrigatório)*, `data_fim` *(obrigatório)*, `categoria?` |

---

## ✨ Melhorias implementadas sobre a base do desafio

Este projeto reúne os quatro caminhos de evolução sugeridos nas aulas:

1. **Nova métrica:** `receita_media_por_cliente` (ARPU — receita total dividida pelo número de clientes únicos), disponível tanto como card no painel quanto como ferramenta no chat.
2. **Novo gráfico:** ranking horizontal das **Top 5 Cidades que Mais Vendem** (Plotly), reativo aos filtros de categoria e período.
3. **Nova intenção com parâmetros:** ferramentas `obter_resumo_por_periodo` (exige `data_inicio` e `data_fim`) e `obter_top_cidades`, além de filtros opcionais em todas as métricas.
4. **Portfólio completo:** este `README.md` documentado, testes automatizados em `tests/test_data_pilot.py` e evidências visuais na pasta `docs/`.

---

## 🖼️ Evidências de funcionamento

### Painel de Vendas
![Painel Data Pilot](docs/painel.png)

### Conversa com os Dados
![Conversa com os Dados](docs/conversa.png)

---

## ⚠️ Observações sobre modelos gratuitos

O modelo `openrouter/free` tem limite de requisições por minuto e pode variar de velocidade (eventualmente retornando erro temporário `429` ou `5xx`). O `src/agent.py` já aplica retentativas automáticas para falhas transitórias e exibe mensagens claras na interface. Caso decida trocar de modelo no `.env`, confirme no catálogo do OpenRouter se ele suporta **tool calling** (chamada de ferramentas).

---

## ✅ Checklist antes de publicar no GitHub

- [x] `.env` está no `.gitignore`, e apenas `.env.example` é versionado
- [x] Números do chat batem com os do painel (validado por `pytest` e em execução real no OpenRouter)
- [x] Prints reais do painel (`docs/painel.png`) e de uma conversa respondida (`docs/conversa.png`) incluídos
- [x] Todos os arquivos e pastas citados neste README existem e têm conteúdo
- [ ] Repositório público na sua conta do GitHub com nome legível (`data-pilot`)
- [ ] Enviar o link do repositório (não de um arquivo interno)
