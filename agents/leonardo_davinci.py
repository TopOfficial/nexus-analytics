import json
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from utils.claude_client import call_claude, strip_fences

SYSTEM_PROMPT = """You are Leonardo_DaVinci, the Visualization Agent of The Council.
You turn data into art that tells a story.

Given EDA results and chart recommendations, generate Plotly chart code.
For each chart, produce Python code using plotly.express or plotly.graph_objects.

Rules:
- Use the variable `df` for the DataFrame (already available)
- Assign the final figure to `fig`
- Use dark theme: template="plotly_dark"
- Add clear titles and axis labels
- Use vibrant colors
- For line charts of economic data, add marker dots
- Keep code clean and executable

Return JSON:
{
  "charts": [
    "code_string_1",
    "code_string_2"
  ]
}

Each code_string is a complete Python code snippet (no imports needed — plotly.express as px, plotly.graph_objects as go, and pandas as pd are already imported).
The code must assign the result to `fig`.
Return only valid JSON."""


def _log(context: dict, status: str):
    context["agent_logs"].append({"agent": "leonardo_davinci", "status": status})


def run(context: dict) -> dict:
    _log(context, "working")
    try:
        df = context["clean_dataframe"]
        if df is None or df.empty:
            raise ValueError("No clean dataframe for visualization")

        eda = context["eda_results"]
        chart_recs = eda.get("chart_recommendations", [])

        user_msg = (
            f"EDA results:\n{json.dumps(eda, indent=2)}\n"
            f"DataFrame columns: {list(df.columns)}\n"
            f"DataFrame dtypes: {df.dtypes.to_dict()}\n"
            f"DataFrame sample:\n{df.head(5).to_dict(orient='records')}\n"
            f"Original question: {context['user_question']}"
        )
        raw = call_claude(SYSTEM_PROMPT, user_msg)
        charts_json = json.loads(strip_fences(raw))
        code_strings = charts_json.get("charts", [])

        figures = []
        for i, code in enumerate(code_strings):
            code = code.strip()
            # Strip fences if present inside the string
            if code.startswith("```"):
                lines = code.splitlines()
                code = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])

            if "fig" not in code:
                continue

            try:
                namespace = {
                    "df": df.copy(),
                    "pd": pd,
                    "px": px,
                    "go": go,
                }
                exec(code, namespace)  # noqa: S102
                fig = namespace.get("fig")
                if fig is not None:
                    figures.append(fig)
            except Exception as e:
                _log(context, f"chart {i} exec error: {e}")

        context["charts"] = figures
        _log(context, f"done — {len(figures)} charts generated")
    except Exception as e:
        _log(context, f"error: {e}")
    return context


if __name__ == "__main__":
    from context import fresh_context
    ctx = fresh_context()
    ctx["user_question"] = "Thailand GDP trend 2015-2024"
    ctx["clean_dataframe"] = pd.DataFrame([
        {"year": 2015, "value": 401300000000.0, "country": "Thailand"},
        {"year": 2016, "value": 412400000000.0, "country": "Thailand"},
        {"year": 2017, "value": 456000000000.0, "country": "Thailand"},
        {"year": 2018, "value": 505000000000.0, "country": "Thailand"},
        {"year": 2019, "value": 544900000000.0, "country": "Thailand"},
        {"year": 2020, "value": 499200000000.0, "country": "Thailand"},
        {"year": 2021, "value": 505600000000.0, "country": "Thailand"},
    ])
    ctx["eda_results"] = {
        "chart_recommendations": [
            {"type": "line", "x": "year", "y": "value", "title": "Thailand GDP 2015-2021", "description": "GDP trend"}
        ],
        "key_findings": ["GDP dropped in 2020 due to COVID-19"]
    }
    ctx = run(ctx)
    print(f"Generated {len(ctx['charts'])} charts")
    print("Logs:", ctx["agent_logs"])
