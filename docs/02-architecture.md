# 02 — Arquitetura e fluxo

```mermaid
flowchart LR
  A[ERP / Protheus] --> B[Ingestão]
  C[Sistema de operação] --> B
  D[Planilhas / contratos] --> B
  B --> E[Raw / staging]
  E --> F[Modelo integrado por contrato e período]
  F --> G[Indicadores]
  G --> H[Motor de regras]
  H --> I[Insights e ações]
  I --> J[Workflow / ITSM / e-mail]
  I --> K[Power BI / Semantic Model]
  J --> L[Responsável humano]
  L --> M[Status, evidência e resolução]
  M --> I
```

## Camadas

- **Fontes:** ERP, produção, medições, faturamento, financeiro e repositório de contratos.
- **Raw:** cópia rastreável da origem, com timestamp e identificador de carga.
- **Staging:** padronização de tipos, chaves, status e datas.
- **Core/serving:** fatos separados por evento e dimensões conformadas.
- **Metrics:** KPIs agregados em contrato + período.
- **Decisioning:** regras versionadas e motor de avaliação.
- **Action management:** tarefas, responsáveis, SLA, evidências e encerramento.
- **Consumption:** Power BI, portal ou integração com ITSM.

## Decisão de modelagem

Produção, medição, faturamento e recebíveis têm granularidades diferentes. Agregar cada fato por contrato/período antes de combiná-los evita duplicação de valores (fan-out). Para produção real, desenhar dimensões e chaves substitutas, histórico SCD2 e reconciliação com os totais da origem.

## Evolução tecnológica sugerida

MVP: Python + SQLite + CSV sintético.
Produção: conectores/CDC ou APIs aprovadas + PostgreSQL/lakehouse + dbt + Airflow + semantic model Power BI + API/workflow.
