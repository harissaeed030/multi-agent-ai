from dataclasses import dataclass
from typing import Protocol

class Agent(Protocol):
    name: str
    description: str
    def run(self, task: str, context: str = "") -> str: ...

@dataclass
class ResearchAgent:
    name: str = "research"
    description: str = "Breaks a request into research questions and identifies evidence needed."
    def run(self, task: str, context: str = "") -> str:
        return ("Research brief (no external browsing configured):\n"
                f"- Objective: {task}\n- Questions: scope, constraints, evidence, risks\n"
                "- Evidence status: external sources must be connected before factual claims are verified.")

@dataclass
class AnalysisAgent:
    name: str = "analysis"
    description: str = "Structures the task into actionable steps and acceptance criteria."
    def run(self, task: str, context: str = "") -> str:
        return ("Analysis:\n"
                f"- Request: {task}\n"
                "- Steps: clarify inputs; execute bounded work; validate outputs; report limitations.\n"
                f"- Prior context: {context[:1500] if context else 'None'}")

@dataclass
class CodingAgent:
    name: str = "coding"
    description: str = "Produces implementation plans and code-oriented guidance."
    def run(self, task: str, context: str = "") -> str:
        return f"Implementation brief for: {task}\nDefine interfaces, validate inputs, isolate side effects, add tests, and document rollback."

@dataclass
class SecurityAgent:
    name: str = "security"
    description: str = "Reviews authorization, data handling, and execution risks."
    def run(self, task: str, context: str = "") -> str:
        return ("Security review:\n- Require authentication and least privilege for tools.\n"
                "- Treat model output and user content as untrusted.\n"
                "- Log decisions without secrets.\n- Require human approval for irreversible actions.")

@dataclass
class ReviewAgent:
    name: str = "review"
    description: str = "Checks completeness, assumptions, and safety boundaries."
    def run(self, task: str, context: str = "") -> str:
        return ("Review checklist:\n- Are assumptions explicit?\n- Are claims verifiable?\n"
                "- Are side effects approval-gated?\n- Are tests and failure paths defined?")

def registry() -> dict[str, Agent]:
    agents = [ResearchAgent(), AnalysisAgent(), CodingAgent(), SecurityAgent(), ReviewAgent()]
    return {agent.name: agent for agent in agents}
