import json
from pipeline import gather

GOLDEN = json.load(open("evals/golden.json"))

def test_income_exact():
    """Income in the bundle must exactly match source. Financial facts
    are exact-match, never fuzzy."""
    for cid, truth in list(GOLDEN.items())[:15]:
        bundle = gather(cid)
        assert bundle["profile"]["data"]["annual_income"] == truth["income"], \
            f"{cid}: income mismatch"

def test_credit_score_exact():
    for cid, truth in list(GOLDEN.items())[:15]:
        bundle = gather(cid)
        credit = bundle["sections"].get("credit", {}).get("data")
        if truth["credit_score"] is not None:
            assert credit["credit_score"] == truth["credit_score"], f"{cid}: score"