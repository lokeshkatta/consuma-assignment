import httpx
from celery import Celery
from .service import perform_deterministic_work
from .database import SessionLocal
from .models import RequestLog
import time
celery_app = Celery('tasks', broker='redis://redis:6379/0')

@celery_app.task(bind=True, max_retries=3, default_retry_delay=30)
def process_async_task(self, request_id, payload, callback_url):
    db = SessionLocal()
    request_log = db.query(RequestLog).filter(RequestLog.id == request_id).first()
    request_log.status = "PROCESSING"
    time.sleep(2)
    db.commit()
    
    try:
        result = perform_deterministic_work(payload)
        request_log.result = result
        
        try:
            httpx.post(callback_url, json={"id": request_id, "result": result}, timeout=10.0)
            request_log.status = "COMPLETED"
            time.sleep(2)
            db.commit()
            db.close()
            return {"status": "COMPLETED", "result": result}
            
        except Exception as callback_exc:
            if self.request.retries < self.max_retris:
                request_log.status = "RETRYING"
                request_log.error_details = f"Callback failed: {str(callback_exc)}"
                time.sleep(2)
                db.commit()
                db.close()
                raise self.retry(exc=callback_exc)
            else:
                request_log.status = "FAILED"
                request_log.error_details = f"Callback failed after {self.max_retries} retries: {str(callback_exc)}"
                time.sleep(2)
                db.commit()
                db.close()
                return {"status": "FAILED", "error": str(callback_exc)}
                
    except Exception as work_exc:
        request_log.status = "FAILED"
        request_log.error_details = f"Work failed: {str(work_exc)}"
        db.commit()
        db.close()
        return {"status": "FAILED", "error": str(work_exc)}