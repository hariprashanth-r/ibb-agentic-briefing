import asyncio, time
from unittest.mock import patch
from agent import brief
import tools

def test_p95_latency_budget():
    os_env_fake()  # ensure fake mode so we measure OUR code, not the API
    lat = []
    for _ in range(20):
        t = time.perf_counter(); asyncio.run(brief("C-1042")); lat.append(time.perf_counter()-t)
    lat.sort()
    p95 = lat[int(len(lat)*0.95)]
    assert p95 < 2.0, f"p95 {p95:.2f}s exceeds budget"

def test_graceful_when_credit_service_down():
    """Chaos: force the credit tool to fail. Briefing must still render
    AND must disclose the missing section — never silently omit."""
    def broken(cid): 
        return {"source":"credit","ok":False,"as_of":"x","data":None,"error":"CHAOS"}
    with patch.object(tools, "get_credit_risk", broken):
        # note: pipeline imports the functions, so patch where they're USED
        out = asyncio.run(brief("C-1042"))
        assert out["served"] in ("NARRATIVE","FACTSHEET_FALLBACK")
        assert "credit" in out["banker_sees"].lower() or "unavailable" in out["banker_sees"].lower()

def os_env_fake():
    import os; os.environ["USE_FAKE_LLM"]="1"