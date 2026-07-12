from concurrent.futures import ThreadPoolExecutor
from tools import (get_customer_profile, get_accounts, get_cards,
                   get_credit_risk, get_call_history)

DDA_TOOLS = [get_accounts, get_cards, get_credit_risk, get_call_history]
NON_DDA_TOOLS = [get_cards, get_credit_risk, get_call_history]  # e.g. no deposit accounts

def gather(customer_id: str) -> dict:
    profile = get_customer_profile(customer_id)
    if not profile["ok"]:
        return {"profile": profile, "sections": {}, "route": None}

    route = profile["data"]["segment"]              # deterministic router
    tools = DDA_TOOLS if route == "DDA" else NON_DDA_TOOLS

    with ThreadPoolExecutor(max_workers=4) as ex:   # parallel fan-out
        results = list(ex.map(lambda f: f(customer_id), tools))

    return {
        "profile": profile,
        "route": route,
        "sections": {r["source"]: r for r in results},
    }

def fact_sheet(bundle: dict) -> str:
    """Deterministic rendering. Every number the banker sees is born here."""
    p = bundle["profile"]["data"]
    lines = [f"CUSTOMER FACT SHEET — {p['customer_id']} ({p['name']})",
             f"Segment: {bundle['route']} | Tenure: {p['tenure_years']} yrs | "
             f"Income: ₹{p['annual_income']:,}"]
    for name, sec in bundle["sections"].items():
        if not sec["ok"]:
            lines.append(f"[{name.upper()}] ⚠ UNAVAILABLE ({sec['error']}) as of {sec['as_of']}")
            continue
        lines.append(f"[{name.upper()}] as of {sec['as_of']}")
        data = sec["data"]
        if isinstance(data, list):
            for row in data:
                lines.append("  " + ", ".join(f"{k}={v}" for k, v in row.items()))
        elif isinstance(data, dict):
            lines.append("  " + ", ".join(f"{k}={v}" for k, v in data.items()))
    return "\n".join(lines)

if __name__ == "__main__":
    b = gather("C-1042")
    print(fact_sheet(b))