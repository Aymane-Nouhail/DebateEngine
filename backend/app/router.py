from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
import asyncio, json, uuid
from typing import Dict, Any, AsyncGenerator
from .schemas import DebateRequest, DebateStartResponse
from .config import get_settings
from .agents import LLMs
from .utils.fact_check import FactChecker
from .graph import build_graph

router = APIRouter()

# In-memory session store (swap for Redis in prod)
sessions: Dict[str, Dict[str, Any]] = {}

@router.post("/debate", response_model=DebateStartResponse)
async def start_debate(req: DebateRequest, settings=Depends(get_settings)):
    session_id = str(uuid.uuid4())
    llms = LLMs(temperature=req.temperature)
    checker = FactChecker(top_k=req.fact_check_top_k)
    runner = build_graph(llms, checker)

    queue: asyncio.Queue = asyncio.Queue()

    async def event_cb(evt):
        await queue.put(evt)

    initial = {
        "topic": req.topic,
        "round": 1,
        "pro_arguments": [],
        "con_arguments": [],
        "mediator_notes": [],
        "summary": None,
    }

    async def task():
        try:
            final_state = await runner(initial, event_cb)
            await queue.put({"node": "SYSTEM", "event": "end", "payload": {"final": final_state}})
        except Exception as e:
            await queue.put({"node": "SYSTEM", "event": "error", "payload": {"message": str(e)}})
        finally:
            await queue.put(None)  # sentinel

    sessions[session_id] = {"queue": queue, "task": asyncio.create_task(task())}
    return DebateStartResponse(session_id=session_id)

@router.get("/stream/{session_id}")
async def stream(session_id: str):
    if session_id not in sessions:
        raise HTTPException(404, "Unknown session")
    queue: asyncio.Queue = sessions[session_id]["queue"]

    async def event_generator() -> AsyncGenerator[bytes, None]:
        # Server-Sent Events format
        while True:
            evt = await queue.get()
            if evt is None:
                break
            data = json.dumps(evt, ensure_ascii=False)
            yield f"event: message\n".encode()
            yield f"data: {data}\n\n".encode()
        yield b"event: close\ndata: done\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")
