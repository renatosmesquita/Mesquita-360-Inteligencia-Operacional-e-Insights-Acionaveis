import csv, json, sqlite3, uuid
from pathlib import Path
from datetime import datetime, date, timedelta

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
DB = OUT / "makro360_demo.db"

def read_csv(name):
    with (ROOT / "data" / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def num(row, key):
    return float(row.get(key) or 0)

def load_table(conn, table, rows):
    if not rows:
        return
    cols = list(rows[0].keys())
    conn.execute(f"DELETE FROM {table}")
    placeholders = ",".join("?" for _ in cols)
    col_sql = ",".join(cols)
    conn.executemany(
        f"INSERT INTO {table} ({col_sql}) VALUES ({placeholders})",
        [[r[c] for c in cols] for r in rows]
    )

def create_schema(conn):
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS contracts (
      contract_id TEXT PRIMARY KEY, client TEXT, region TEXT,
      planned_revenue REAL, target_margin_pct REAL,
      start_date TEXT, end_date TEXT, status TEXT
    );
    CREATE TABLE IF NOT EXISTS production (
      production_id TEXT PRIMARY KEY, contract_id TEXT, period TEXT,
      produced_value REAL, production_cost REAL
    );
    CREATE TABLE IF NOT EXISTS measurements (
      measurement_id TEXT PRIMARY KEY, contract_id TEXT, period TEXT,
      approved_value REAL, glosa_value REAL, status TEXT
    );
    CREATE TABLE IF NOT EXISTS invoices (
      invoice_id TEXT PRIMARY KEY, contract_id TEXT, period TEXT,
      invoice_value REAL, status TEXT
    );
    CREATE TABLE IF NOT EXISTS receivables (
      receivable_id TEXT PRIMARY KEY, contract_id TEXT, period TEXT,
      amount REAL, due_date TEXT, status TEXT
    );
    CREATE TABLE IF NOT EXISTS contract_kpis (
      contract_id TEXT, period TEXT, client TEXT, region TEXT,
      target_margin_pct REAL, margin_pct REAL, produced_value REAL,
      production_cost REAL, approved_value REAL, glosa_value REAL,
      invoice_value REAL, unmeasured_production_value REAL,
      approved_not_invoiced_value REAL, glosa_pct REAL,
      overdue_receivable_value REAL,
      PRIMARY KEY(contract_id, period)
    );
    CREATE TABLE IF NOT EXISTS insights (
      insight_id TEXT PRIMARY KEY, run_id TEXT, rule_id TEXT,
      contract_id TEXT, period TEXT, severity TEXT, title TEXT,
      evidence TEXT, recommended_action TEXT, owner_area TEXT,
      sla_business_days INTEGER, status TEXT, created_at TEXT
    );
    """)
    conn.commit()

def build_kpis(conn):
    conn.execute("DELETE FROM contract_kpis")
    contracts = conn.execute("SELECT * FROM contracts").fetchall()
    for c in contracts:
        cid, client, region, planned_rev, target, *_ = c
        periods = conn.execute("""
          SELECT period FROM production WHERE contract_id=?
          UNION SELECT period FROM measurements WHERE contract_id=?
          UNION SELECT period FROM invoices WHERE contract_id=?
          UNION SELECT period FROM receivables WHERE contract_id=?
        """, (cid,cid,cid,cid)).fetchall()
        for (period,) in periods:
            # Aggregate each fact independently before combining: prevents fan-out.
            p = conn.execute("SELECT COALESCE(SUM(produced_value),0), COALESCE(SUM(production_cost),0) FROM production WHERE contract_id=? AND period=?", (cid,period)).fetchone()
            m = conn.execute("SELECT COALESCE(SUM(approved_value),0), COALESCE(SUM(glosa_value),0) FROM measurements WHERE contract_id=? AND period=? AND status='APPROVED'", (cid,period)).fetchone()
            i = conn.execute("SELECT COALESCE(SUM(invoice_value),0) FROM invoices WHERE contract_id=? AND period=? AND status='ISSUED'", (cid,period)).fetchone()
            r = conn.execute("SELECT COALESCE(SUM(amount),0) FROM receivables WHERE contract_id=? AND status='OVERDUE'", (cid,)).fetchone()
            produced, cost = p
            approved, glosa = m
            invoiced = i[0]
            # This is a simplified proxy for demo purposes, not accounting margin.
            margin = (produced - cost) / produced if produced else 0
            glosa_pct = glosa / (approved + glosa) if (approved + glosa) else 0
            conn.execute("""INSERT INTO contract_kpis VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (cid,period,client,region,target,margin,produced,cost,approved,glosa,invoiced,
                 max(produced-approved,0), max(approved-invoiced,0), glosa_pct, r[0]))
    conn.commit()

def evaluate(conn):
    cfg = json.loads((ROOT / "config" / "rules.json").read_text(encoding="utf-8"))
    run_id = str(uuid.uuid4())
    now = datetime.now().isoformat(timespec="seconds")
    rows = conn.execute("SELECT * FROM contract_kpis").fetchall()
    cols = [d[0] for d in conn.execute("SELECT * FROM contract_kpis").description]
    for row in rows:
        k = dict(zip(cols,row))
        for rule in cfg["rules"]:
            if not rule["enabled"]:
                continue
            metric = float(k.get(rule["metric"],0) or 0)
            op, threshold = rule["operator"], float(rule["threshold"])
            fired = (op == "gt" and metric > threshold) or (op == "lt_target_gap" and metric < (float(k["target_margin_pct"])-threshold))
            if not fired:
                continue
            evidence = f'{rule["metric"]}={metric:.4f}; target_margin_pct={k["target_margin_pct"]:.4f}; period={k["period"]}'
            title = f'{rule["name"]} — {k["contract_id"]}'
            conn.execute("""INSERT INTO insights VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (str(uuid.uuid4()),run_id,rule["id"],k["contract_id"],k["period"],rule["severity"],
                 title,evidence,rule["action"],rule["owner_area"],rule["sla_business_days"],
                 "OPEN",now))
    conn.commit()
    return run_id

def main():
    OUT.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB)
    create_schema(conn)
    for table in ["contracts","production","measurements","invoices","receivables"]:
        load_table(conn, table, read_csv(table + ".csv"))
    build_kpis(conn)
    run_id = evaluate(conn)
    count = conn.execute("SELECT COUNT(*) FROM insights").fetchone()[0]
    print(f"Pipeline concluído. run_id={run_id}")
    print(f"Banco: {DB}")
    print(f"Insights abertos: {count}")
    conn.close()

if __name__ == "__main__":
    main()
