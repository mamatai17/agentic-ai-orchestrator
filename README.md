Agentic AI Workflow Orchestrator

A production-style LangChain-based agentic AI service that dynamically orchestrates
SQL analytics and vector-based document retrieval to answer analytical questions with
grounded citations.

This project demonstrates real-world agent reliability patterns including schema grounding,
tool guardrails, observability, and regression testing.

Features

LangChain tool-calling agent

	The LLM dynamically decides which tools to invoke

	No hard-coded routing logic

SQL analytics

	SQLite-backed analytics with schema grounding

	Guardrails prevent hallucinated tables or columns

Vector document retrieval

	FAISS-based semantic search over internal markdown documents

Grounded answers

	Human-readable citations in responses

	Machine-readable sources returned in API output

Observability

	Trace IDs per request

	Tool-level execution traces

Reliability

	Stable output schemas

	SQL and tool guardrails

Testing

	Golden regression test suite using pytest

Deployment

	Dockerized FastAPI microservice

Architecture Overview

Client Query

↓

LangChain Agent

↓

Tool Calls (as needed)

	SQL Analytics (SQLite)

	Document Retrieval (FAISS)

	Safe Python Evaluation

↓

Structured API Response

	Final Answer

	Sources (citations)

	Tool Trace + Trace ID

Example Query

Which segment churned most and why? cite docs

Example behavior:

	Agent queries SQLite to identify churned segments

	Agent retrieves supporting documents using FAISS

	Final answer includes citations and tool trace

Local Setup (Windows PowerShell)

Create and activate virtual environment:

python -m venv .venv
..venv\Scripts\Activate.ps1

Install dependencies:

pip install fastapi uvicorn langchain langchain-openai faiss-cpu pandas numpy pytest

Set OpenAI API key:

$env:OPENAI_API_KEY="YOUR_API_KEY"

Run the service:

uvicorn src.server:app --reload

Open API docs in browser:

http://127.0.0.1:8000/docs

Run Tests

pytest -q

The test suite includes golden regression tests to ensure:

	Agent grounding does not regress

	Tool usage remains stable across prompt changes

Docker

Build image:

docker build -t agentic-ai-orchestrator .

Run container:

docker run -p 8000:8000 agentic-ai-orchestrator

Key Engineering Takeaways

	LLM agents require schema grounding to avoid hallucinations

	Tool guardrails are essential for reliable agent behavior

	Tool traces and citations make responses auditable

	Regression tests are critical for agent stability

	LangChain agents must be constrained to operate safely in production

License

MIT License
