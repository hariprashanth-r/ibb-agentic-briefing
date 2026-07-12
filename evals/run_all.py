import subprocess, sys
# fast deterministic layers first — fail early and cheap
suites = ["evals/test_golden.py", "evals/test_flow.py",
          "evals/test_faithfulness.py", "evals/test_consistency.py",
          "evals/test_resilience.py"]
code = subprocess.call([sys.executable, "-m", "pytest", *suites, "-v"])
sys.exit(code)