
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from app.tools.leave_request import confirm_leave_request
from app.agents.leave_agent import chat_with_leave_agent


app = FastAPI(
    title="AI Leave Management Agent",
    description="AI-powered employee leave assistant using Groq and FastAPI",
    version="1.0.0"
)


# Request model
class ChatRequest(BaseModel):
    employee_id: str = Field(..., min_length=1)
    message: str = Field(..., min_length=1)

  
class LeaveConfirmationRequest(BaseModel):
    employee_id: str = Field(..., min_length=1)
    request_id: str = Field(..., min_length=1)
    confirm: bool



# Response model
class ChatResponse(BaseModel):
    employee_id: str
    message: str


@app.get("/")
def home():
    return {
        "success": True,
        "message": "AI Leave Management Agent API is running."
    }


@app.get("/health")
def health_check():
    return {
        "success": True,
        "status": "healthy"
    }


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    try:
        response = chat_with_leave_agent(
            employee_id=request.employee_id,
            message=request.message
        )

        return ChatResponse(
            employee_id=request.employee_id,
            message=response
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"AI Agent error: {str(error)}"
        )



@app.post("/leave/confirm")
def confirm_leave(request: LeaveConfirmationRequest):

    try:
        result = confirm_leave_request(
            request_id=request.request_id,
            employee_id=request.employee_id,
            confirm=request.confirm
        )

        return result

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Leave confirmation error: {str(error)}"
        )
