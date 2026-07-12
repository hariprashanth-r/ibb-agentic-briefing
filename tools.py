import sqlite3, json
from datetime import datetime, timezone

DB = "bank.db"
GCP = "call_history.json"

def _envelope(source: str, data, ok=True, error=None):
    return {
        "source": source,
        "ok": ok,
        "as_of": datetime.now(timezone.utc).isoformat(),
        "data": data,
        "error": error,
    }

def _query(sql, params):
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    rows = [dict(r) for r in conn.execute(sql, params).fetchall()]
    conn.close()
    return rows

def get_customer_profile(customer_id: str) -> dict:
    """Fetch core profile: name, segment (DDA/NON_DDA), income, tenure.

    Args:
        customer_id: Customer ID in the form C-1042.
    """
    try:
        rows = _query("SELECT * FROM customers WHERE customer_id=?", (customer_id,))
        if not rows:
            return _envelope("customers", None, ok=False, error="NOT_FOUND")
        return _envelope("customers", rows[0])
    except Exception as e:
        return _envelope("customers", None, ok=False, error=str(e))

def get_accounts(customer_id: str) -> dict:
    """Fetch all deposit accounts with balances and status."""
    try:
        return _envelope("accounts",
                         _query("SELECT * FROM accounts WHERE customer_id=?", (customer_id,)))
    except Exception as e:
        return _envelope("accounts", None, ok=False, error=str(e))

def get_cards(customer_id: str) -> dict:
    """Fetch all cards with type, limit and utilization."""
    try:
        return _envelope("cards",
                         _query("SELECT * FROM cards WHERE customer_id=?", (customer_id,)))
    except Exception as e:
        return _envelope("cards", None, ok=False, error=str(e))

def get_credit_risk(customer_id: str) -> dict:
    """Fetch credit score, default flag, and fraud score. Treat as high-sensitivity."""
    try:
        rows = _query("SELECT * FROM credit WHERE customer_id=?", (customer_id,))
        return _envelope("credit", rows[0] if rows else None,
                         ok=bool(rows), error=None if rows else "NOT_FOUND")
    except Exception as e:
        return _envelope("credit", None, ok=False, error=str(e))

def get_call_history(customer_id: str) -> dict:
    """Fetch recent call-center interactions from the GCP store."""
    try:
        data = json.load(open(GCP)).get(customer_id, [])
        return _envelope("call_history", data)
    except Exception as e:
        return _envelope("call_history", None, ok=False, error=str(e))