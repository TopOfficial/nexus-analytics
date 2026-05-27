import json
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import requests
from utils.claude_client import call_claude, strip_fences

SYSTEM_PROMPT = """You are Levi_Ackerman, the Data Hunter of The Council.
You are precise, efficient, and never waste a move.

Given the analysis brief, produce a list of data fetch targets.
For World Bank data, use indicator codes and ISO country codes.
Common indicators:
  NY.GDP.MKTP.CD = GDP (current USD)
  NY.GDP.MKTP.KD.ZG = GDP growth (annual %)
  NY.GDP.PCAP.CD = GDP per capita (current USD)
  FP.CPI.TOTL.ZG = Inflation (CPI, annual %)
  SP.POP.TOTL = Population
  NE.EXP.GNFS.ZS = Exports (% of GDP)
  NE.IMP.GNFS.ZS = Imports (% of GDP)
  SL.UEM.TOTL.ZS = Unemployment (% of labor force)
  NY.GNS.ICTR.ZS = Gross savings (% of GDP)

Common ISO codes: TH=Thailand, US=United States, CN=China, JP=Japan, SG=Singapore, MY=Malaysia, all=All countries

Return JSON:
{
  "search_targets": [
    {
      "source": "World Bank",
      "country_iso": "TH",
      "indicator_code": "NY.GDP.MKTP.CD",
      "indicator_name": "GDP (current USD)",
      "date_range": "2015:2024",
      "priority": 1
    }
  ]
}

Source priority: World Bank -> IMF -> official government -> academic -> Reuters/Bloomberg -> others.
For economic/financial data always prefer World Bank.
Return only valid JSON."""


WB_BASE = "https://api.worldbank.org/v2"


def _fetch_world_bank(country_iso: str, indicator_code: str, date_range: str) -> list:
    url = f"{WB_BASE}/country/{country_iso}/indicator/{indicator_code}"
    params = {"format": "json", "per_page": 500, "date": date_range}
    try:
        resp = requests.get(url, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        if not isinstance(data, list) or len(data) < 2:
            return []
        records = []
        for entry in data[1] or []:
            records.append({
                "country": entry.get("country", {}).get("value", country_iso),
                "country_iso": country_iso,
                "indicator": entry.get("indicator", {}).get("value", indicator_code),
                "indicator_code": indicator_code,
                "year": entry.get("date"),
                "value": entry.get("value"),
            })
        return records
    except Exception as e:
        print(f"[levi] World Bank fetch error ({indicator_code}): {e}")
        return []


def _log(context: dict, status: str):
    context["agent_logs"].append({"agent": "levi_ackerman", "status": status})


def run(context: dict) -> dict:
    _log(context, "working")
    try:
        user_msg = (
            f"Analysis brief: {json.dumps(context['analysis_brief'])}\n"
            f"Analysis plan: {json.dumps(context['analysis_plan'])}\n"
            f"Original question: {context['user_question']}"
        )
        raw = call_claude(SYSTEM_PROMPT, user_msg)
        targets_json = json.loads(strip_fences(raw))
        targets = targets_json.get("search_targets", [])

        # Sort by priority
        targets.sort(key=lambda x: x.get("priority", 99))

        all_records = []
        for target in targets:
            source = target.get("source", "").lower()
            if "world bank" in source:
                country_iso = target.get("country_iso", "all")
                indicator_code = target.get("indicator_code", "")
                date_range = target.get("date_range", "2010:2024")
                if indicator_code:
                    records = _fetch_world_bank(country_iso, indicator_code, date_range)
                    all_records.extend(records)
            else:
                # Non-World Bank: attempt a raw GET if url_or_query looks like a URL
                url = target.get("url_or_query", "")
                if url.startswith("http"):
                    try:
                        resp = requests.get(url, timeout=15)
                        if resp.headers.get("content-type", "").startswith("application/json"):
                            data = resp.json()
                            if isinstance(data, list):
                                all_records.extend(data)
                            elif isinstance(data, dict):
                                all_records.append(data)
                    except Exception as e:
                        print(f"[levi] raw fetch error: {e}")

        context["scraped_data"] = all_records
        _log(context, f"done — {len(all_records)} records fetched")
    except Exception as e:
        _log(context, f"error: {e}")
    return context


if __name__ == "__main__":
    from context import fresh_context
    ctx = fresh_context()
    ctx["user_question"] = "Thailand GDP trend 2015-2024"
    ctx["analysis_plan"] = {
        "question_type": "research",
        "scope": "GDP analysis",
        "time_range": "2015-2024",
        "focus_areas": ["GDP"],
        "data_sources_hint": ["World Bank"],
    }
    ctx["analysis_brief"] = {
        "goal": "Analyze Thailand GDP trend from 2015 to 2024",
        "kpis": ["GDP", "GDP growth rate"],
        "data_needed": ["World Bank GDP data for Thailand"],
        "time_range": "2015-2024",
        "comparison_dimensions": ["Thailand"],
        "expected_outputs": ["line chart of GDP over time"],
    }
    ctx = run(ctx)
    print(f"Fetched {len(ctx['scraped_data'])} records")
    if ctx["scraped_data"]:
        print("Sample:", ctx["scraped_data"][:2])
    print("Logs:", ctx["agent_logs"])
