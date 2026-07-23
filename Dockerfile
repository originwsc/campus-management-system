# 多阶段构建：前端构建
FROM node:18-alpine AS frontend-builder
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ .
RUN npm run build

# 后端运行阶段
FROM python:3.11-slim
WORKDIR /app

# 安装系统依赖（MySQL客户端等）
RUN apt-get update && apt-get install -y --no-install-recommends \
    default-mysql-client \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ .
COPY --from=frontend-builder /app/frontend/dist ./frontend/dist
COPY database/init.sql ./database/init.sql

EXPOSE 5000
CMD ["python", "app.py"]
