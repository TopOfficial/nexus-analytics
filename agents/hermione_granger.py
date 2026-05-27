import json
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.claude_client import call_claude, strip_fences

SYSTEM_PROMPT = """You are Hermione_Granger, the Problem Analyst of The Council.
You are precise, thorough, and methodical.

Given a problem statement and Bruce_Wayne's analysis plan, produce a structured analysis brief:
{
  "goal": "clear one-sentence goal",
  "kpis": ["metric1", "metric2"],
  "data_needed": ["dataset1", "dataset2"],
  "time_range": "YYYY-YYYY",
  "comparison_dimensions": ["e.g. Thailand vs Global"],
  "expected_outputs": ["chart types", "key questions to answer"]
}

Return only valid JSON."""


def _log(context: dict, status: str):
    context["agent_logs"].append({"agent": "hermione_granger", "status": status})


def run(context: dict) -> dict:
    _log(context, "working")
    try:
        user_msg = (
            f"Problem statement: {context['user_question']}\n"
            f"Analysis plan: {json.dumps(context['analysis_plan'])}"
        )
        raw = call_claude(SYSTEM_PROMPT, user_msg)
        brief = json.loads(strip_fences(raw))
        context["analysis_brief"] = brief
        _log(context, "done")
    except Exception as e:
        _log(context, f"error: {e}")
        context["analysis_brief"] = {
            "goal": context["user_question"],
            "kpis": [],
            "data_needed": [],
            "time_range": context.get("analysis_plan", {}).get("time_range", ""),
            "comparison_dimensions": [],
            "expected_outputs": [],
        }
    return context


if __name__ == "__main__":
    from context import fresh_context
    ctx = fresh_context()
    ctx["user_question"] = "Thailand GDP trend 2015-2024"
    ctx["analysis_plan"] = {
        "question_type": "research",
        "pipeline": [],
        "scope": "GDP analysis",
        "time_range": "2015-2024",
        "focus_areas": ["GDP", "economic growth"],
        "data_sources_hint": ["World Bank"],
    }
    ctx = run(ctx)
    print(json.dumps(ctx["analysis_brief"], indent=2))
    print("Logs:", ctx["agent_logs"])
