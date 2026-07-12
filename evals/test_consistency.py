import asyncio, re
from agent import brief

def extract_score(text):
    m = re.search(r"credit score of (\d+)", text or "")
    return m.group(1) if m else None

def test_credit_score_stable_across_runs():
    """The SAME hard fact must appear identically across repeated runs."""
    scores = []
    for _ in range(5):
        out = asyncio.run(brief("C-1042"))
        scores.append(extract_score(out["banker_sees"]))
    assert len(set(scores)) == 1, f"Credit score varied across runs: {scores}"