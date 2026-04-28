from src.schemas import CIState, AgentResult, EvidenceItem
from src.tools import (
    TICKER_MAP,
    call_llm,
    web_search,
    wikipedia_summary,
    get_financial_data,
    google_news_rss_search,
    filter_material_news_for_company
)


def research_agent(state: CIState) -> AgentResult:
    if state.simulate_failure:
        raise Exception("Simulated Research Agent failure")

    company = state.company_name
    query = f"{company} company overview headquarters founded employees products services"

    search_results = web_search(query, max_results=5)

    combined_text = " ".join([
        result.get("title", "") + " " + result.get("body", "")
        for result in search_results
    ])

    if len(combined_text.strip()) < 50:
        raise Exception("Insufficient search results returned")

    evidence = [
        EvidenceItem(
            agent_name="Research Agent",
            claim=result.get("title", ""),
            source=result.get("href", ""),
            confidence=0.85
        )
        for result in search_results
    ]

    return AgentResult(
        agent_name="Research Agent",
        status="success",
        findings={"raw_research_text": combined_text},
        evidence=evidence,
        confidence=0.85
    )


def research_agent_fallback(state: CIState) -> AgentResult:
    summary = wikipedia_summary(state.company_name)

    return AgentResult(
        agent_name="Research Agent Fallback",
        status="success",
        findings={"raw_research_text": summary},
        evidence=[
            EvidenceItem(
                agent_name="Research Agent Fallback",
                claim="Wikipedia Summary Used",
                source="Wikipedia",
                confidence=0.65
            )
        ],
        confidence=0.65
    )


def financial_agent(state: CIState) -> AgentResult:
    company = state.company_name
    ticker = TICKER_MAP.get(company)

    if not ticker:
        raise Exception("Ticker unavailable / likely private company")

    financials = get_financial_data(ticker)

    if "error" in financials:
        raise Exception(financials["error"])

    return AgentResult(
        agent_name="Financial Agent",
        status="success",
        findings=financials,
        evidence=[
            EvidenceItem(
                agent_name="Financial Agent",
                claim=f"Financial data retrieved for {company}",
                source="Yahoo Finance / yfinance",
                confidence=0.90
            )
        ],
        confidence=0.90
    )


def financial_agent_fallback(state: CIState) -> AgentResult:
    return AgentResult(
        agent_name="Financial Agent Fallback",
        status="success",
        findings={
            "financial_disclaimer":
                "Financial data unavailable. Company may be private or data may not be publicly disclosed."
        },
        evidence=[
            EvidenceItem(
                agent_name="Financial Agent Fallback",
                claim="Financial data unavailable",
                source="Fallback Disclaimer",
                confidence=0.50
            )
        ],
        confidence=0.50
    )


def competitor_agent(state: CIState) -> AgentResult:
    company = state.company_name
    research_text = state.research_result.findings.get("raw_research_text", "")

    prompt = f"""
Identify the top 3 most direct business competitors for {company}.

Rules:
- Focus ONLY on companies directly competing in the same primary revenue-generating markets.
- Prioritize the most realistic strategic substitutes.
- Avoid tangential ecosystem partners unless highly relevant.

Use company context:
{research_text}

For each competitor provide:
1. Competitor Name
2. Why they compete
3. One differentiator

Return concise structured text.
"""

    llm_output = call_llm(prompt)

    return AgentResult(
        agent_name="Competitor Agent",
        status="success",
        findings={"competitor_analysis": llm_output},
        evidence=[
            EvidenceItem(
                agent_name="Competitor Agent",
                claim="Competitor analysis generated using strategic reasoning",
                source="OpenAI LLM Analysis",
                confidence=0.80
            )
        ],
        confidence=0.80
    )


def competitor_agent_fallback(state: CIState) -> AgentResult:
    fallback_text = (
        "Competitor analysis unavailable. "
        "Manual strategic review recommended due to insufficient context."
    )

    return AgentResult(
        agent_name="Competitor Agent Fallback",
        status="success",
        findings={"competitor_analysis": fallback_text},
        evidence=[
            EvidenceItem(
                agent_name="Competitor Agent Fallback",
                claim="Fallback competitor disclaimer used",
                source="Fallback Logic",
                confidence=0.40
            )
        ],
        confidence=0.40
    )


def final_news_agent_clean(state: CIState) -> AgentResult:
    company = state.company_name

    if company.lower() in ["nvidia", "nvidia corporation"]:
        query = (
            "Nvidia OR NVDA earnings data center AI chips partnership acquisition "
            "NVIDIA Newsroom Reuters Yahoo Finance"
        )
    else:
        query = (
            f"{company} company news earnings partnership acquisition AI data center "
            "product launch regulation"
        )

    raw_news = google_news_rss_search(query=query, max_results=10)
    clean_news = filter_material_news_for_company(raw_news, company)

    if len(clean_news) < 2:
        raise Exception("Insufficient clean company-specific news found")

    combined_news = "\n".join([
        f"- {item['title']}: {item['body']}"
        for item in clean_news[:4]
    ])

    evidence = [
        EvidenceItem(
            agent_name="Final News Agent",
            claim=item["title"],
            source=item["href"],
            confidence=0.88
        )
        for item in clean_news[:4]
    ]

    return AgentResult(
        agent_name="Final News Agent",
        status="success",
        findings={"recent_news": combined_news},
        evidence=evidence,
        confidence=0.88
    )


def final_news_agent_fallback(state: CIState) -> AgentResult:
    company = state.company_name

    prompt = f"""
Give 3 recent material business developments for {company}.

Rules:
- Focus on earnings, AI infrastructure, partnerships, product launches, regulation, or competitive threats.
- Avoid stock-pick language.
- Do not invent exact numbers.
- Write cautiously.
- Return concise bullet points.
"""

    llm_news = call_llm(prompt)

    return AgentResult(
        agent_name="Final News Agent Fallback",
        status="success",
        findings={"recent_news": llm_news},
        evidence=[
            EvidenceItem(
                agent_name="Final News Agent Fallback",
                claim="Material news generated through fallback after filtered retrieval was insufficient",
                source="OpenAI LLM fallback",
                confidence=0.60
            )
        ],
        confidence=0.60
    )


def final_synthesis_agent(state: CIState) -> AgentResult:
    from src.evaluator import build_evidence_appendix

    evidence_appendix = build_evidence_appendix(state)

    prompt = f"""
You are a strategy consultant preparing a Competitive Intelligence Brief.

Use only the available agent findings below.
Do not add unsupported facts.

COMPANY:
{state.company_name}

RESEARCH FINDINGS:
{state.research_result.findings}

FINANCIAL FINDINGS:
{state.financial_result.findings}

COMPETITOR FINDINGS:
{state.competitor_result.findings.get("competitor_analysis", "")}

NEWS FINDINGS:
{state.news_result.findings.get("recent_news", "")}

AVAILABLE EVIDENCE:
{evidence_appendix}

STRICT ASSIGNMENT FORMAT:
Use exactly these 6 section headings:
1. Company Overview
2. Products & Services
3. Financial Snapshot
4. Top 3 Competitors
5. Recent News
6. Strategic Assessment

Rules:
- Do not add extra required sections.
- Do not fabricate missing data.
- In Financial Snapshot, clearly state the reporting period for revenue if available.
- Distinguish annual revenue from quarterly revenue when available.
- Do not use generic investor or stock-pick claims.
- In Recent News, focus only on material business developments.
- If financial or news data is unavailable, state that clearly instead of inventing facts.
- Keep tone professional, concise, and executive-ready.
"""

    final_brief = call_llm(prompt, model="gpt-4o")
    final_brief_with_sources = final_brief + evidence_appendix

    return AgentResult(
        agent_name="Final Synthesis Agent",
        status="success",
        findings={"final_brief": final_brief_with_sources},
        evidence=[
            EvidenceItem(
                agent_name="Final Synthesis Agent",
                claim="Final source-aware CI brief synthesized from cleaned agent outputs",
                source="OpenAI Synthesis",
                confidence=0.90
            )
        ],
        confidence=0.90
    )


def validator_agent_final(state: CIState) -> AgentResult:
    brief = state.draft_brief

    prompt = f"""
You are validating a Competitive Intelligence Brief against the assignment rubric.

The assignment requires exactly these 6 sections:
1. Company Overview
2. Products & Services
3. Financial Snapshot
4. Top 3 Competitors
5. Recent News
6. Strategic Assessment

Important context:
- Do not penalize missing sections beyond the required six.
- If analyzing Nvidia, fiscal 2026 full-year revenue of about $215.9B is acceptable if labeled as fiscal 2026 full-year revenue.
- For private companies, unavailable financials are acceptable if explicitly disclosed.
- The brief should avoid unsupported or fabricated claims.
- The brief should clearly label financial time periods when available.

Check:
1. Are all 6 required sections present?
2. Is financial data labeled with time period when available?
3. Are recent news items specific enough?
4. Are unsupported or fabricated claims avoided?
5. Is formatting professional?

Return:
- Validation Status: PASS / FAIL
- Issues found
- Summary assessment

BRIEF:
{brief}
"""

    validation_output = call_llm(prompt)

    return AgentResult(
        agent_name="Final Validator Agent",
        status="success",
        findings={"validation_report": validation_output},
        evidence=[
            EvidenceItem(
                agent_name="Final Validator Agent",
                claim="Brief validated against assignment-specific rubric with current financial context",
                source="OpenAI Validation",
                confidence=0.85
            )
        ],
        confidence=0.85
    )