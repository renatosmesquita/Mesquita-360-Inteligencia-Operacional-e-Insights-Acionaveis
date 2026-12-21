# Mesquita 360 — Inteligência Operacional e Insights Acionáveis

> Projeto demonstrativo de portfólio. **Mesquita Engenharia é usada apenas como referência de cenário; os dados são fictícios e não representam informações reais da empresa.**

## Visão executiva

O Mesquita 360 demonstra como evoluir de dashboards para uma plataforma que conecta dados operacionais e financeiros a **alertas, recomendações, responsáveis, prazos e fluxos de trabalho**.

O caso de uso inicial acompanha o ciclo:

**Contrato → Produção → Medição → Faturamento → Recebimento → Rentabilidade**

Quando regras de negócio identificam risco de descumprimento de meta, a solução gera um insight acionável. Exemplos:

- margem projetada abaixo da meta: alerta para gestão do contrato;
- produção executada sem medição correspondente: pendência para medição;
- medição aprovada ainda não faturada: tarefa para faturamento;
- glosa acima da tolerância: análise da causa e eventual encaminhamento ao jurídico;
- recebimento vencido: sinalização ao financeiro.

A automação é graduada por criticidade. Notificações e abertura de tarefas podem ser automáticas; decisões que envolvem valores, contratos ou interpretação jurídica permanecem sujeitas à validação humana.

## O que este repositório entrega

- modelo de dados demonstrativo e dados sintéticos;
- pipeline local reproduzível em Python + SQLite (sem serviços pagos);
- motor de regras parametrizável;
- geração de alertas e ações recomendadas;
- trilha de auditoria dos eventos gerados;
- documentação de arquitetura, governança, operação e evolução;
- testes automatizados básicos.

## Quick start

Requisitos: Python 3.10 ou superior. Não há dependências externas.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

python src/run_pipeline.py
python src/report.py
python -m unittest discover -s tests -v
```

O pipeline cria `output/makro360_demo.db`, carrega os CSVs de `data/`, calcula indicadores, avalia regras e grava insights e ações. `report.py` imprime um resumo dos resultados.

## Estrutura

```text
mesquita360_actionable_intelligence/
├── data/                 # dados sintéticos
├── docs/                 # arquitetura, regras, operação e roadmap
├── sql/                  # DDL de referência para PostgreSQL
├── src/                  # pipeline e motor de regras
├── tests/                # testes automatizados
├── .github/workflows/    # CI simples
├── output/               # banco e relatórios gerados localmente
├── config/rules.json     # parâmetros de negócio
└── requirements.txt
```

## Arquitetura demonstrativa

1. **Ingestão:** CSVs representam extrações de contratos, produção, medições, faturamento e recebimentos.
2. **Persistência:** SQLite é usado apenas para facilitar a execução local. O DDL PostgreSQL em `sql/` representa a evolução para um ambiente corporativo.
3. **Transformação:** cálculo de indicadores por contrato, preservando o grão de cada evento.
4. **Regras:** regras versionadas em JSON detectam desvios e classificam criticidade.
5. **Ação:** cada insight recebe área responsável, ação sugerida, prazo-alvo e status.
6. **Consumo:** os resultados podem alimentar Power BI ou uma interface operacional.
7. **Auditoria:** cada execução e insight possui identificador, timestamp, regra e evidência.

## Exemplo de insight

Um contrato com margem projetada abaixo da meta pode gerar:

- **Insight:** risco de margem abaixo da meta;
- **Evidência:** margem projetada de 14%, meta de 20%;
- **Causa a investigar:** custos, produtividade, medição, glosas ou faturamento;
- **Ação:** solicitar análise do gestor do contrato;
- **Responsável:** Gestão de Contratos;
- **Prazo sugerido:** 2 dias úteis;
- **Governança:** recomendação, não decisão automática.

## Princípios de engenharia

- não somar fatos de grãos diferentes em um único join que multiplique valores;
- manter fatos separados para produção, medição, faturamento e recebimento;
- explicitar unidade, moeda, período e regra de cálculo;
- tornar limites configuráveis, versionados e aprovados pelo negócio;
- evitar automação irreversível sem aprovação humana;
- registrar origem, horário de carga, regra aplicada e evidência;
- segregar dados jurídicos e pessoais por perfil de acesso.

## Próximas evoluções

- trocar CSV por conectores para ERP, sistema operacional e repositório contratual;
- adotar PostgreSQL ou lakehouse como camada persistente;
- implementar transformações com dbt e testes de qualidade;
- orquestrar com Airflow;
- publicar eventos via API/webhook para ITSM, Teams ou e-mail;
- construir semantic model para Power BI;
- incorporar previsão de margem com validação estatística;
- criar workflow de aprovação e acompanhamento de planos de ação.

Consulte `docs/` antes de adaptar o projeto a um ambiente real.

## Autor

**Renato da Silva Mesquita** — Especialista em BI | Engenheiro de Dados | Arquiteto de Dados
