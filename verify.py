import re

def extract_numbers(text: str) -> set[str]:
    # normalize: strip commas/currency, capture ints and decimals
    return set(re.findall(r"\d+(?:\.\d+)?", text.replace(",", "")))

def verify_numbers(facts: str, narrative: str) -> dict:
    source = extract_numbers(facts)
    output = extract_numbers(narrative)
    invented = output - source
    # allow trivial counts the model may legitimately compute (e.g. "2 cards")
    invented = {n for n in invented if float(n) > 12}
    return {"pass": not invented, "invented_numbers": sorted(invented)}

def verify_missing_data_disclosed(bundle: dict, narrative: str) -> dict:
    failed = [s for s, sec in bundle["sections"].items() if not sec["ok"]]
    undisclosed = [s for s in failed
                   if s not in narrative.lower()
                   and "unavailable" not in narrative.lower()
                   and "missing" not in narrative.lower()]
    return {"pass": not undisclosed, "undisclosed_failures": undisclosed}