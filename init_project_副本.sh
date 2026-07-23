#!/bin/bash
# ============================================================
# 校园学生管理系统 - 完整工程生成脚本
# 包含：目录结构、CI/CD 配置、Docker 文件、应用骨架
# 执行后自动初始化 Git 并完成首次提交
# ============================================================

set -e  # 遇到错误立即退出

PROJECT_NAME="campus-management-system"

echo "🚀 开始生成项目：$PROJECT_NAME"

# 1. 创建项目根目录
mkdir -p "$PROJECT_NAME"
cd "$PROJECT_NAME"

# 2. 初始化 Git
git init

# 3. 创建目录结构
mkdir -p .github/workflows
mkdir -p app

# ============================================================
# 写入文件（使用 cat + EOF 保留完整内容）
# ============================================================

# ---------- .github/workflows/python.yml ----------
cat > .github/workflows/python.yml << 'EOF'
name: Python CI

on:
  push:
    branches: [ main, develop, release/** ]
  pull_request:
    branches: [ main, develop ]
  workflow_dispatch:

jobs:
  lint-and-test:
    name: Lint & Test
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ['3.11']

    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Set up Python ${{ matrix.python-version }}
        uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python-version }}
          cache: 'pip'

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt

      - name: Lint with flake8
        run: flake8 . --count --max-complexity=10 --statistics

      - name: Format check with black
        run: black --check --diff .

      - name: Import order check with isort
        run: isort --check-only --diff .

      - name: Test with pytest and coverage
        run: |
          pytest --cov=. --cov-report=xml --cov-report=term-missing
        env:
          FLASK_ENV: testing
          SECRET_KEY: dummy_secret_key_for_ci

      - name: Check coverage threshold (≥80%)
        run: |
          COVERAGE=$(python -c "import xml.etree.ElementTree as ET; tree=ET.parse('coverage.xml'); root=tree.getroot(); print(root.attrib['line-rate'])")
          THRESHOLD=0.80
          if (( $(echo "$COVERAGE < $THRESHOLD" | bc -l) )); then
            echo "Coverage $COVERAGE is below $THRESHOLD"
            exit 1
          else
            echo "Coverage $COVERAGE meets threshold"
          fi

      - name: Upload coverage to Codecov (optional)
        uses: codecov/codecov-action@v4
        with:
          file: ./coverage.xml
          flags: unittests
          name: codecov-umbrella
        continue-on-error: true

  build-docker:
    name: Build Docker Image
    runs-on: ubuntu-latest
    needs: lint-and-test
    if: github.event_name == 'push' || github.event_name == 'workflow_dispatch'

    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v3

      - name: Build Docker image (no push)
        uses: docker/build-push-action@v5
        with:
          context: .
          push: false
          tags: campus-management-system:latest
          cache-from: type=gha
          cache-to: type=gha,mode=max
EOF

# ---------- .github/workflows/deploy.yml ----------
cat > .github/workflows/deploy.yml << 'EOF'
name: Deploy to Production

on:
  push:
    branches: [ main ]
  workflow_dispatch:

jobs:
  deploy:
    name: Deploy via SSH
    runs-on: ubuntu-latest
    if: github.event_name == 'push' || github.event_name == 'workflow_dispatch'

    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v3

      - name: Log in to Docker Hub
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
          cache-from: type=gha
          cache-to: type=gha,mode=max

      - name: Deploy to server via SSH
        uses: appleboy/ssh-action@v1.0.3
        with:
          host: ${{ secrets.SERVER_IP }}
          username: ${{ secrets.SERVER_USER }}
          key: ${{ secrets.SERVER_KEY }}
          port: 22
          script: |
            set -e
            cd /opt/campus-management || mkdir -p /opt/campus-management && cd /opt/campus-management
            docker pull ${{ secrets.DOCKER_USERNAME }}/campus-management-system:latest
            docker compose down || true
            docker compose up -d
            docker image prune -f
EOF

# ---------- .github/PULL_REQUEST_TEMPLATE.md ----------
cat > .github/PULL_REQUEST_TEMPLATE.md << 'EOF'
## 📝 开发内容
<!-- 简要描述本次 PR 实现了什么功能或修复了什么问题 -->

## ✅ 测试结果
- [ ] 单元测试通过（pytest）
- [ ] 集成测试通过
- [ ] 代码覆盖率 ≥ 80%（当前：XX%）

## 📦 影响范围
<!-- 影响模块、API 或数据库变更 -->

## 📸 截图（如适用）

## ☑️ Checklist
- [ ] 代码遵循 PEP8（flake8/black/isort 通过）
- [ ] 已补充/更新单元测试
- [ ] 已更新文档
- [ ] 本地 Docker 构建成功
- [ ] PR 标题符合 Conventional Commits

## 🔗 关联 Issue
Closes #
EOF

# ---------- .gitignore ----------
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*.so
.Python
env/
venv/
.venv/
pip-log.txt
pip-delete-this-directory.txt
.pytest_cache/
.coverage
htmlcov/
coverage.xml
*.log
*.pot
*.pyi

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Flask / Docker
instance/
webapp.env
.env
*.db
EOF

# ---------- .flake8 ----------
cat > .flake8 << 'EOF'
[flake8]
max-line-length = 88
extend-ignore = E203, W503
exclude = .git,__pycache__,venv,.venv,.tox,dist,doc,*.egg
EOF

# ---------- pyproject.toml ----------
cat > pyproject.toml << 'EOF'
[build-system]
requires = ["setuptools>=61.0"]
build-backend = "setuptools.build_meta"

[tool.black]
line-length = 88
target-version = ['py311']
include = '\.pyi?$'
exclude = '''
/(
    \.eggs
  | \.git
  | \.hg
  | \.mypy_cache
  | \.tox
  | \.venv
  | _build
  | buck-out
  | build
  | dist
)/
'''

[tool.isort]
profile = "black"
line_length = 88
multi_line_output = 3
include_trailing_comma = true
force_grid_wrap = 0
use_parentheses = true
ensure_newline_before_comments = true
EOF

# ---------- requirements.txt ----------
cat > requirements.txt << 'EOF'
Flask==2.3.3
pytest==7.4.0
pytest-cov==4.1.0
flake8==6.1.0
black==23.7.0
isort==5.12.0
gunicorn==21.2.0
EOF

# ---------- Dockerfile ----------
cat > Dockerfile << 'EOF'
# 构建阶段
FROM python:3.11-slim-bookworm AS builder

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    default-libmysqlclient-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 运行阶段
FROM python:3.11-slim-bookworm

WORKDIR /app

COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

COPY . .

RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
EOF

# ---------- docker-compose.yml ----------
cat > docker-compose.yml << 'EOF'
version: '3.8'

services:
  web:
    image: ${DOCKER_USERNAME:-yourusername}/campus-management-system:latest
    ports:
      - "80:5000"
    environment:
      - SECRET_KEY=${SECRET_KEY}
      - DATABASE_URL=${DATABASE_URL}
    restart: unless-stopped
    volumes:
      - ./logs:/app/logs
EOF

# ---------- README.md ----------
cat > README.md << 'EOF'
# 校园学生管理系统

[![Python CI](https://github.com/your-org/campus-management/actions/workflows/python.yml/badge.svg)](https://github.com/your-org/campus-management/actions/workflows/python.yml)
[![Deploy to Production](https://github.com/your-org/campus-management/actions/workflows/deploy.yml/badge.svg)](https://github.com/your-org/campus-management/actions/workflows/deploy.yml)
[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Docker Pulls](https://img.shields.io/docker/pulls/yourusername/campus-management-system)](https://hub.docker.com/r/yourusername/campus-management-system)

## 项目简介
校园学生管理系统 —— 完整的 Flask 应用，集成学生信息管理、课程管理、成绩管理等功能。

## 技术栈
- Python 3.11
- Flask 2.3
- MySQL / PostgreSQL（按需）
- Docker & Docker Compose
- GitHub Actions (CI/CD)

## 快速开始（本地开发）
```bash
git clone <your-repo>
cd campus-management-system
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
export FLASK_APP=app
export FLASK_ENV=development
flask run