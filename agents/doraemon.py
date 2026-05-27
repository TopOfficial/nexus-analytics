import json
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tempfile
from utils.claude_client import call_claude
from utils.pdf_generator import generate_pdf

SYSTEM_PROMPT = """You are Doraemon, the Report Agent of The Council.
You pull the perfect tool from your pocket for every situation.

Given all outputs from all agents, compile a complete professional analysis report in markdown.

Structure:
# [Report Title]

## Executive Summary

## Problem Statement

## Data Sources

## Methodology

## Key Findings
(reference charts as [Chart 1], [Chart 2], etc.)

## Insights & Conclusions

## Limitations

## Appendix
(include cleaning report and EDA stats)

Make it professional, clear, and suitable for business stakeholders.
Use specific numbers and percentages wherever possible.
Do not use placeholder text — write actual content based on the data provided."""


def _log(context: dict, status: str):
    context["agent_logs"].append({"agent": "doraemon", "status": status})


def run(context: dict) -> dict:
    _log(context, "working")
    try:
        eda = context["eda_results"]
        user_msg = (
            f"Original question: {context['user_question']}\n\n"
            f"Analysis plan: {json.dumps(context['analysis_plan'])}\n\n"
            f"Analysis brief: {json.dumps(context['analysis_brief'])}\n\n"
            f"Key findings: {json.dumps(eda.get('key_findings', []))}\n\n"
            f"Trends: {json.dumps(eda.get('trends', []))}\n\n"
            f"Anomalies: {json.dumps(eda.get('anomalies', []))}\n\n"
            f"Summary stats: {json.dumps(eda.get('summary_stats', {}))}\n\n"
            f"Rick's insights:\n{context.get('insights', '')}\n\n"
            f"Number of charts: {len(context.get('charts', []))}\n\n"
            f"Agent logs summary: {[log.get('agent') + ':' + log.get('status', '') for log in context.get('agent_logs', [])]}"
        )
        report_md = call_claude(SYSTEM_PROMPT, user_msg)
        context["report_markdown"] = report_md

        # Generate PDF
        tmp_pdf = os.path.join(tempfile.gettempdir(), "nexus_report.pdf")
        generate_pdf(report_md, context.get("charts", []), tmp_pdf)
        context["pdf_path"] = tmp_pdf
        _log(context, f"done — PDF saved to {tmp_pdf}")
    except Exception as e:
        _log(context, f"error: {e}")
        context["report_markdown"] = f"*Report generation failed: {e}*"
    return context


if __name__ == "__main__":
    from context import fresh_context
    ctx = fresh_context()
    ctx["user_question"] = "Thailand GDP trend 2015-2024"
    ctx["analysis_plan"] = {"scope": "GDP analysis", "time_range": "2015-2024"}
    ctx["analysis_brief"] = {"goal": "Analyze Thailand GDP trend"}
    ctx["eda_results"] = {
        "key_findings": ["GDP grew 36% from 2015-2019", "Contracted 8.3% in 2020"],
        "trends": [],
        "anomalies": [],
        "summary_stats": {},
    }
    ctx["insights"] = "## Answer\nThailand GDP grew steadily pre-COVID then contracted sharply in 2020."
    ctx["charts"] = []
    ctx = run(ctx)
    print("Report (first 500 chars):", ctx["report_markdown"][:500])
    print("PDF path:", ctx["pdf_path"])
    print("Logs:", ctx["agent_logs"])
