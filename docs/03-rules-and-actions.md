# 03 — Regras, gatilhos e ações

## Matriz de decisão demonstrativa

| Regra | Condição | Severidade | Área | Ação |
|---|---|---|---|---|
| R001 | Margem projetada abaixo da meta menos tolerância | Alta | Gestão de Contratos | Abrir análise de rentabilidade |
| R002 | Produção não medida acima do limite | Crítica | Medição | Conciliar produção e boletins |
| R003 | Glosa percentual acima da tolerância | Alta | Faturamento | Classificar causa e reunir evidências |
| R004 | Medição aprovada não faturada acima do limite | Média | Faturamento | Investigar pendência de emissão |
| R005 | Recebível vencido acima do limite | Alta | Financeiro | Validar título e previsão de recebimento |

Os valores em `config/rules.json` são exemplos fictícios, não metas recomendadas para uma empresa real.

## Níveis de resposta

- **Normal:** monitoramento sem abertura de tarefa.
- **Atenção:** alerta preventivo ao responsável.
- **Crítico:** criação de pendência com SLA e escalonamento.
- **Grave:** comunicação gerencial e plano de ação formal.

## Ciclo de vida do insight

`OPEN → ACKNOWLEDGED → IN_PROGRESS → RESOLVED`

Estados adicionais possíveis: `DISMISSED` (com justificativa) e `REOPENED`.

Campos mínimos: ID, regra, versão da regra, contrato, período, evidência, severidade, responsável, SLA, status, timestamps, comentário de resolução e usuário que alterou o estado.

## Controles contra ruído

- janela de persistência para evitar alertas por oscilação pontual;
- deduplicação por regra + contrato + período;
- cooldown e agrupamento de eventos;
- thresholds por tipo de contrato/região quando houver justificativa;
- revisão periódica de falsos positivos;
- trilha de auditoria de alteração de parâmetros.

## Human-in-the-loop

O motor recomenda e encaminha. O responsável valida a causa, complementa evidências, escolhe a ação e registra a conclusão. Não automatizar contestação jurídica, alteração contratual ou decisão financeira sem autorização formal.
