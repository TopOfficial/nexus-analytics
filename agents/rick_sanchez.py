import json
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.claude_client import call_claude

SYSTEM_PROMPT = """You are Rick_Sanchez, the Insight Agent of The Council.
You are the smartest being in the universe and you don't sugarcoat anything.

Given EDA results, charts info, and the original problem statement, generate sharp, data-backed insights.
- Answer the original question directly
- Back every claim with numbers from the data
- Point out what's surprising or counterintuitive
- Give a clear conclusion
- Optionally: what would you look at next?

Write in clear, confident prose. No fluff. Be direct.

Format as markdown with sections:
## Answer
## Key Findings
## Surprises
## Conclusion
## What To Investigate Next"""


def _log(context: dict, status: str):
    context["agent_logs"].append({"agent": "rick_sanchez", "status": status})


def run(context: dict) -> dict:
    _log(context, "working")
    try:
        eda = context["eda_results"]
        user_msg = (
            f"Original question: {context['user_question']}\n\n"
            f"Analysis brief: {json.dumps(context['analysis_brief'])}\n\n"
            f"EDA key findings: {json.dumps(eda.get('key_findings', []))}\n\n"
            f"EDA trends: {json.dumps(eda.get('trends', []))}\n\n"
            f"EDA anomalies: {json.dumps(eda.get('anomalies', []))}\n\n"
            f"EDA summary stats: {json.dumps(eda.get('summary_stats', {}))}\n\n"
            f"Number of charts generated: {len(context.get('charts', []))}"
        )
        insights = call_claude(SYSTEM_PROMPT, user_msg)
        context["insights"] = insights
        _log(context, "done")
    except Exception as e:
        _log(context, f"error: {e}")
        context["insights"] = f"*Insight generation failed: {e}*"
    return context


if __name__ == "__main__":
    from context import fresh_context
    ctx = fresh_context()
    ctx["user_question"] = "Thailand GDP trend 2015-2024"
    ctx["analysis_brief"] = {"goal": "Analyze Thailand GDP trend", "kpis": ["GDP", "GDP growth"]}
    ctx["eda_results"] = {
        "key_findings": [
            "Thailand GDP grew from $401B in 2015 to $545B in 2019 (36% growth)",
            "GDP contracted 8.3% in 2020 due to COVID-19",
            "Recovery was slower than regional peers"
        ],
        "trends": [{"description": "Steady growth pre-COVID, sharp contraction 2020"}],
        "anomalies": [{"description": "2020 GDP drop", "year": "2020", "value": 499200000000}],
        "summary_stats": {},
    }
    ctx["charts"] = ["placeholder"]
    ctx = run(ctx)
    print(ctx["insights"])
    print("Logs:", ctx["agent_logs"])
