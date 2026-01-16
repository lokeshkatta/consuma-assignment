Consuma Assignment

To add two numbers either immediately (sync) or in the background (async)

I used these tools to build:

FastAPI: The main web server
Celery: For running tasks in the background so the user doesn't have to wait
Redis: This acts as the bridge (broker) between FastAPI and Celery
Docker: To make sure it runs the same on every computer

1. docker-compose up --build

2. synchronous
curl -X POST http://localhost:8000/sync \
     -H "Content-Type: application/json" \
     -d '{"num1": 10, "num2": 20}'

Response
{
  "id": "xxxx",
  "result": {
    "num1": 10,
    "num2": 20,
    "sum": 30
  }
}

3. Asynchronous
curl -X POST "http://localhost:8000/async?callback_url=https://webhook.site/63e66f65-440a-46c2-83c6-aa43926ad57a" \
     -H "Content-Type: application/json" \
     -d '{"num1": 15, "num2": 25}'
Response
{
  "id": "xxxx",
  "status": "accepted"
}

Webhook callback
{
  "id": "xxxx",
  "result": {
    "num1": 15,
    "num2": 25,
    "sum": 40
  }
}