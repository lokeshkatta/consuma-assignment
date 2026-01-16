import time

def perform_deterministic_work(payload: dict):
    # Add two numbers
    num1 = payload.get("num1", 0)
    num2 = payload.get("num2", 0)
    
    # Simulate some processing time
    time.sleep(0.2)
    
    result = num1 + num2
    return {"num1": num1, "num2": num2, "sum": result}