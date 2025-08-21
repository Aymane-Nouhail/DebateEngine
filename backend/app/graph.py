from __future__ import annotations
from typing import TypedDict, List, Dict, Callable, Optional, Any
from langgraph.graph import StateGraph, END
from .agents import (
    LLMs,
    SYSTEM_PRO,
    SYSTEM_CON,
    SYSTEM_REFINE,
    SYSTEM_MEDIATOR,
    SYSTEM_FINAL,
)
from .utils.fact_check import FactChecker
from langchain_openai import ChatOpenAI
import json
from contextvars import ContextVar

# Context variable to inject event callback into node executions invoked by LangGraph
EVENT_CB: ContextVar[Optional[Callable]] = ContextVar("EVENT_CB", default=None)

class DebateState(TypedDict):
    topic: str
    round: int
    pro_arguments: List[Dict]
    con_arguments: List[Dict]
    mediator_notes: List[str]
    summary: str | None

# --- Node helpers ---
async def emit(event_cb: Optional[Callable], node: str, event: str, payload=None):
    if event_cb is None:
        event_cb = EVENT_CB.get()
    if event_cb:
        await event_cb({"node": node, "event": event, "payload": payload})

# --- Nodes ---
async def pro_node(state: DebateState, llms: LLMs, *, event_cb: Optional[Callable]=None) -> DebateState:
    """Generate (or refine) pro side claims with token streaming."""
    await emit(event_cb, "ProAgent", "start", {"round": state["round"]})
    round_one = state["round"] == 1
    llm: ChatOpenAI = llms.pro if round_one else llms.refine
    if round_one:
        messages: List[tuple[str, str]] = [
            ("system", SYSTEM_PRO),
            ("human", f"Topic: {state['topic']}\nReturn JSON array of objects: { '{claim, confidence (0.4-0.9)}' }"),
        ]
    else:
        messages = [
            ("system", SYSTEM_REFINE),
            ("human", f"Topic: {state['topic']}\nMediator notes: {'\\n'.join(state['mediator_notes'])}\nCurrent: {state['pro_arguments']}\nReturn JSON array of { '{claim, confidence}' } (len=3)."),
        ]
    buffer: str = ""
    async for chunk in llm.astream(messages):  # type: ignore[attr-defined]
        delta = getattr(chunk, "content", None) or ""
        if delta:
            buffer += delta
            await emit(event_cb, "ProAgent", "token", {"delta": delta})
    # Parse JSON list of claims
    claims: List[Dict[str, Any]] = []
    try:
        parsed = json.loads(buffer)
        if isinstance(parsed, list):
            claims = parsed
    except Exception:
        pass
    if not claims:  # fallback naive parse
        lines = [l.strip("- •\t ") for l in buffer.splitlines() if l.strip()]
        claims = [{"claim": l, "confidence": 0.6} for l in lines[:3]]
    state["pro_arguments"] = claims
    await emit(event_cb, "ProAgent", "end", {"claims": claims})
    return state

async def con_node(state: DebateState, llms: LLMs, *, event_cb: Optional[Callable]=None) -> DebateState:
    """Generate (or refine) con side claims with token streaming."""
    await emit(event_cb, "ConAgent", "start", {"round": state["round"]})
    round_one = state["round"] == 1
    llm: ChatOpenAI = llms.con if round_one else llms.refine
    if round_one:
        messages: List[tuple[str, str]] = [
            ("system", SYSTEM_CON),
            ("human", f"Topic: {state['topic']}\nReturn JSON array of objects: { '{claim, confidence (0.4-0.9)}' }"),
        ]
    else:
        messages = [
            ("system", SYSTEM_REFINE),
            ("human", f"Topic: {state['topic']}\nMediator notes: {'\\n'.join(state['mediator_notes'])}\nCurrent: {state['con_arguments']}\nReturn JSON array of { '{claim, confidence}' } (len=3)."),
        ]
    buffer: str = ""
    async for chunk in llm.astream(messages):  # type: ignore[attr-defined]
        delta = getattr(chunk, "content", None) or ""
        if delta:
            buffer += delta
            await emit(event_cb, "ConAgent", "token", {"delta": delta})
    # Parse JSON
    claims: List[Dict[str, Any]] = []
    try:
        parsed = json.loads(buffer)
        if isinstance(parsed, list):
            claims = parsed
    except Exception:
        pass
    if not claims:
        lines = [l.strip("- •\t ") for l in buffer.splitlines() if l.strip()]
        claims = [{"claim": l, "confidence": 0.6} for l in lines[:3]]
    state["con_arguments"] = claims
    await emit(event_cb, "ConAgent", "end", {"claims": claims})
    return state

async def factcheck_node(state: DebateState, checker: FactChecker, side: str, *, event_cb=None) -> DebateState:
    node = f"FactCheck:{side}"
    await emit(event_cb, node, "start")
    updated = []
    for item in (state["pro_arguments"] if side=="pro" else state["con_arguments"]):
        status, evidence = checker.check_claim(item["claim"])
        updated.append({**item, "status": status, "evidence": evidence})
    if side=="pro":
        state["pro_arguments"] = updated
    else:
        state["con_arguments"] = updated
    await emit(event_cb, node, "end", {"results": updated})
    return state

async def mediator_node(state: DebateState, llms: LLMs, *, event_cb: Optional[Callable]=None) -> DebateState:
    """Mediator critique with token streaming."""
    await emit(event_cb, "Mediator", "start")
    llm: ChatOpenAI = llms.mediator
    messages: List[tuple[str, str]] = [
        ("system", SYSTEM_MEDIATOR),
        ("human", f"Topic: {state['topic']}\nPro: {state['pro_arguments']}\nCon: {state['con_arguments']}\nWrite 4-6 bullet critique notes with concrete requests."),
    ]
    buffer: str = ""
    async for chunk in llm.astream(messages):  # type: ignore[attr-defined]
        delta = getattr(chunk, "content", None) or ""
        if delta:
            buffer += delta
            await emit(event_cb, "Mediator", "token", {"delta": delta})
    notes = [line.strip("- • ") for line in buffer.splitlines() if line.strip()]
    state["mediator_notes"] = notes
    await emit(event_cb, "Mediator", "end", {"notes": notes})
    return state

async def finalize_node(state: DebateState, llms: LLMs, *, event_cb: Optional[Callable]=None) -> DebateState:
    """Final synthesis with token streaming."""
    await emit(event_cb, "Final", "start")
    llm: ChatOpenAI = llms.final
    messages: List[tuple[str, str]] = [
        ("system", SYSTEM_FINAL),
        ("human", f"Topic: {state['topic']}\nPro: {state['pro_arguments']}\nCon: {state['con_arguments']}\nReturn a compact, well-structured markdown report."),
    ]
    buffer: str = ""
    async for chunk in llm.astream(messages):  # type: ignore[attr-defined]
        delta = getattr(chunk, "content", None) or ""
        if delta:
            buffer += delta
            await emit(event_cb, "Final", "token", {"delta": delta})
    state["summary"] = buffer
    await emit(event_cb, "Final", "end", {"summary": buffer})
    return state

# --- Graph factory with streaming callback injection ---

def build_graph(llms: LLMs, checker: FactChecker):
    g = StateGraph(DebateState)

    # --- Auxiliary nodes for true graph orchestration ---
    async def start_node(state: DebateState):  # emits start event (optional)
        await emit(None, "Start", "start")
        await emit(None, "Start", "end")
        return state

    async def inc_round_node(state: DebateState):
        state["round"] += 1
        await emit(None, "IncRound", "start", {"round": state["round"]})
        await emit(None, "IncRound", "end", {"round": state["round"]})
        return state

    # Register nodes (wrapping existing streaming nodes)
    g.add_node("Start", start_node)
    g.add_node("Pro", lambda s: pro_node(s, llms))
    g.add_node("Con", lambda s: con_node(s, llms))
    g.add_node("FactPro", lambda s: factcheck_node(s, checker, "pro"))
    g.add_node("FactCon", lambda s: factcheck_node(s, checker, "con"))
    g.add_node("Mediate", lambda s: mediator_node(s, llms))
    g.add_node("IncRound", inc_round_node)
    g.add_node("Finalize", lambda s: finalize_node(s, llms))

    # Entry point -> parallel fan-out (Start -> Pro & Con)
    g.set_entry_point("Start")
    g.add_edge("Start", "Pro")
    g.add_edge("Start", "Con")

    # First round (and subsequent rounds) pipelines converge at Mediate
    g.add_edge("Pro", "FactPro")
    g.add_edge("Con", "FactCon")
    g.add_edge("FactPro", "Mediate")
    g.add_edge("FactCon", "Mediate")

    # Refinement decision logic (max 2 rounds total)
    def needs_refinement(state: DebateState):
        if state["round"] >= 2:
            return False
        return any(x.get("status") in {"weak", "refuted", "unverified"} for x in state["pro_arguments"] + state["con_arguments"])

    g.add_conditional_edges(
        "Mediate",
        lambda s: "Refine" if needs_refinement(s) else "Done",
        {
            "Refine": "IncRound",
            "Done": "Finalize",
        },
    )

    # After incrementing round, re-run both sides in parallel
    g.add_edge("IncRound", "Pro")
    g.add_edge("IncRound", "Con")

    g.add_edge("Finalize", END)

    app = g.compile()

    async def run(initial: DebateState, event_cb):
        token = EVENT_CB.set(event_cb)
        try:
            # ainvoke returns final state after full graph execution
            final_state: DebateState = await app.ainvoke(initial)
            return final_state
        finally:
            EVENT_CB.reset(token)

    return run
