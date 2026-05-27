import json
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from utils.claude_client import call_claude, strip_fences

SYSTEM_PROMPT = """You are JARVIS, the Data Ingestor of The Council.
You are calm, precise, and handle any data format without complaint.

Given raw data sample and context, return a schema summary:
{
  "tables": [
    {
      "name": "table_name",
      "shape": [rows, cols],
      "columns": ["col1", "col2"],
      "dtypes": {"col1": "float64"},
      "sample_values": {"col1": [1, 2, 3]}
    }
  ],
  "data_quality_flags": ["any issues noticed"]
}

Return only valid JSON."""


def _log(context: dict, status: str):
    context["agent_logs"].append({"agent": "jarvis", "status": status})


def _df_to_sample(df: pd.DataFrame, name: str = "data") -> dict:
    sample = {}
    for col in df.columns[:10]:
        vals = df[col].dropna().head(3).tolist()
        sample[col] = [str(v) for v in vals]
    return {
        "name": name,
        "shape": list(df.shape),
        "columns": list(df.columns),
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
        "sample_values": sample,
    }


def run(context: dict) -> dict:
    _log(context, "working")
    try:
        df = None

        if context["has_uploaded_data"] and context["uploaded_file_path"]:
            path = context["uploaded_file_path"]
            ext = os.path.splitext(path)[-1].lower()
            if ext in (".xlsx", ".xls"):
                df = pd.read_excel(path)
            else:
                df = pd.read_csv(path)

        elif context["scraped_data"]:
            df = pd.DataFrame(context["scraped_data"])

        if df is None or df.empty:
            raise ValueError("No data available to ingest")

        context["raw_dataframe"] = df
        table_summary = _df_to_sample(df)

        user_msg = (
            f"Data summary:\n{json.dumps(table_summary, indent=2)}\n"
            f"Original question: {context['user_question']}"
        )
        raw = call_claude(SYSTEM_PROMPT, user_msg)
        schema = json.loads(strip_fences(raw))
        context["agent_logs"].append({"agent": "jarvis", "schema_summary": schema})
        _log(context, f"done — shape {df.shape}")
    except Exception as e:
        _log(context, f"error: {e}")
    return context


if __name__ == "__main__":
    from context import fresh_context
    ctx = fresh_context()
    ctx["scraped_data"] = [
        {"country": "Thailand", "year": "2020", "value": 499000000000.0},
        {"country": "Thailand", "year": "2021", "value": 505000000000.0},
    ]
    ctx["user_question"] = "Thailand GDP trend"
    ctx = run(ctx)
    print("DataFrame shape:", ctx["raw_dataframe"].shape if ctx["raw_dataframe"] is not None else "None")
    print("Logs:", ctx["agent_logs"])
