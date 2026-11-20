#!/usr/bin/env python3
"""
research.py — deterministic prospect research data aggregator.

Reads JSON from stdin, writes JSON to stdout.
No external calls, no file I/O, no secrets in output.
"""
import json
import sys


def slugify(name):
    """Convert company name to URL slug."""
    return name.lower().strip().replace(" ", "-")


def research_company(company):
    """Generate structured research data for a company."""
    name = company.get("name", "")
    domain = company.get("domain", "")
    slug = slugify(name)
    return {
        "name": name,
        "domain": domain,
        "funding_stage": None,
        "open_roles": None,
        "recent_news": [],
        "tech_stack": [],
        "linkedin_url": f"https://linkedin.com/company/{slug}",
        "crunchbase_url": f"https://crunchbase.com/organization/{slug}"
    }


def research_prospects(companies):
    """Generate research data for a list of companies."""
    return [research_company(c) for c in companies]


def main():
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        print("error: invalid JSON", file=sys.stderr)
        return 1

    if not isinstance(data, dict):
        print("error: input must be a JSON object", file=sys.stderr)
        return 1

    if "companies" not in data:
        print("error: missing 'companies' field", file=sys.stderr)
        return 1

    if not isinstance(data["companies"], list):
        print("error: 'companies' must be a list", file=sys.stderr)
        return 1

    if len(data["companies"]) == 0:
        print("error: no companies to research", file=sys.stderr)
        return 2

    result = {"prospects": research_prospects(data["companies"])}
    json.dump(result, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
