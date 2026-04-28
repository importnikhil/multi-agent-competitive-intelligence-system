from src.schemas import CIState, create_initial_state
from src.logger import add_log, execute_with_retry_and_fallback
from src.tools import preprocess_financials
from src.agents import (
    research_agent,
    research_agent_fallback,
    financial_agent,
    financial_agent_fallback,
    competitor_agent,
    competitor_agent_fallback,
    final_news_agent_clean,
    final_news_agent_fallback,
    final_synthesis_agent,
    validator_agent_final
)
from src.evaluator import rebuild_clean_evidence_table


def run_ci_pipeline(company_name: str, simulate_failure: bool = False) -> CIState:
    """
    Runs the full Competitive Intelligence multi-agent pipeline.

    This function acts as the Supervisor / Orchestrator.
    It coordinates all worker agents and returns the completed CIState.
    """

    pipeline_state = create_initial_state(
        company_name=company_name,
        simulate_failure=simulate_failure
    )

    add_log(pipeline_state, f"Supervisor initialized pipeline for {company_name}.")

    research_result = execute_with_retry_and_fallback(
        state=pipeline_state,
        agent_function=research_agent,
        agent_name="Research Agent",
        fallback_function=research_agent_fallback
    )

    pipeline_state.research_result = research_result

    financial_result = execute_with_retry_and_fallback(
        state=pipeline_state,
        agent_function=financial_agent,
        agent_name="Financial Agent",
        fallback_function=financial_agent_fallback
    )

    pipeline_state.financial_result = financial_result

    competitor_result = execute_with_retry_and_fallback(
        state=pipeline_state,
        agent_function=competitor_agent,
        agent_name="Competitor Agent",
        fallback_function=competitor_agent_fallback
    )

    pipeline_state.competitor_result = competitor_result

    news_result = execute_with_retry_and_fallback(
        state=pipeline_state,
        agent_function=final_news_agent_clean,
        agent_name="Final News Agent",
        fallback_function=final_news_agent_fallback
    )

    pipeline_state.news_result = news_result

    if pipeline_state.financial_result and pipeline_state.financial_result.status == "success":
        if "financial_disclaimer" not in pipeline_state.financial_result.findings:
            pipeline_state.financial_result.findings = preprocess_financials(
                pipeline_state.financial_result.findings,
                company_name=company_name
            )

    rebuild_clean_evidence_table(pipeline_state)

    synthesis_result = execute_with_retry_and_fallback(
        state=pipeline_state,
        agent_function=final_synthesis_agent,
        agent_name="Final Synthesis Agent"
    )

    pipeline_state.synthesis_result = synthesis_result
    pipeline_state.draft_brief = synthesis_result.findings["final_brief"]
    pipeline_state.final_brief = pipeline_state.draft_brief

    validation_result = execute_with_retry_and_fallback(
        state=pipeline_state,
        agent_function=validator_agent_final,
        agent_name="Final Validator Agent"
    )

    pipeline_state.validation_result = validation_result

    add_log(pipeline_state, f"Supervisor completed pipeline for {company_name}.")

    return pipeline_state