from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any
import uvicorn

app = FastAPI()

origins = [
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class RequestData(BaseModel):
    customer_name: str
    SP_name: str
    SP_block: str
    transaction_ID: str
    before: List[Dict[str, Any]]
    after: List[Dict[str, Any]]

requests = []
websockets = []

@app.post("/api/request")
async def create_request(request_data: RequestData):
    requests.insert(0, request_data)
    for websocket in websockets:
        await websocket.send_json(request_data.dict())
    return request_data

@app.get("/api/requests")
async def get_requests(page: int = 1, limit: int = 10):
    start_index = (page - 1) * limit
    end_index = page * limit
    paginated_requests = requests[start_index:end_index]
    return {
        "page": page,
        "limit": limit,
        "total": len(requests),
        "requests": paginated_requests,
    }

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    websockets.append(websocket)
    try:
        while True:
            await websocket.receive_text()  # Keep the connection open
    except WebSocketDisconnect:
        websockets.remove(websocket)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=5000)
