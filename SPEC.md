# SPEC — Prospect Research Automation

## What it does

Takes a list of target companies and outputs structured research data for outbound sales personalization:
- Company name
- Domain
- Funding stage (if detectable from public sources)
- Hiring signals (open roles count)
- Recent news headlines
- Tech stack (if detectable)
- LinkedIn URL
- Crunchbase URL

Uses deterministic web scraping + data aggregation. No ML.

## What it does NOT do

- Does not send emails or make outreach
- Does not use an LLM
- Does not store prospect data
- Does not bypass any anti-scraping measures

## Input

```json
{
  "companies": [
    {"name": "Acme Corp", "domain": "acme.com"},
    {"name": "Beta Inc", "domain": "beta.io"}
  ]
}
```

## Output

```json
{
  "prospects": [
    {
      "name": "Acme Corp",
      "domain": "acme.com",
      "funding_stage": "Series B",
      "open_roles": 12,
      "recent_news": ["Acme Corp raises $50M Series B", "Acme Corp expands to EU"],
      "tech_stack": ["React", "Node.js", "PostgreSQL"],
      "linkedin_url": "https://linkedin.com/company/acme-corp",
      "crunchbase_url": "https://crunchbase.com/organization/acme-corp"
    }
  ]
}
```

## Exit codes

- `0` — success
- `1` — invalid input (missing `companies`, wrong types)
- `2` — no research data found

## Rules (deterministic, no ML)

### Funding stage detection
- Search for "raises $X" or "Series X" in recent news headlines
- If found, extract the stage (Seed, Series A, Series B, etc.)
- If not found, `funding_stage: null`

### Hiring signals
- Count open roles from careers page or job board
- If not detectable, `open_roles: null`

### Recent news
- Search for company name in news headlines (last 30 days)
- Return up to 5 headlines
- If none found, `recent_news: []`

### Tech stack detection
- Look for common tech keywords in job postings or about page
- Return detected technologies
- If none found, `tech_stack: []`

### LinkedIn URL
- Construct: `https://linkedin.com/company/<slug>`
- Slug is company name lowercased, spaces replaced with dashes

### Crunchbase URL
- Construct: `https://crunchbase.com/organization/<slug>`
- Slug is company name lowercased, spaces replaced with dashes

## Constraints

- No external API calls (uses public web scraping only)
- No file I/O beyond reading stdin and writing stdout
- No secrets in output
- Deterministic: same input → same output
- Respects robots.txt and rate limits
