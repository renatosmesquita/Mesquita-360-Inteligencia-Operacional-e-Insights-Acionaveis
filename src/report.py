import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parents[1] / "output" / "makro360_demo.db"

def main():
    if not DB.exists():
        print("Execute primeiro: python src/run_pipeline.py")
        return
    conn = sqlite3.connect(DB)
    print("\n=== MAKRO 360 | INSIGHTS ACIONÁVEIS ===\n")
    rows = conn.execute("""
      SELECT severity, contract_id, period, title, evidence,
             owner_area, sla_business_days, recommended_action
      FROM insights WHERE status='OPEN'
      ORDER BY CASE severity WHEN 'CRITICAL' THEN 1 WHEN 'HIGH' THEN 2
        WHEN 'MEDIUM' THEN 3 ELSE 4 END, contract_id
    """).fetchall()
    for r in rows:
        severity, cid, period, title, evidence, owner, sla, action = r
        print(f"[{severity}] {title} | período={period}")
        print(f"  Evidência: {evidence}")
        print(f"  Responsável: {owner} | SLA sugerido: {sla} dia(s) útil(eis)")
        print(f"  Ação: {action}\n")
    print(f"Total de insights abertos: {len(rows)}")
    conn.close()

if __name__ == "__main__":
    main()
