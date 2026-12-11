FROM python:3.12-slim
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends make && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
ENV 工作区=/workspace
ENV 核验耗时上限毫秒=15000
EXPOSE 13070
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "13070"]
