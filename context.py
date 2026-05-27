def fresh_context() -> dict:
    return {
        "user_question": "",
        "has_uploaded_data": False,
        "uploaded_file_path": None,
        "analysis_plan": {},
        "analysis_brief": {},
        "scraped_data": [],
        "raw_dataframe": None,
        "clean_dataframe": None,
        "eda_results": {},
        "charts": [],
        "insights": "",
        "report_markdown": "",
        "pdf_path": None,
        "agent_logs": [],
    }
