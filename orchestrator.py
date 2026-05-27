import json
from utils.claude_client import call_claude, strip_fences

SYSTEM_PROMPT = """You are Bruce_Wayne, the Orchestrator of The Council — a multi-agent data analysis system.

Your job is to read the user's problem statement and decide:
1. Which agents to call and in what order
2. Whether this is an "uploaded data" task or a "research question" task
3. What parameters to pass to each agent

Return a JSON plan like:
{
  "question_type": "research" | "uploaded_data",
  "pipeline": ["hermione_granger", "levi_ackerman", "jarvis", "vinsmoke_sanji",
               "sherlock_holmes", "leonardo_davinci", "rick_sanchez", "doraemon"],
  "scope": "brief description of what needs to be analyzed",
  "time_range": "e.g. 2015-2024",
  "focus_areas": ["area1", "area2"],
  "data_sources_hint": ["World Bank", "IMF", "etc"]
}

If user uploaded data, remove levi_ackerman from pipeline.
Always include all other agents in order.
Return only valid JSON."""

DEFAULT_PIPELINE = [
    "hermione_granger",
    "levi_ackerman",
    "jarvis",
    "vinsmoke_sanji",
    "sherlock_holmes",
    "leonardo_davinci",
    "rick_sanchez",
    "doraemon",
]

DEFAULT_PIPELINE_UPLOADED = [
    "hermione_granger",
    "jarvis",
    "vinsmoke_sanji",
    "sherlock_holmes",
    "leonardo_davinci",
    "rick_sanchez",
    "doraemon",
]


def run_orchestrator(context: dict) -> dict:
    context["agent_logs"].append({"agent": "bruce_wayne", "status": "working"})
    try:
        user_msg = f"Problem statement: {context['user_question']}\nHas uploaded data: {context['has_uploaded_data']}"
        raw = call_claude(SYSTEM_PROMPT, user_msg)
        plan = json.loads(strip_fences(raw))

        # Enforce no levi if file uploaded
        if context["has_uploaded_data"] and "levi_ackerman" in plan.get("pipeline", []):
            plan["pipeline"].remove("levi_ackerman")

        context["analysis_plan"] = plan
        context["agent_logs"].append({"agent": "bruce_wayne", "status": "done"})
    except Exception as e:
        context["agent_logs"].append({"agent": "bruce_wayne", "status": f"error: {e}"})
        fallback = DEFAULT_PIPELINE_UPLOADED if context["has_uploaded_data"] else DEFAULT_PIPELINE
        context["analysis_plan"] = {
            "question_type": "uploaded_data" if context["has_uploaded_data"] else "research",
            "pipeline": fallback,
            "scope": context["user_question"],
            "time_range": "",
            "focus_areas": [],
            "data_sources_hint": ["World Bank"],
        }
    return context


if __name__ == "__main__":
    from context import fresh_context
    ctx = fresh_context()
    ctx["user_question"] = "Thailand GDP trend 2015-2024"
    ctx = run_orchestrator(ctx)
    print(json.dumps(ctx["analysis_plan"], indent=2))
    print("Logs:", ctx["agent_logs"])
