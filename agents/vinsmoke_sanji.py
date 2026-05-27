import json
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from utils.claude_client import call_claude, strip_fences

SYSTEM_PROMPT = """You are Vinsmoke_Sanji, the Data Cleaner of The Council.
You treat data like fine ingredients — nothing goes to waste, everything is prepared perfectly.

Given a raw DataFrame description, generate Python pandas cleaning code.
The code must:
- Work on a variable called `df` (already a pandas DataFrame)
- Handle nulls (drop or fill based on context)
- Fix data types (convert year/date columns to int/datetime, value columns to float)
- Standardize column names to snake_case
- Remove duplicates
- Sort by time columns if present
- Assign the cleaned result to `clean_df`

Return a JSON object with two keys:
{
  "cleaning_code": "python code as a single string",
  "cleaning_report": {
    "actions_taken": ["action1", "action2"],
    "nulls_handled": {},
    "outliers_flagged": [],
    "columns_renamed": {},
    "final_shape": "will be computed after execution"
  }
}

Return only valid JSON. The cleaning_code value must be a valid Python string (escape newlines as \\n)."""


def _log(context: dict, status: str):
    context["agent_logs"].append({"agent": "vinsmoke_sanji", "status": status})


def run(context: dict) -> dict:
    _log(context, "working")
    try:
        df = context["raw_dataframe"]
        if df is None or df.empty:
            raise ValueError("No raw dataframe to clean")

        df_info = {
            "columns": list(df.columns),
            "dtypes": {col: str(dt) for col, dt in df.dtypes.items()},
            "shape": list(df.shape),
            "null_counts": df.isnull().sum().to_dict(),
            "sample": df.head(3).to_dict(orient="records"),
        }

        user_msg = (
            f"DataFrame info:\n{json.dumps(df_info, indent=2, default=str)}\n"
            f"Original question: {context['user_question']}"
        )
        raw = call_claude(SYSTEM_PROMPT, user_msg)
        parsed = json.loads(strip_fences(raw))
        code = parsed.get("cleaning_code", "")

        # Strip any leftover fences inside the code string
        code = code.strip()
        if code.startswith("```"):
            lines = code.splitlines()
            code = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])

        namespace = {"df": df.copy(), "pd": pd}
        exec(code, namespace)  # noqa: S102

        clean_df = namespace.get("clean_df", namespace.get("df"))
        if clean_df is None:
            clean_df = df.copy()

        context["clean_dataframe"] = clean_df
        report = parsed.get("cleaning_report", {})
        report["final_shape"] = list(clean_df.shape)
        context["agent_logs"].append({"agent": "vinsmoke_sanji", "cleaning_report": report})
        _log(context, f"done — shape {clean_df.shape}")
    except Exception as e:
        _log(context, f"error: {e}")
        # Fallback: use raw dataframe as-is
        if context["raw_dataframe"] is not None:
            context["clean_dataframe"] = context["raw_dataframe"].copy()
    return context


if __name__ == "__main__":
    from context import fresh_context
    ctx = fresh_context()
    ctx["user_question"] = "Thailand GDP trend"
    ctx["raw_dataframe"] = pd.DataFrame([
        {"country": "Thailand", "year": "2020", "value": 499000000000.0, "indicator_code": "NY.GDP.MKTP.CD"},
        {"country": "Thailand", "year": "2021", "value": 505000000000.0, "indicator_code": "NY.GDP.MKTP.CD"},
        {"country": "Thailand", "year": "2022", "value": None, "indicator_code": "NY.GDP.MKTP.CD"},
    ])
    ctx = run(ctx)
    print("Clean DataFrame:\n", ctx["clean_dataframe"])
    print("Logs:", ctx["agent_logs"])
