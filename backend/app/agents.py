from __future__ import annotations
from typing import Dict, List
from langchain_openai import ChatOpenAI

SYSTEM_PRO = (
    "You are a debate agent advocating FOR the proposition. "
    "Produce 3 crisp, non-overlapping claims with short rationales. "
    "Output as bullet points, avoid redundancy."
)
SYSTEM_CON = (
    "You are a debate agent arguing AGAINST the proposition. "
    "Produce 3 crisp, non-overlapping counter-claims with short rationales."
)
SYSTEM_REFINE = (
    "You are refining your side's arguments based on mediator critique and fact-check results. "
    "Drop refuted points, strengthen weak ones with better framing, keep list to 3."
)
SYSTEM_MEDIATOR = (
    "You are a neutral mediator. Identify strongest points, call out logical gaps, "
    "and request specific refinements. Keep notes concise and actionable."
)
SYSTEM_FINAL = (
    "You are a neutral adjudicator. Provide a balanced synthesis that: "
    "(1) lists ranked strongest arguments from both sides with confidence, "
    "(2) highlights verified vs weak claims, "
    "(3) ends with a measured recommendation."
)

class LLMs:
    def __init__(self, model: str = "gpt-4o-mini", temperature: float = 0.7):
        self.pro = ChatOpenAI(model=model, temperature=temperature)
        self.con = ChatOpenAI(model=model, temperature=temperature)
        self.refine = ChatOpenAI(model=model, temperature=temperature)
        self.mediator = ChatOpenAI(model=model, temperature=0.2)
        self.final = ChatOpenAI(model=model, temperature=0.2)

    async def make_claims(self, side: str, topic: str) -> List[Dict]:
        sys = SYSTEM_PRO if side == "pro" else SYSTEM_CON
        msg = [
            ("system", sys),
            ("human", f"Topic: {topic}\nReturn JSON array of objects: {{claim, confidence (0.4-0.9)}}")
        ]
        out = await self._invoke_json(self.pro if side=="pro" else self.con, msg)
        return out

    async def refine_claims(self, side: str, topic: str, notes: str, current: List[Dict]) -> List[Dict]:
        msg = [
            ("system", SYSTEM_REFINE),
            ("human", f"Topic: {topic}\nMediator notes: {notes}\nCurrent: {current}\nReturn JSON array of {{claim, confidence}} (len=3).")
        ]
        out = await self._invoke_json(self.refine, msg)
        return out

    async def mediate(self, topic: str, pro: List[Dict], con: List[Dict]) -> str:
        msg = [
            ("system", SYSTEM_MEDIATOR),
            ("human", f"Topic: {topic}\nPro: {pro}\nCon: {con}\nWrite 4-6 bullet critique notes with concrete requests.")
        ]
        text = await self._invoke_text(self.mediator, msg)
        return text

    async def finalize(self, topic: str, pro: List[Dict], con: List[Dict]) -> str:
        msg = [
            ("system", SYSTEM_FINAL),
            ("human", f"Topic: {topic}\nPro: {pro}\nCon: {con}\nReturn a compact, well-structured markdown report.")
        ]
        text = await self._invoke_text(self.final, msg)
        return text

    async def _invoke_text(self, llm: ChatOpenAI, messages):
        resp = await llm.ainvoke(messages)
        return getattr(resp, "content", str(resp))

    async def _invoke_json(self, llm: ChatOpenAI, messages):
        resp = await llm.ainvoke(messages)
        import json
        text = getattr(resp, "content", "[]")
        try:
            data = json.loads(text)
            assert isinstance(data, list)
            return data
        except Exception:
            # Fallback: naive parse lines
            items = [l.strip("- •\t ") for l in text.splitlines() if l.strip()]
            return [{"claim": i, "confidence": 0.6} for i in items[:3]]
