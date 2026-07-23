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
