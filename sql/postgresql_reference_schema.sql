-- DDL conceitual de referência para evolução em PostgreSQL.
-- Ajustar tipos, chaves, particionamento, índices e segurança ao ambiente real.
CREATE SCHEMA IF NOT EXISTS makro360;

CREATE TABLE IF NOT EXISTS makro360.dim_contract (
  contract_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  contract_id VARCHAR(40) NOT NULL,
  client_name VARCHAR(200) NOT NULL,
  region_code CHAR(2),
  target_margin_pct NUMERIC(9,4),
  valid_from DATE NOT NULL,
  valid_to DATE,
  is_current BOOLEAN NOT NULL DEFAULT TRUE
);

-- Fatos independentes: não fazer join direto entre fatos de granularidades
-- diferentes antes de agregá-los à mesma granularidade analítica.
CREATE TABLE IF NOT EXISTS makro360.fact_production (
  production_event_id VARCHAR(60) PRIMARY KEY,
  contract_id VARCHAR(40) NOT NULL,
  event_date DATE NOT NULL,
  period_key CHAR(7) NOT NULL,
  produced_value NUMERIC(18,2) NOT NULL,
  production_cost NUMERIC(18,2) NOT NULL,
  source_system VARCHAR(80),
  loaded_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS makro360.fact_measurement (
  measurement_line_id VARCHAR(60) PRIMARY KEY,
  contract_id VARCHAR(40) NOT NULL,
  measurement_date DATE NOT NULL,
  period_key CHAR(7) NOT NULL,
  approved_value NUMERIC(18,2) NOT NULL,
  glosa_value NUMERIC(18,2) NOT NULL DEFAULT 0,
  status VARCHAR(30) NOT NULL,
  source_system VARCHAR(80),
  loaded_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS makro360.fact_billing (
  invoice_id VARCHAR(60) PRIMARY KEY,
  contract_id VARCHAR(40) NOT NULL,
  invoice_date DATE,
  period_key CHAR(7) NOT NULL,
  invoice_value NUMERIC(18,2) NOT NULL,
  status VARCHAR(30) NOT NULL
);

CREATE TABLE IF NOT EXISTS makro360.fact_receivable (
  receivable_id VARCHAR(60) PRIMARY KEY,
  contract_id VARCHAR(40) NOT NULL,
  due_date DATE NOT NULL,
  period_key CHAR(7) NOT NULL,
  amount NUMERIC(18,2) NOT NULL,
  status VARCHAR(30) NOT NULL
);

CREATE TABLE IF NOT EXISTS makro360.fact_insight (
  insight_id UUID PRIMARY KEY,
  run_id UUID NOT NULL,
  rule_id VARCHAR(30) NOT NULL,
  contract_id VARCHAR(40) NOT NULL,
  period_key CHAR(7) NOT NULL,
  severity VARCHAR(20) NOT NULL,
  evidence JSONB NOT NULL,
  recommended_action TEXT NOT NULL,
  owner_area VARCHAR(100) NOT NULL,
  due_at TIMESTAMP,
  status VARCHAR(30) NOT NULL DEFAULT 'OPEN',
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  acknowledged_at TIMESTAMP,
  resolved_at TIMESTAMP
);

CREATE INDEX IF NOT EXISTS ix_fact_production_contract_period
  ON makro360.fact_production(contract_id, period_key);
CREATE INDEX IF NOT EXISTS ix_fact_measurement_contract_period
  ON makro360.fact_measurement(contract_id, period_key);
CREATE INDEX IF NOT EXISTS ix_fact_insight_status_severity
  ON makro360.fact_insight(status, severity, created_at);
