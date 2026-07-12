import sqlite3, json, random
from datetime import datetime, timedelta

def build_fake_bank(path="bank.db"):
    conn = sqlite3.connect(path)
    c = conn.cursor()
    c.executescript("""
    DROP TABLE IF EXISTS customers;
    DROP TABLE IF EXISTS accounts;
    DROP TABLE IF EXISTS cards;
    DROP TABLE IF EXISTS credit;

    CREATE TABLE customers(
        customer_id TEXT PRIMARY KEY,
        name TEXT, segment TEXT,          -- 'DDA' or 'NON_DDA'
        annual_income INTEGER,
        tenure_years REAL
    );
    CREATE TABLE accounts(
        account_id TEXT PRIMARY KEY,
        customer_id TEXT, type TEXT, balance REAL, status TEXT
    );
    CREATE TABLE cards(
        card_id TEXT PRIMARY KEY,
        customer_id TEXT, card_type TEXT, credit_limit INTEGER, utilization REAL
    );
    CREATE TABLE credit(
        customer_id TEXT PRIMARY KEY,
        credit_score INTEGER, default_flag INTEGER, fraud_score REAL
    );
    """)
    rng = random.Random(42)
    for i in range(1, 51):
        cid = f"C-{1000+i}"
        seg = rng.choice(["DDA", "NON_DDA"])
        c.execute("INSERT INTO customers VALUES (?,?,?,?,?)",
                  (cid, f"Customer {i}", seg, rng.randint(300000, 3000000),
                   round(rng.uniform(0.5, 20), 1)))
        for j in range(rng.randint(1, 3)):
            c.execute("INSERT INTO accounts VALUES (?,?,?,?,?)",
                      (f"A-{cid}-{j}", cid,
                       rng.choice(["SAVINGS", "CHECKING", "FD"]),
                       round(rng.uniform(1e4, 5e6), 2), "ACTIVE"))
        for j in range(rng.randint(0, 3)):
            c.execute("INSERT INTO cards VALUES (?,?,?,?,?)",
                      (f"K-{cid}-{j}", cid,
                       rng.choice(["PLATINUM", "GOLD", "BASIC"]),
                       rng.choice([100000, 300000, 500000]),
                       round(rng.uniform(0.05, 0.9), 2)))
        c.execute("INSERT INTO credit VALUES (?,?,?,?)",
                  (cid, rng.randint(550, 850), int(rng.random() < 0.08),
                   round(rng.random(), 3)))
    conn.commit(); conn.close()

def build_fake_gcp(path="call_history.json"):
    rng = random.Random(7)
    topics = ["home loan query", "card dispute", "asked about FD rates",
              "complaint about charges", "interested in mutual funds"]
    data = {}
    for i in range(1, 51):
        cid = f"C-{1000+i}"
        data[cid] = [{
            "date": (datetime.now() - timedelta(days=rng.randint(5, 300))).strftime("%Y-%m-%d"),
            "topic": rng.choice(topics),
            "sentiment": rng.choice(["positive", "neutral", "negative"])
        } for _ in range(rng.randint(0, 4))]
    json.dump(data, open(path, "w"), indent=2)

if __name__ == "__main__":
    build_fake_bank(); build_fake_gcp()
    print("Fake bank ready.")

#C:/Users/HariPrashanthChitty/.local/bin/python3.14.exe -c "import sqlite3; conn=sqlite3.connect('bank.db'); print(list(conn.execute('SELECT * FROM customers LIMIT 5'))); conn.close()"