# 04 — Runbook operacional

## Execução local

1. Clonar o repositório.
2. Criar ambiente virtual Python 3.10+.
3. Executar `python src/run_pipeline.py`.
4. Consultar `python src/report.py`.
5. Rodar testes: `python -m unittest discover -s tests -v`.

## Frequência sugerida em ambiente real

- produção e medição: diária ou intradiária conforme disponibilidade da origem;
- faturamento e recebíveis: diária;
- regras críticas: após cada carga validada;
- reconciliação: a cada execução e fechamento mensal.

A frequência definitiva depende do SLA e da latência das fontes.

## Checklist de operação

- [ ] arquivos/fontes recebidos e dentro da janela esperada;
- [ ] contagem de registros comparada com a execução anterior;
- [ ] chaves de contrato sem correspondência investigadas;
- [ ] totais financeiros reconciliados com a origem;
- [ ] regras executadas com versão registrada;
- [ ] insights duplicados ou recorrentes avaliados;
- [ ] tarefas encaminhadas aos responsáveis;
- [ ] falhas registradas e reprocessamento controlado.

## Tratamento de falhas

| Falha | Resposta |
|---|---|
| Fonte não chegou | Não publicar KPIs como atualizados; alertar suporte/origem |
| Chave de contrato inválida | Quarentena e correção cadastral |
| Divergência de total | Bloquear publicação do período e reconciliar |
| Regra gerou excesso de alertas | Desabilitar regra via change control e revisar threshold |
| Workflow indisponível | Persistir insight e reprocessar envio com idempotência |

## Idempotência e reprocessamento

Em produção, cada carga deve ter `run_id`, watermark, checksum e estado. A gravação de insights deve usar chave de deduplicação (regra + entidade + período + versão) e preservar histórico de execuções. Reprocessar não pode gerar tarefas duplicadas.

## SLOs propostos para discussão

- disponibilidade da camada de dados;
- latência entre atualização da fonte e atualização do KPI;
- taxa de sucesso das cargas;
- percentual de registros conciliados;
- tempo médio até reconhecimento do insight;
- percentual de ações concluídas dentro do SLA.
