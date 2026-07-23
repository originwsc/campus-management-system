#!/bin/bash
# ===================================================
# 校园学生管理系统 - Git & CI/CD 初始化脚本
# 适用于已有业务代码的项目目录
# 用法: chmod +x init_git_cicd.sh && ./init_git_cicd.sh
# ===================================================

set -e

# --- 配置 ---
PROJECT_DIR="."                     # 项目根目录（通常为脚本所在目录）
GIT_USER_NAME="campus-management-system"        # 请修改为你的 Git 用户名
GIT_USER_EMAIL="originwsc@gmail.com" # 请修改为你的 Git 邮箱

cd "$PROJECT_DIR"

echo "===== 1. 初始化 Git 仓库 ====="
if [ ! -d ".git" ]; then
    git init
    echo "Git 仓库已初始化"
else
    echo "Git 仓库已存在，跳过初始化"
fi

# 配置用户信息（若已全局配置可跳过）
git config user.name "$GIT_USER_NAME" 2>/dev/null || true
git config user.email "$GIT_USER_EMAIL" 2>/dev/null || true

echo "===== 2. 创建 .gitignore ====="
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*.so
*.egg-info/
dist/
build/
.env
*.log

# Node / Frontend
node_modules/
frontend/dist/

# IDE
.idea/
.vscode/

# Docker
.dockerignore

# OS
.DS_Store
Thumbs.db
EOF

echo "===== 3. 创建 .dockerignore ====="
cat > .dockerignore << 'EOF'
.git
__pycache__
*.pyc
.env
*.log
README.md
frontend/node_modules
EOF

echo "===== 4. 创建 CI/CD 工作流目录 ====="
mkdir -p .github/workflows

echo "===== 5. 生成 python.yml (持续集成) ====="
cat > .github/workflows/python.yml << 'EOF'
name: Python CI

on:
  push:
    branches: [ "main", "develop", "feature/*", "release/*", "hotfix/*" ]
  pull_request:
    branches: [ "main", "develop" ]

jobs:
  build-and-test:
    runs-on: ubuntu-latest

    services:
      mysql:
        image: mysql:8.0
        env:
          MYSQL_ROOT_PASSWORD: root123456
          MYSQL_DATABASE: campus_db
        ports:
          - 3306:3306
        options: >-
          --health-cmd "mysqladmin ping -h localhost"
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5

    steps:
    - name: Checkout
      uses: actions/checkout@v4

    - name: Set up Python 3.11
      uses: actions/setup-python@v5
      with:
        python-version: '3.11'

    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r backend/requirements.txt
        pip install pytest pytest-cov flake8 black isort

    - name: Lint with flake8
      run: flake8 backend --count --statistics

    - name: Check formatting with black
      run: black --check backend

    - name: Check import order with isort
      run: isort --check-only --diff backend

    - name: Wait for MySQL
      run: sleep 15

    - name: Initialize database
      run: mysql -h 127.0.0.1 -u root -proot123456 campus_db < database/init.sql

    - name: Run tests with coverage
      env:
        DB_HOST: 127.0.0.1
        DB_USER: root
        DB_PASSWORD: root123456
        DB_NAME: campus_db
        SECRET_KEY: test-secret-key
      run: |
        pytest backend/tests --cov=backend --cov-report=xml --cov-report=term
        echo "Coverage report generated"

    - name: Upload coverage to Codecov (optional)
      uses: codecov/codecov-action@v4
      with:
        file: ./coverage.xml
      continue-on-error: true
EOF

echo "===== 6. 生成 deploy.yml (自动部署) ====="
cat > .github/workflows/deploy.yml << 'EOF'
name: Deploy to Production

on:
  push:
    branches: [ "main" ]
    tags: [ "v*" ]

jobs:
  docker-build-and-deploy:
    runs-on: ubuntu-latest

    steps:
    - name: Checkout
      uses: actions/checkout@v4

    - name: Set up Docker Buildx
      uses: docker/setup-buildx-action@v3

    - name: Log in to DockerHub
      uses: docker/login-action@v3
      with:
        username: ${{ secrets.DOCKER_USERNAME }}
        password: ${{ secrets.DOCKER_PASSWORD }}

    - name: Build and push Docker image
      uses: docker/build-push-action@v5
      with:
        context: .
        push: true
        tags: |
          ${{ secrets.DOCKER_USERNAME }}/campus-management-system:latest
          ${{ secrets.DOCKER_USERNAME }}/campus-management-system:${{ github.sha }}

    - name: Deploy via SSH
      uses: appleboy/ssh-action@v1.0.3
      with:
        host: ${{ secrets.SERVER_IP }}
        username: ${{ secrets.SERVER_USER }}
        key: ${{ secrets.SERVER_KEY }}
        script: |
          cd /opt/campus-app
          docker compose pull
          docker compose up -d --force-recreate
EOF

echo "===== 7. 生成 PR 模板 ====="
mkdir -p .github
cat > .github/PULL_REQUEST_TEMPLATE.md << 'EOF'
## 变更内容
<!-- 简要描述本次 PR 实现的功能或修复的问题 -->

## 测试结果
<!-- 附上测试截图或 pytest 运行结果 -->

## 影响范围
<!-- 说明可能影响的功能模块 -->

## 检查清单
- [ ] 代码已通过 flake8 / black / isort 检查
- [ ] 已添加/更新单元测试
- [ ] 测试覆盖率 ≥ 80%
- [ ] 已更新相关文档

## 相关 Issue
<!-- 引用关联的 Issue 编号 -->
EOF

echo "===== 8. 创建 Dockerfile ====="
cat > Dockerfile << 'EOF'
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
EOF

echo "===== 9. 创建 docker-compose.yml ====="
cat > docker-compose.yml << 'EOF'
version: '3.8'
services:
  db:
    image: mysql:8.0
    environment:
      MYSQL_ROOT_PASSWORD: ${DB_PASSWORD:-root123456}
      MYSQL_DATABASE: ${DB_NAME:-campus_db}
    volumes:
      - db_data:/var/lib/mysql
      - ./database/init.sql:/docker-entrypoint-initdb.d/init.sql
    ports:
      - "3306:3306"
    healthcheck:
      test: ["CMD", "mysqladmin", "ping", "-h", "localhost"]
      interval: 10s
      timeout: 5s
      retries: 5

  app:
    build: .
    ports:
      - "5000:5000"
    environment:
      - DB_HOST=db
      - DB_PORT=3306
      - DB_USER=root
      - DB_PASSWORD=${DB_PASSWORD:-root123456}
      - DB_NAME=${DB_NAME:-campus_db}
      - SECRET_KEY=${SECRET_KEY:-your-production-secret-key}
    depends_on:
      db:
        condition: service_healthy

volumes:
  db_data:
EOF

echo "===== 10. 创建代码检查配置 ====="
cat > .flake8 << 'EOF'
[flake8]
max-line-length = 100
exclude = .git,__pycache__,migrations
EOF

cat > pyproject.toml << 'EOF'
[tool.black]
line-length = 100
target-version = ['py311']

[tool.isort]
profile = "black"
line_length = 100
EOF

echo "===== 11. 创建测试目录及示例测试 ====="
mkdir -p backend/tests
cat > backend/tests/test_app.py << 'EOF'
import pytest
from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_health(client):
    response = client.get('/')
    assert response.status_code == 200
    data = response.get_json()
    assert data['code'] == 200
    assert data['data']['service'] == 'campus-student-system'
EOF
touch backend/tests/__init__.py

echo "===== 12. 生成 README.md（包含 Badge） ====="
cat > README.md << 'EOF'
# 校园学生管理系统

[![Python CI](https://github.com/your-username/campus-management-system/actions/workflows/python.yml/badge.svg)](https://github.com/your-username/campus-management-system/actions)
[![Coverage](https://codecov.io/gh/your-username/campus-management-system/branch/main/graph/badge.svg)](https://codecov.io/gh/your-username/campus-management-system)
[![Python Version](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Docker Image](https://img.shields.io/docker/v/your-dockerhub-username/campus-management-system?sort=semver)](https://hub.docker.com/r/your-dockerhub-username/campus-management-system)

校园学生管理系统，基于 Flask + Vue3 + MySQL，支持 CI/CD 自动部署。

## 技术栈
- 后端：Flask, PyJWT, PyMySQL
- 前端：Vue3, Element Plus, Axios
- 数据库：MySQL 8.0
- CI/CD：GitHub Actions, Docker, Docker Compose

## 快速启动
```bash
# 1. 克隆仓库
git clone https://github.com/your-username/campus-management-system.git
cd campus-management-system

# 2. 启动服务（需要 Docker Compose）
docker compose up -d