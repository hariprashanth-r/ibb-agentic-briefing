"""Golden truth for the seeded bank. Generated ONCE by inspecting bank.db,
then frozen. If you re-seed with a different random seed, regenerate this."""
import sqlite3, json

def derive_golden(db="bank.db", gcp="call_history.json"):
    """Read the source of truth directly from the DB — bypassing all
    agent/LLM logic — so we have an independent oracle to test against."""
    conn = sqlite3.connect(db); conn.row_factory = sqlite3.Row
    golden = {}
    for cust in conn.execute("SELECT * FROM customers").fetchall():
        cid = cust["customer_id"]
        cards = conn.execute("SELECT * FROM cards WHERE customer_id=?", (cid,)).fetchall()
        credit = conn.execute("SELECT * FROM credit WHERE customer_id=?", (cid,)).fetchone()
        accts = conn.execute("SELECT * FROM accounts WHERE customer_id=?", (cid,)).fetchall()
        golden[cid] = {
            "segment": cust["segment"],
            "income": cust["annual_income"],
            "n_cards": len(cards),
            "n_accounts": len(accts),
            "credit_score": credit["credit_score"] if credit else None,
            "fraud_score": credit["fraud_score"] if credit else None,
            "default_flag": credit["default_flag"] if credit else None,
        }
    conn.close()
    return golden

# Freeze it to disk so tests don't depend on live DB reads
if __name__ == "__main__":
    json.dump(derive_golden(), open("evals/golden.json", "w"), indent=2)
    print("Golden truth frozen to evals/golden.json")