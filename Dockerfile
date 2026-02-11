FROM python:3.9-slim

WORKDIR /app

ENV TZ=Asia/Shanghai \
    PYTHONUNBUFFERED=1

RUN apt-get update && \
    apt-get install -y tzdata && \
    rm -rf /var/lib/apt/lists/*

# 复制脚本和默认IP列表
COPY main.py .
COPY ip_list.txt . 

CMD ["python", "main.py"]