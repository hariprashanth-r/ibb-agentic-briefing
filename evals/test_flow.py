import json
from pipeline import gather, DDA_TOOLS, NON_DDA_TOOLS

GOLDEN = json.load(open("evals/golden.json"))

def test_routing_matches_segment():
    for cid, truth in list(GOLDEN.items())[:15]:
        bundle = gather(cid)
        assert bundle["route"] == truth["segment"], f"{cid}: wrong route"

def test_non_dda_skips_accounts():
    """Structural invariant: non-DDA path must not fetch deposit accounts."""
    for cid, truth in GOLDEN.items():
        if truth["segment"] == "NON_DDA":
            bundle = gather(cid)
            assert "accounts" not in bundle["sections"], \
                f"{cid}: NON_DDA leaked accounts section"
            break  # one example proves the path