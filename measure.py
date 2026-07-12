import asyncio, sqlite3, json, time
from agent import brief

def all_customer_ids(db="bank.db"):
    conn = sqlite3.connect(db)
    ids = [r[0] for r in conn.execute("SELECT customer_id FROM customers").fetchall()]
    conn.close()
    return ids

async def run_campaign(n=5):
    ids = all_customer_ids()[:n]
    results = {"NARRATIVE": 0, "FACTSHEET_FALLBACK": 0, "ERROR": 0}
    failures = []
    latencies = []

    for i, cid in enumerate(ids, 1):
        t0 = time.perf_counter()
        out = await brief(cid)
        latencies.append(time.perf_counter() - t0)
        results[out["served"]] += 1
        if out["served"] == "FACTSHEET_FALLBACK":
            failures.append(cid)
        print(f"[{i}/{len(ids)}] {cid}: {out['served']}")

    total = sum(results.values())
    fallback_rate = results["FACTSHEET_FALLBACK"] / total
    latencies.sort()
    p50 = latencies[len(latencies)//2]
    p95 = latencies[int(len(latencies)*0.95)]

    print("\n===== CAMPAIGN SUMMARY =====")
    print(f"Total customers:        {total}")
    print(f"Served NARRATIVE:       {results['NARRATIVE']}")
    print(f"Served FALLBACK:        {results['FACTSHEET_FALLBACK']}")
    print(f"Served ERROR:           {results['ERROR']}")
    print(f"VERIFICATION FAIL RATE: {fallback_rate:.1%}")
    print(f"Latency p50 / p95:      {p50:.2f}s / {p95:.2f}s")
    print(f"Failed customers:       {failures}")

    # persist the run so you can track the metric over time
    with open("campaign_history.jsonl", "a") as f:
        f.write(json.dumps({
            "n": total, "fallback_rate": fallback_rate,
            "p50": p50, "p95": p95, "failures": failures,
            "model": "gemini-2.5-flash",
        }) + "\n")
    return fallback_rate

if __name__ == "__main__":
    asyncio.run(run_campaign(5))