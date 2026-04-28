import re
from typing import Dict, List

import pandas as pd

from src.schemas import CIState, EvidenceItem


def rebuild_clean_evidence_table(state: CIState) -> None:
    """
    Rebuilds evidence table only from latest final agent outputs.
    This avoids stale evidence from earlier experiments.
    """

    clean_evidence = []

    latest_results = [
        state.research_result,
        state.financial_result,
        state.competitor_result,
        state.news_result
    ]

    for result in latest_results:
        if result and result.evidence:
            clean_evidence.extend(result.evidence)

    state.evidence_table = clean_evidence


def build_evidence_appendix(state: CIState) -> str:
    """
    Creates source appendix for transparency.
    """

    if not state.evidence_table:
        return "\n\nEvidence & Sources\nNo evidence captured."

    unique_items = []
    seen = set()

    for item in state.evidence_table:
        claim = item.claim or "No claim provided"
        source = item.source or "No source provided"
        confidence = item.confidence
        agent = item.agent_name

        key = (claim, source)

        if key not in seen:
            seen.add(key)
            unique_items.append({
                "agent": agent,
                "claim": claim,
                "source": source,
                "confidence": confidence
            })

    lines = ["\n\nEvidence & Sources"]

    for idx, item in enumerate(unique_items, start=1):
        lines.append(
            f"{idx}. {item['agent']} | Claim: {item['claim']} | "
            f"Source: {item['source']} | Confidence: {item['confidence']}"
        )

    return "\n".join(lines)


def extract_validation_status(validation_report: str) -> str:
    """
    Extract PASS / FAIL from validator report.
    Handles markdown formatting variations.
    """

    report_clean = validation_report.replace("*", "")

    match = re.search(
        r"Validation Status:\s*(PASS|FAIL)",
        report_clean,
        re.IGNORECASE
    )

    if match:
        return match.group(1).upper()

    return "UNKNOWN"


def count_retries_and_fallbacks(logs: List[str]) -> Dict:
    """
    Counts retry and fallback occurrences from pipeline logs.
    """

    retry_count = 0
    fallback_count = 0

    for log in logs:
        if "Attempt" in log:
            retry_count += 1

        if "Triggering fallback" in log:
            fallback_count += 1

    return {
        "retry_count": retry_count,
        "fallback_count": fallback_count
    }


def average_confidence(evidence_table: List[EvidenceItem]) -> float:
    """
    Computes average evidence confidence score.
    """

    if not evidence_table:
        return 0.0

    return round(
        sum(item.confidence for item in evidence_table) / len(evidence_table),
        3
    )


def build_evaluation_row(state: CIState) -> Dict:
    """
    Builds evaluation metrics for one pipeline run.
    """

    validation_report = state.validation_result.findings["validation_report"]
    retry_stats = count_retries_and_fallbacks(state.logs)

    return {
        "Company": state.company_name,
        "Validation Status": extract_validation_status(validation_report),
        "Evidence Count": len(state.evidence_table),
        "Average Confidence": average_confidence(state.evidence_table),
        "Retry Count": retry_stats["retry_count"],
        "Fallback Count": retry_stats["fallback_count"],
        "Log Count": len(state.logs)
    }


def build_evaluation_dataframe(states: List[CIState]) -> pd.DataFrame:
    """
    Builds a scorecard across multiple company runs.
    """

    return pd.DataFrame([
        build_evaluation_row(state)
        for state in states
    ])