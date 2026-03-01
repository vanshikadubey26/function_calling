from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import httpx
import os
import json

from dotenv import load_dotenv
load_dotenv()
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 🔐 PUT YOUR AI PIPE TOKEN HERE
AI_PIPE_TOKEN = "AIzaSyA-9Nm5hYDp3Dj_fq0UxWAWPfLWy6Z8sxc"


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_ticket_status",
            "parameters": {
                "type": "object",
                "properties": {
                    "ticket_id": {"type": "integer"}
                },
                "required": ["ticket_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "schedule_meeting",
            "parameters": {
                "type": "object",
                "properties": {
                    "date": {"type": "string"},
                    "time": {"type": "string"},
                    "meeting_room": {"type": "string"}
                },
                "required": ["date", "time", "meeting_room"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_expense_balance",
            "parameters": {
                "type": "object",
                "properties": {
                    "employee_id": {"type": "integer"}
                },
                "required": ["employee_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_performance_bonus",
            "parameters": {
                "type": "object",
                "properties": {
                    "employee_id": {"type": "integer"},
                    "current_year": {"type": "integer"}
                },
                "required": ["employee_id", "current_year"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "report_office_issue",
            "parameters": {
                "type": "object",
                "properties": {
                    "issue_code": {"type": "integer"},
                    "department": {"type": "string"}
                },
                "required": ["issue_code", "department"]
            }
        }
    }
]


@app.get("/execute")
async def execute(q: str = Query(...)):

    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://aipipe.org/openrouter/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {AI_PIPE_TOKEN}",
                "Content-Type": "application/json",
            },
            json={
                "model": "openai/gpt-4.1-nano",
                "messages": [
                    {
                        "role": "system",
                        "content": "Map the query to the correct function call."
                    },
                    {
                        "role": "user",
                        "content": q
                    }
                ],
                "tools": TOOLS,
                "tool_choice": "required"
            },
            timeout=30.0
        )

    result = response.json()

    if "choices" not in result:
        raise HTTPException(status_code=500, detail=result)

    tool_call = result["choices"][0]["message"]["tool_calls"][0]["function"]

    # Normalize JSON
    arguments_dict = json.loads(tool_call["arguments"])
    arguments_string = json.dumps(arguments_dict)

    return {
        "name": tool_call["name"],
        "arguments": arguments_string
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)