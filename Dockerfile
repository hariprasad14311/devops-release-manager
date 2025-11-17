FROM python:3.11-slim
WORKDIR /app
COPY . /app
RUN pip install --no-cache-dir fastapi uvicorn httpx rich
EXPOSE 8000 8001 8002 8003 8004
CMD ["python", "coordinator.py"]
