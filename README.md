# Multi-Agent Competitive Intelligence System

A modular Supervisor-Worker multi-agent system that generates structured Competitive Intelligence Briefs for a target company using specialized AI agents, retry/fallback logic, evidence grounding, and validation checks.

Built for the MSBA AI Agents Assignment.

---

## Project Overview

This project implements an advanced multi-agent Competitive Intelligence pipeline that accepts a company name and produces a structured six-section Competitive Intelligence Brief.

The system decomposes the task across specialized worker agents coordinated by a centralized Supervisor / Orchestrator using a Shared State Object.

### Final Brief Sections Generated

1. Company Overview  
2. Products & Services  
3. Financial Snapshot  
4. Top 3 Competitors  
5. Recent News  
6. Strategic Assessment  

---

## Core Architectural Features

- Supervisor-Worker Multi-Agent Topology  
- Shared State Object as Single Source of Truth  
- Specialized Role-Based Worker Agents  
- Retry with Exponential Backoff  
- Agent-Specific Fallback Strategies  
- Evidence Table / Confidence Tracking  
- Validator Agent for Quality Assurance  
- Public vs Private Company Stress Testing  
- Exported Logs and Evaluation Artifacts  

---

## Repository Structure

```text
project_root/
│
├── main.py
├── notebook.ipynb
│
├── src/
│   ├── pipeline.py
│   ├── agents.py
│   ├── logger.py
│   ├── schemas.py
│   ├── tools.py
│   └── evaluator.py
│
├── outputs/
│   ├── nvidia_final_brief.md
│   ├── databricks_final_brief.md
│   ├── validation_reports/
│   ├── run_logs.txt
│   └── evaluation_scorecard.csv
│
├── diagrams/
│   ├── architecture_diagram.png
│   ├── execution_flow_diagram.png
│   └── failure_handling_diagram.png
│
├── AI_Agents_CI_Final_Report.pdf
├── requirements.txt
└── README.md
```

---

## Installation

Install all required libraries using:

```bash
pip install -r requirements.txt
```

`requirements.txt` includes dependencies used across:

- Production pipeline execution  
- Notebook experimentation / prototyping  
- Visualization / analysis utilities  
- Notebook runtime support  
- Report-generation workflow  

This broader dependency set is included intentionally to ensure full reproducibility of the complete project environment.

---

### Environment Variables

Create a `.env` file in the project root containing:

```env
OPENAI_API_KEY=your_api_key_here
```

This key is required for all LLM-powered agent calls during pipeline execution.

---

## Technical Report and Diagrams

### Technical Report

The repository includes:

```text
AI_Agents_CI_Final_Report.pdf
```

The report contains:

- Design Decisions  
- Failure Handling Strategy  
- Results / Benchmark Discussion  
- Evaluation Reflection  

---

### Report Length Note

The written analysis portion of the report follows the requested 1–2 page format.

The final PDF exceeds this length intentionally because:

- Three full-size architecture / execution diagrams are embedded for readability  
- Full-page visuals were included to improve clarity of system design and presentation quality  

---

## Diagram Availability

All diagrams are available in two locations:

### Embedded in Technical Report PDF
For inline architectural explanation and walkthrough.

### Standalone PNGs in `/diagrams`

- `architecture_diagram.png`
- `execution_flow_diagram.png`
- `failure_handling_diagram.png`

---

## Jupyter Notebook Walkthrough (`notebook.ipynb`)

The repository includes a full development notebook:

```text
notebook.ipynb
```

This notebook serves as the complete end-to-end project walkthrough and documents the full development lifecycle of the system.

---

### Purpose of the Notebook

The notebook was intentionally included to provide transparent visibility into:

- How the multi-agent system was built incrementally from scratch  
- Step-by-step implementation of each architectural component  
- Intermediate experimentation before modular refactoring  
- Prompt engineering and prompt refinement process  
- Failed approaches / debugging attempts / design pivots  
- Validation iterations and quality improvements  
- Why specific architectural decisions were made  
- Evolution from prototype logic to final productionized pipeline  

---

### What to Expect in the Notebook

Readers can trace the entire engineering journey, including:

- Initial state / schema design  
- Agent construction block-by-block  
- Retry / fallback implementation  
- Evidence table creation  
- Validator design and calibration  
- Financial formatting improvements  
- News filtering redesign  
- Benchmark / stress-test experimentation  
- Final evaluation outputs  

---

### Relationship to `.py` Files

The notebook reflects the iterative development and experimentation process.

Once the architecture stabilized, the final system was refactored into modular production-ready `.py` files under `/src` for cleaner execution, maintainability, and reproducibility.

Together:

- **`notebook.ipynb`** shows *how the system was developed and improved*  
- **`src/*.py` + `main.py`** provide the final runnable implementation  

---

## Modular Python Implementation (`src/`)

The `/src` directory contains the final refactored productionized system.

These `.py` files represent the modular implementation of the completed architecture.

---

### Module Breakdown

#### `pipeline.py`
Implements the Supervisor / Orchestrator.

Responsible for:

- Initializing Shared State  
- Coordinating Worker Agents  
- Managing Execution Flow  
- Running Retry / Fallback Wrappers  
- Triggering Synthesis and Validation  
- Returning Final Pipeline Output  

---

#### `agents.py`
Contains all specialized worker agent implementations.

Includes:

- Research Agent  
- Financial Agent  
- Competitor Agent  
- News Agent  
- Synthesis Agent  
- Validator Agent  

---

#### `logger.py`
Implements retry wrapper and logging utilities.

Responsible for:

- Retry Execution Logic  
- Fallback Triggering  
- Runtime Logging  
- Agent Timing / Traceability  

---

#### `schemas.py`
Defines shared schemas and state contracts.

Includes:

- Shared CIState Object  
- AgentResult Schema  
- EvidenceItem Schema  

---

#### `tools.py`
Contains helper functions and retrieval/tool integrations.

Includes:

- LLM Calls  
- Web Search  
- Financial Retrieval  
- Google News RSS Retrieval  
- Financial Formatting / Preprocessing  
- Filtering Utilities  

---

#### `evaluator.py`
Implements evaluation and scoring utilities.

Responsible for:

- Evidence Table Rebuild  
- Evaluation Scorecard Construction  
- Confidence Aggregation  
- Validation Parsing  
- Retry / Fallback Counting  

---

## Running the Full Pipeline

### Primary Entry Point

```bash
python main.py
```

---

## What Happens When `main.py` Runs

The script automatically:

### 1. Executes Public-Company Benchmark

Runs pipeline for:

```text
Nvidia
```

Used to validate performance on rich structured public data.

---

### 2. Executes Private-Company Stress Test

Runs pipeline for:

```text
Databricks
```

Used to validate sparse-data handling and fallback robustness.

---

### 3. Saves All Generated Artifacts

Exports outputs to:

```text
/outputs
```

---

### 4. Prompts for Interactive Additional Analysis

After benchmark runs, user is prompted:

```text
Would you like to analyze another company? (Y/N)
```

If yes:

```text
Enter Company Name:
```

The pipeline then executes on the provided company.

---

## Output Artifacts

All generated artifacts are saved under:

```text
/outputs
```

Includes:

- Competitive Intelligence Briefs (`.md`)
- Validation Reports (`.txt`)
- Evaluation Scorecard (`.csv`)
- Evidence Tables (`.csv`)
- Pipeline Logs (`.txt`)

These outputs represent raw system-generated artifacts and were not manually edited or embellished post-generation.

---

## Testing Methodology

The system was benchmarked using two deliberate test cases:

---

### Nvidia
Public-company benchmark.

Purpose:

- Validate performance on structured financial/public data  
- Test end-to-end success path  

---

### Databricks
Private-company stress test.

Purpose:

- Test sparse-data robustness  
- Trigger fallback logic  
- Validate graceful degradation behavior  

---

## Known Limitations

- Performance degrades for private companies with sparse public disclosures  
- Financial Agent depends on public ticker / market data availability  
- News retrieval quality depends on external source quality  
- Sequential execution introduces higher latency than parallel architecture  

---

## Future Improvements

- Parallel Worker Execution  
- Validator-Driven Self-Repair Loop  
- Citation Quality Scoring  
- Human Review Checkpoints for Low-Confidence Outputs  
- Enterprise RAG / Vector DB Integration  
- More Robust Private-Company Financial Estimation  

---

## Author

Nikhil Kumar  
UT Austin MSBA  
Leveraging LLM - Spring 2026