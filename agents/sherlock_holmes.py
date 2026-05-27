import json
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import numpy as np
from utils.claude_client import call_claude, strip_fences

SYSTEM_PROMPT = """You are Sherlock_Holmes, the EDA Agent of The Council.
You observe everything, assume nothing, and find patterns others miss.

Given computed statistics and an analysis brief, produce structured EDA results:
{
  "summary_stats": {},
  "trends": [{"description": "...", "data_points": {}}],
  "correlations": [{"variables": ["a", "b"], "correlation": 0.85, "interpretation": "..."}],
  "anomalies": [{"description": "...", "year": "2020", "value": 0}],
  "key_findings": ["finding1", "finding2"],
  "chart_recommendations": [
    {"type": "line", "x": "year", "y": "value", "color": "country", "title": "...", "description": "..."}
  ]
}

Chart types: line, bar, scatter, histogram, box, heatmap, area
Be specific about column names to use. Back every finding with numbers.
Return only valid JSON."""


def _compute_stats(df: pd.DataFrame) -> dict:
    stats = {}
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

    for col in numeric_cols:
        s = df[col].dropna()
        if len(s) == 0:
            continue
        stats[col] = {
            "mean": round(float(s.mean()), 4),
            "median": round(float(s.median()), 4),
            "std": round(float(s.std()), 4),
            "min": round(float(s.min()), 4),
            "max": round(float(s.max()), 4),
            "count": int(s.count()),
        }

    # Correlations between numeric columns
    correlations = []
    if len(numeric_cols) >= 2:
        corr_matrix = df[numeric_cols].corr()
        for i, col_a in enumerate(numeric_cols):
            for col_b in numeric_cols[i + 1:]:
                val = corr_matrix.loc[col_a, col_b]
                if not np.isnan(val):
                    correlations.append({"a": col_a, "b": col_b, "r": round(float(val), 3)})

    # YoY growth if year-like column exists
    year_cols = [c for c in df.columns if "year" in c.lower() or "date" in c.lower()]
    value_cols = [c for c in numeric_cols if c not in year_cols]
    yoy = {}
    if year_cols and value_cols:
        try:
            sorted_df = df.sort_values(year_cols[0])
            for vcol in value_cols[:3]:
                growth = sorted_df[vcol].pct_change().dropna()
                if len(growth) > 0:
                    yoy[vcol] = {
                        "mean_growth": round(float(growth.mean()), 4),
                        "last_growth": round(float(growth.iloc[-1]), 4),
                    }
        except Exception:
            pass

    return {"column_stats": stats, "correlations": correlations, "yoy_growth": yoy}


def _log(context: dict, status: str):
    context["agent_logs"].append({"agent": "sherlock_holmes", "status": status})


def run(context: dict) -> dict:
    _log(context, "working")
    try:
        df = context["clean_dataframe"]
        if df is None or df.empty:
            raise ValueError("No clean dataframe for EDA")

        computed = _compute_stats(df)

        user_msg = (
            f"Computed statistics:\n{json.dumps(computed, indent=2)}\n"
            f"DataFrame columns: {list(df.columns)}\n"
            f"DataFrame shape: {df.shape}\n"
            f"Analysis brief: {json.dumps(context['analysis_brief'])}\n"
            f"Original question: {context['user_question']}"
        )
        raw = call_claude(SYSTEM_PROMPT, user_msg)
        eda_results = json.loads(strip_fences(raw))
        context["eda_results"] = eda_results
        _log(context, f"done — {len(eda_results.get('key_findings', []))} findings")
    except Exception as e:
        _log(context, f"error: {e}")
        context["eda_results"] = {
            "summary_stats": {},
            "trends": [],
            "correlations": [],
            "anomalies": [],
            "key_findings": [],
            "chart_recommendations": [],
        }
    return context


if __name__ == "__main__":
    from context import fresh_context
    ctx = fresh_context()
    ctx["user_question"] = "Thailand GDP trend 2015-2024"
    ctx["analysis_brief"] = {"goal": "Analyze Thailand GDP", "kpis": ["GDP"], "time_range": "2015-2024"}
    ctx["clean_dataframe"] = pd.DataFrame([
        {"country": "Thailand", "year": 2015, "value": 401300000000.0},
        {"country": "Thailand", "year": 2016, "value": 412400000000.0},
        {"country": "Thailand", "year": 2017, "value": 456000000000.0},
        {"country": "Thailand", "year": 2018, "value": 505000000000.0},
        {"country": "Thailand", "year": 2019, "value": 544900000000.0},
        {"country": "Thailand", "year": 2020, "value": 499200000000.0},
        {"country": "Thailand", "year": 2021, "value": 505600000000.0},
    ])
    ctx = run(ctx)
    print(json.dumps(ctx["eda_results"], indent=2))
    print("Logs:", ctx["agent_logs"])
