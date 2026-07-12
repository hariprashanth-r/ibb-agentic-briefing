import json, asyncio
from agent import brief
from verify import verify_numbers, verify_missing_data_disclosed

# Use cached/fake narratives to avoid burning quota in CI
import os; os.environ["USE_FAKE_LLM"] = "1"

GOLDEN = json.load(open("evals/golden.json"))

def test_no_invented_numbers():
    """Faithfulness threshold: >=95% of briefings must pass numeric check."""
    ids = list(GOLDEN)[:15]
    passes = 0
    for cid in ids:
        out = asyncio.run(brief(cid))
        # in fake mode narrative is deterministic; in real mode use cache
        facts = out["facts"]
        narr = out["narrative"] or out["banker_sees"]
        if verify_numbers(facts, narr)["pass"]:
            passes += 1
    rate = passes / len(ids)
    assert rate >= 0.95, f"Numeric faithfulness only {rate:.0%}"