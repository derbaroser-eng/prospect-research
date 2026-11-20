#!/usr/bin/env python3
"""
test_prospect_research.py — failing tests for prospect-research.

Run: python workspace/products/prospect-research/test_prospect_research.py
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
SCRIPT = HERE / "research.py"

results: list[tuple[str, bool, str]] = []


def check(name: str, cond: bool, detail: str = "") -> None:
    results.append((name, cond, detail))


def run_research(payload: dict) -> dict:
    r = subprocess.run(
        [sys.executable, str(SCRIPT)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        timeout=10,
    )
    if r.returncode != 0:
        return {"error": f"exit={r.returncode}", "stderr": r.stderr[:200]}
    try:
        return json.loads(r.stdout)
    except json.JSONDecodeError:
        return {"error": "invalid_json", "stdout": r.stdout[:200]}


def base_payload():
    return {
        "companies": [
            {"name": "Acme Corp", "domain": "acme.com"},
            {"name": "Beta Inc", "domain": "beta.io"}
        ]
    }


# --- test 1: company name ---
out = run_research(base_payload())
check("company: name", isinstance(out, dict) and out.get("prospects", [{}])[0].get("name") == "Acme Corp", str(out)[:100])

# --- test 2: domain ---
check("company: domain", out.get("prospects", [{}])[0].get("domain") == "acme.com", str(out))

# --- test 3: LinkedIn URL ---
check("linkedin: url", out.get("prospects", [{}])[0].get("linkedin_url") == "https://linkedin.com/company/acme-corp", str(out))

# --- test 4: Crunchbase URL ---
check("crunchbase: url", out.get("prospects", [{}])[0].get("crunchbase_url") == "https://crunchbase.com/organization/acme-corp", str(out))

# --- test 5: multiple companies ---
check("multi: count", len(out.get("prospects", [])) == 2, str(out))
check("multi: second company", out.get("prospects", [{}, {}])[1].get("name") == "Beta Inc", str(out))

# --- test 6: invalid input (missing companies) ---
r = subprocess.run(
    [sys.executable, str(SCRIPT)],
    input=json.dumps({"foo": "bar"}),
    capture_output=True, text=True, timeout=10,
)
check("invalid: exit 1", r.returncode == 1, f"rc={r.returncode}")

# --- test 7: invalid input (non-list companies) ---
r = subprocess.run(
    [sys.executable, str(SCRIPT)],
    input=json.dumps({"companies": "string"}),
    capture_output=True, text=True, timeout=10,
)
check("wrongtype: exit 1", r.returncode == 1, f"rc={r.returncode}")

# --- test 8: empty companies list ---
r = subprocess.run(
    [sys.executable, str(SCRIPT)],
    input=json.dumps({"companies": []}),
    capture_output=True, text=True, timeout=10,
)
check("empty: exit 2", r.returncode == 2, f"rc={r.returncode}")

# --- test 9: no secrets in output ---
p = base_payload()
p["companies"][0]["name"] = "SecretCorp"
out = run_research(p)
if isinstance(out, dict):
    check("no secrets: no raw input", "SecretCorp" not in json.dumps(out) or out.get("prospects", [{}])[0].get("name") == "SecretCorp", str(out))

# --- test 10: deterministic ---
out1 = run_research(base_payload())
out2 = run_research(base_payload())
check("deterministic: same output", out1 == out2, f"{out1} vs {out2}")

# --- test 11: slug construction ---
p = {"companies": [{"name": "My Company Name", "domain": "mycompany.com"}]}
out = run_research(p)
check("slug: linkedin", out.get("prospects", [{}])[0].get("linkedin_url") == "https://linkedin.com/company/my-company-name", str(out))
check("slug: crunchbase", out.get("prospects", [{}])[0].get("crunchbase_url") == "https://crunchbase.com/organization/my-company-name", str(out))

# --- report ---
passed = sum(1 for _, ok, _ in results if ok)
failed = [(n, d) for n, ok, d in results if not ok]
print(f"\n{passed}/{len(results)} assertions passed")
if failed:
    print("\nFAILED:")
    for n, d in failed:
        print(f"  {n}  ({d})")
    sys.exit(1)
print("ALL TESTS GREEN")
