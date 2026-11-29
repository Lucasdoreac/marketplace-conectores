# Local marketplace TACOS starter

A small, read-only Python CSV analyzer for Amazon/Mercado Livre marketplace exports. It makes no network calls, does not access accounts, and does not contain credentials or client data. It does **not** integrate with either marketplace API.

## Run locally

Requires Python 3.10+; standard library only.

```sh
python3 tacos_analyzer.py sample.csv
python3 tacos_analyzer.py your_normalized_export.csv --target 7.5%
```

The included `sample.csv` is entirely fictitious. Its values are currency-neutral illustrative amounts (not actual marketplace results). Run from this directory, or supply a path to a CSV.

## CSV format

Required headers: `date,marketplace,sku,total_sales,ad_spend`

Optional: `ad_attributed_sales`. If included, every row must contain a number; omit the whole column if attribution is unavailable. Never substitute zero for unknown values.

- One row per marketplace/SKU/day (multiple rows are summed).
- Dates must be ISO `YYYY-MM-DD`; numbers must use dot decimals, with no thousands separators.
- Amounts in a CSV must all use the same currency and scale. Currency is not inferred or converted; label/confirm it outside this report before comparing marketplaces.
- `total_sales` must be each SKU's total marketplace sales counted once, including ad-driven and organic sales. Do not add `ad_attributed_sales` to it.
- Map columns manually from your export. Do not assume different sellers' reports or marketplace exports define “sales” identically.

## Metrics

- **TACOS** = ad spend ÷ total sales. Aggregated per calendar month and marketplace. If sales are zero, reports `n/a` and `NO SALES`.
- **Target** defaults to 7.5%; `ON TARGET` means TACOS is at or below it, not that the advertising is profitable.
- If provided, **ACOS** = ad spend ÷ platform-attributed ad sales, shown only as a diagnostic. Attribution windows, returns, taxes, cancellations, and reporting definitions can differ; attributed sales can overlap with marketplace total sales and must not be summed or treated as independently verified revenue.

The report is descriptive, not a bid/budget recommendation. Check export currency, time zone/date boundaries, sales definition, attribution window, refunds/returns, and fees before acting. A blended monthly result can hide product-level differences.

## Safety and limits

The program opens the supplied CSV in read-only mode and prints a summary; it writes no files, makes no API calls, and has no credentials or external dependencies. Use a copy with personal/customer data removed. It does not authenticate, sync, publish, change campaigns, or manage listings. This is a safe initial analysis scaffold, not a verified connector for Amazon or Mercado Livre.

## Tests

```sh
python3 -m unittest -v
```


## Expansão: painel manual para TACOS/ACOS

A página `index.html` foi ampliada para servir como calculadora móvel em português para Mercado Livre/Product Ads e Amazon Ads. Ela recebe somente valores digitados manualmente e calcula, separadamente por marketplace, TACOS e ACOS; a meta inicial é 7,5%. A assinatura mensal de uma ferramenta de Ads em USD aparece como despesa distinta, sem conversão cambial e sem ser incluída nos indicadores.

### Situação antes desta expansão

No commit base `adcfbd0` (29/11/2026), o repositório tinha uma página estática inicial e um analisador local de CSV, com amostra fictícia. A branch padrão era `main`; o GitHub Pages já estava publicado a partir da raiz de `main` em `https://lucasdoreac.github.io/marketplace-conectores/`. Havia apenas a branch `main` e nenhum PR aberto. Não havia APIs, MCP, integração com Claude, credenciais autorizadas ou conexão com contas. Esta expansão foi preparada numa branch separada, sem editar `main` nem incorporar PR.

### Limites da página

- Não consulta contas nem APIs, não lê arquivos CSV, não sincroniza ou altera anúncios, e não afirma que qualquer valor digitado seja real ou conferido.
- TACOS usa gasto Ads dividido por vendas totais (orgânicas + atribuídas, sem dupla contagem); ACOS usa gasto Ads dividido por vendas atribuídas informadas manualmente. São métricas diferentes.
- Meta TACOS de 7,5% é uma referência configurável, não promessa de rentabilidade. A calculadora não contém margem, taxas, impostos, devoluções ou logística.
- Os cálculos são executados no navegador; o HTML não inclui analytics, cookies, armazenamento local nem envio de valores. Os campos são temporários e se perdem ao recarregar/fechar a página.
- Não insira credenciais, dados de clientes ou identificadores de pedidos. A mensalidade da ferramenta em USD é custo de software à parte do gasto em mídia e não é convertida automaticamente.

### Caminho de integração (ainda não implementado)

O caminho futuro exige autorização separada da titular em cada plataforma, desenvolvimento de integrações oficiais e atualização de tokens em armazenamento seguro no servidor. Mercado Livre Product Ads e vendas têm escopos/dados diferentes; Amazon Ads API e SP-API também são APIs separadas, sujeitas a cadastro, elegibilidade e aprovação. Depois de validar dados agregados, pode-se implementar um MCP de leitura e configurar um conector MCP remoto/local com Claude. Uma skill pode orientar o uso de ferramentas já existentes, mas não cria acesso ou integração. Nenhum passo deste roteiro pede que credenciais sejam enviadas ou publicadas.

Documentação oficial e detalhes do cálculo estão na própria página. A referência de Product Ads alerta que endpoints antigos foram desativados em 26/02/2026; use somente recursos atuais da documentação oficial.
