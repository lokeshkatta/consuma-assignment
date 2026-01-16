from fastapi import FastAPI
from . import models, service, tasks
from .database import engine, SessionLocal
import uuid

models.Base.metadata.create_all(bind=engine)
app = FastAPI()

@app.post("/sync")
def handle_sync(payload: dict):
    request_id = str(uuid.uuid4())
    result = service.perform_deterministic_work(payload)
    
    # Save to database
    db = SessionLocal()
    request_log = models.RequestLog(id=request_id, status="COMPLETED", payload=payload, result=result)
    db.add(request_log)
    db.commit()
    db.close()
    
    return {"id": request_id, "result": result}

@app.post("/async")
def handle_async(payload: dict, callback_url: str):
    request_id = str(uuid.uuid4())
    
    # Save request to database
    db = SessionLocal()
    request_log = models.RequestLog(id=request_id, status="PENDING", payload=payload)
    db.add(request_log)
    db.commit()
    db.close()
    
    tasks.process_async_task.delay(request_id, payload, callback_url)
    return {"id": request_id, "status": "accepted"}

@app.get("/health")
def health_check():
    return {"status": "ok"}