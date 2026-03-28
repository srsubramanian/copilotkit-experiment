"""CopilotKit Python backend using FastAPI + AG-UI protocol."""

import os
import warnings

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from copilotkit import LangGraphAGUIAgent
from ag_ui.core.types import RunAgentInput
from ag_ui.encoder import EventEncoder
from dotenv import load_dotenv
import uvicorn

from agent import graph

load_dotenv()

app = FastAPI(title="CopilotKit Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

agent = LangGraphAGUIAgent(
    name="chat_agent",
    description="A helpful chat assistant",
    graph=graph,
)


@app.post("/copilotkit")
async def copilotkit_endpoint(request: Request):
    """Handle CopilotKit requests.

    The frontend sends an envelope: {method, params, body}.
    We unwrap it and delegate to the AG-UI agent.
    """
    envelope = await request.json()
    method = envelope.get("method", "")

    # Info request — return agent metadata (agents must be an object keyed by ID)
    if method == "info":
        return JSONResponse({
            "agents": {
                agent.name: {
                    "description": agent.description,
                },
            },
        })

    # Agent run/connect — unwrap body and run the agent
    if method in ("agent/run", "agent/connect"):
        body = envelope.get("body", {})
        input_data = RunAgentInput(**body)

        accept_header = request.headers.get("accept", "")
        encoder = EventEncoder(accept=accept_header)

        async def event_generator():
            async for event in agent.run(input_data):
                yield encoder.encode(event)

        return StreamingResponse(
            event_generator(),
            media_type=encoder.get_content_type(),
        )

    return JSONResponse({"error": f"Unknown method: {method}"}, status_code=400)


@app.get("/health")
async def health():
    return {"status": "ok"}


warnings.filterwarnings("ignore", category=UserWarning, module="pydantic")

if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
