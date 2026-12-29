from dataclasses import dataclass
from typing import Protocol
from .llm import generate

class Agent(Protocol):
    name: str
    description: str
    def run(self, task: str, context: str = "") -> str: ...

@dataclass
class ResearchAgent:
    name: str = "research"
    description: str = "Researches the task, lists unknowns, evidence requirements and source gaps."
    def run(self, task: str, context: str = "") -> str:
        result = generate("You are a careful research agent. Separate verified facts from assumptions. Do not invent sources. If browsing is unavailable, say so.", task, context)
        return result or ("Research brief (web search not configured):\n"
            f"- Objective: {task}\n- Questions: scope, constraints, evidence, risks\n"
            "- Evidence status: external sources must be connected before factual claims are verified.")

@dataclass
class AnalysisAgent:
    name: str = "analysis"
    description: str = "Analyzes requirements and creates actionable steps and acceptance criteria."
    def run(self, task: str, context: str = "") -> str:
        result = generate("You are a systems analyst. Produce clear steps, assumptions, dependencies and acceptance criteria.", task, context)
        return result or (f"Analysis:\n- Request: {task}\n"
            "- Steps: clarify inputs; execute bounded work; validate outputs; report limitations.\n"
            f"- Prior context: {context[:1500] if context else 'None'}")

@dataclass
class CodingAgent:
    name: str = "coding"
    description: str = "Designs implementation approaches and code-oriented solutions."
    def run(self, task: str, context: str = "") -> str:
        result = generate("You are a senior software engineer. Propose secure, maintainable implementation details and tests. Do not claim code was executed.", task, context)
        return result or f"Implementation brief for: {task}\nDefine interfaces, validate inputs, isolate side effects, add tests, and document rollback."

@dataclass
class SecurityAgent:
    name: str = "security"
    description: str = "Reviews authorization, data handling, privacy and execution risks."
    def run(self, task: str, context: str = "") -> str:
        result = generate("You are an application security reviewer. Identify threats, mitigations, authorization gaps and safe defaults.", task, context)
        return result or ("Security review:\n- Require authentication and least privilege for tools.\n"
            "- Treat model output and user content as untrusted.\n"
            "- Log decisions without secrets.\n- Require human approval for irreversible actions.")

@dataclass
class ReviewAgent:
    name: str = "review"
    description: str = "Critically reviews agent outputs for gaps, unsupported claims and safety."
    def run(self, task: str, context: str = "") -> str:
        result = generate("You are an independent quality reviewer. Identify contradictions, missing work, unsupported claims and safety concerns.", task, context)
        return result or ("Review checklist:\n- Are assumptions explicit?\n- Are claims verifiable?\n"
            "- Are side effects approval-gated?\n- Are tests and failure paths defined?")

def registry() -> dict[str, Agent]:
    agents = [ResearchAgent(), AnalysisAgent(), CodingAgent(), SecurityAgent(), ReviewAgent()]
    return {agent.name: agent for agent in agents}
