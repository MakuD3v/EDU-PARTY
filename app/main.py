from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware # <-- NEW IMPORT
from sqlalchemy.orm import Session
from .database import engine, Base, get_db
from . import schemas, crud, models

# --- 1. Database Setup ---
Base.metadata.create_all(bind=engine)

# --- 2. WebSocket Connection Manager ---
# This class manages all active connections so the server can broadcast messages.
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    # Sends a message to *all* connected clients
    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

manager = ConnectionManager()

# --- 3. FastAPI App Initialization ---
app = FastAPI()

# V V V V V V V V V V V V V V V V V V V V V V V V V V V V V V
# CORS CONFIGURATION
origins = [
    "http://localhost:8000",
    "http://localhost:3000",  
    "*" 
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,              
    allow_credentials=True,             
    allow_methods=["*"],                
    allow_headers=["*"],                
)
# ^ ^ ^ ^ ^ ^ ^ ^ ^ ^ ^ ^ ^ ^ ^ ^ ^ ^ ^ ^ ^ ^ ^ ^ ^ ^ ^ ^ ^ ^

# --- 4. HTTP Endpoints (Your Existing Code) ---
@app.post("/register", response_model=schemas.UserResponse)
def register_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    # Note: Ensure the function in crud.py is called get_user_by_tag
    existing = crud.get_user_by_tag(db, user.player_tag) 
    
    if existing:
        raise HTTPException(status_code=400, detail="Player tag already exists")
    
    return crud.create_user(db, user)

@app.get("/user/{player_tag}", response_model=schemas.UserResponse)
def get_user(player_tag: str, db: Session = Depends(get_db)):
    user = crud.get_user_by_tag(db, player_tag)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

# --- 5. WebSocket Endpoint (New Real-Time Feature) ---
@app.websocket("/ws/game/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    # The 'client_id' here can be the player_tag for identification
    
    await manager.connect(websocket)
    
    # Optional: Broadcast that a player joined (e.g., announcing to a lobby)
    await manager.broadcast(f"Player '{client_id}' has joined the server.")
    
    try:
        while True:
            # Wait for data from this specific client
            data = await websocket.receive_text()
            
            # Broadcast the client's message/action to everyone else
            message = f"[{client_id}] says: {data}"
            await manager.broadcast(message)

    except WebSocketDisconnect:
        # Handle the client closing the connection
        manager.disconnect(websocket)
        await manager.broadcast(f"Player '{client_id}' has disconnected.")