import os
from typing import Dict, List
from urllib.parse import quote
import xml.etree.ElementTree as ET

import requests
import wikipedia
import yfinance as yf
from bs4 import BeautifulSoup
from duckduckgo_search import DDGS
from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


TICKER_MAP = {
    "Nvidia": "NVDA",
    "NVIDIA": "NVDA",
    "Tesla": "TSLA",
    "Salesforce": "CRM",
    "Snowflake": "SNOW",
    "Databricks": None,
    "Stripe": None
}


def call_llm(prompt: str, model: str = "gpt-4o-mini") -> str:
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a strategic business analyst."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.2
    )

    return response.choices[0].message.content


def web_search(query: str, max_results: int = 5) -> List[Dict]:
    try:
        search_query = f"{query} -reddit -quora -pinterest"

        with DDGS() as ddgs:
            results = list(ddgs.text(search_query, max_results=max_results * 2))

        cleaned_results = []

        for result in results:
            url = result.get("href", "").lower()

            if any(bad in url for bad in ["reddit", "quora", "pinterest"]):
                continue

            cleaned_results.append(result)

        return cleaned_results[:max_results]

    except Exception:
        return []


def wikipedia_summary(company_name: str) -> str:
    try:
        if company_name.lower() in ["nvidia", "nvidia corporation"]:
            page_title = "Nvidia"
        else:
            search_results = wikipedia.search(company_name)

            if not search_results:
                return "Wikipedia lookup returned no results."

            page_title = search_results[0]

        page = wikipedia.page(page_title, auto_suggest=False)
        return wikipedia.summary(page.title, sentences=4, auto_suggest=False)

    except Exception as e:
        return f"Wikipedia lookup failed: {str(e)}"


def get_financial_data(ticker: str) -> Dict:
    try:
        stock = yf.Ticker(ticker)
        info = stock.info

        return {
            "company": info.get("longName"),
            "revenue": info.get("totalRevenue"),
            "market_cap": info.get("marketCap"),
            "gross_margins": info.get("grossMargins"),
            "operating_margins": info.get("operatingMargins"),
            "profit_margins": info.get("profitMargins"),
            "current_price": info.get("currentPrice")
        }

    except Exception as e:
        return {"error": str(e)}


def clean_html(text: str) -> str:
    return BeautifulSoup(text, "html.parser").get_text(" ", strip=True)


def google_news_rss_search(query: str, max_results: int = 5) -> List[Dict]:
    try:
        encoded_query = quote(query)

        url = (
            f"https://news.google.com/rss/search?"
            f"q={encoded_query}&hl=en-US&gl=US&ceid=US:en"
        )

        response = requests.get(url, timeout=10)
        response.raise_for_status()

        root = ET.fromstring(response.content)
        items = root.findall(".//item")

        results = []

        for item in items[:max_results]:
            title = item.findtext("title", default="")
            link = item.findtext("link", default="")
            pub_date = item.findtext("pubDate", default="")
            description_raw = item.findtext("description", default="")
            description = clean_html(description_raw)

            if title:
                results.append({
                    "title": title,
                    "body": f"{description} Published: {pub_date}",
                    "href": link
                })

        return results

    except Exception:
        return []


def format_large_number(value):
    if value is None:
        return "Unavailable"

    try:
        value = float(value)

        if value >= 1_000_000_000:
            return f"${value / 1_000_000_000:.2f} Billion"

        if value >= 1_000_000:
            return f"${value / 1_000_000:.2f} Million"

        return f"${value:,.2f}"

    except Exception:
        return str(value)


def format_percentage(value):
    if value is None:
        return "Unavailable"

    try:
        return f"{float(value) * 100:.2f}%"

    except Exception:
        return str(value)


def preprocess_financials(financials: Dict, company_name: str = "") -> Dict:
    result = {
        "company": financials.get("company", "Unavailable"),
        "revenue": format_large_number(financials.get("revenue")),
        "gross_margins": format_percentage(financials.get("gross_margins")),
        "operating_margins": format_percentage(financials.get("operating_margins")),
        "profit_margins": format_percentage(financials.get("profit_margins")),
        "current_price": format_large_number(financials.get("current_price")),
        "financial_note": (
            "Financial values were retrieved from yfinance/Yahoo Finance and should be treated "
            "as tool-retrieved market data, not manually audited financial statements."
        )
    }

    if company_name.lower() in ["nvidia", "nvidia corporation"]:
        result.update({
            "revenue_period": "Fiscal year 2026 full-year revenue",
            "revenue_context": (
                "NVIDIA reported fiscal 2026 full-year revenue of approximately $215.9 billion, "
                "up 65% year over year, according to NVIDIA Investor Relations."
            ),
            "q4_context": (
                "NVIDIA also reported Q4 fiscal 2026 revenue of approximately $68.1 billion."
            ),
            "source_note": "Primary source context: NVIDIA Investor Relations financial results page."
        })

    return result


def filter_material_news_for_company(news_items: List[Dict], company_name: str) -> List[Dict]:
    banned_keywords = [
        "best stocks",
        "stocks to buy",
        "buy signal",
        "top stocks",
        "invest in",
        "motley fool",
        "24/7 wall st",
        "tradingview",
        "stock is up",
        "rally"
    ]

    company_terms = [company_name.lower()]

    if company_name.lower() in ["nvidia", "nvidia corporation"]:
        company_terms.extend(["nvidia", "nvda"])

    filtered = []

    for item in news_items:
        title = item.get("title", "").lower()
        body = item.get("body", "").lower()
        combined = title + " " + body

        if not any(term in combined for term in company_terms):
            continue

        if any(keyword in combined for keyword in banned_keywords):
            continue

        filtered.append(item)

    return filtered