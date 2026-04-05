# Agentic Securities Platform

> A full-stack, multi-agent securities analysis platform built with FastAPI, Vue 3, Element Plus, ChromaDB, and MySQL-oriented retrieval design.

一个面向复杂证券问答场景的 Agentic 检索增强平台。  
项目采用“问题识别 -> 混合检索 -> 工具增强 -> 多 Agent 协作 -> Loop 校验 -> 结构化输出”的分析链路，支持批量股票分析、智能选股、自选股管理、模拟交易、配置中心、实时通知和报告导出。

## Highlights

- 多 Agent 协作分析
  - 基本面分析师
  - 技术分析师
  - 舆情分析师
  - 风险分析师
  - 风控委员会
  - 团队总发言人
- Hybrid Retrieval 检索增强
  - 结构化证券数据检索
  - Dense 语义召回
  - Sparse 关键词召回
  - 外部实时信息补充
  - 金融指标计算与证据融合
- 平台级能力
  - 用户认证与角色权限管理
  - 操作审计日志
  - 可视化配置中心
  - 多级缓存
  - SSE + WebSocket 实时通知
  - Markdown 报告导出
- 业务功能
  - 批量股票分析
  - 智能股票筛选
  - 自选股管理
  - 个股详情页
  - 模拟交易系统

## Why This Project

传统证券问答系统通常只做“一次检索 + 一次生成”，很难稳定处理多约束、多时间尺度、带执行建议的复杂问题。  
这个项目的目标是把证券分析流程显式拆开，让不同 Agent 在各自职责下独立处理，再由统一协调层聚合结果，从而让输出更像真实投研团队的协作过程。

## Core Workflow

```text
User Question
  -> Question Identification
  -> Model Routing
  -> Hybrid Retrieval
     -> Structured Data
     -> Dense Recall
     -> Sparse Recall
     -> External Search
     -> Tool-Based Indicators
  -> Multi-Agent Analysis
     -> Fundamental Analyst
     -> Technical Analyst
     -> Sentiment Analyst
     -> Risk Analyst
     -> Bull/Bear Research Debate
     -> Risk Committee
     -> Team Spokesperson
  -> Loop Validation
  -> Structured Answer / Report Export
```

## Tech Stack

### Backend

- FastAPI
- SQLAlchemy
- JWT Auth
- SSE / WebSocket
- ChromaDB adapter entry
- Redis / MongoDB / File cache entry
- MySQL-compatible configuration

### Frontend

- Vue 3
- Vite
- Element Plus
- Pinia
- Vue Router

## Feature Overview

| Module | Description |
|---|---|
| Auth & RBAC | 用户注册、登录、JWT、角色管理、账户启停 |
| Audit Log | 记录登录、分析、配置修改、交易、自选股等操作 |
| Config Center | LLM 供应商管理、数据源管理、系统参数管理 |
| Hybrid Retrieval | Structured / Dense / Sparse / Tool / Fusion |
| Multi-Agent Analysis | 多分析师并发、研究员对抗、风险裁决、总结发言 |
| Loop Validation | 对结论漂移和证据边界进行多轮校验 |
| Batch Analysis | 支持多只股票同时分析 |
| Screener | 多因子选股与排序 |
| Watchlist | 自选股收藏、分组与跟踪 |
| Stock Detail | 个股指标、新闻、历史分析记录 |
| Paper Trading | 虚拟下单、持仓和订单追踪 |
| Reports | Markdown 导出，Word/PDF 预留扩展点 |

## Project Structure

```text
.
├─ backend/
│  ├─ app/
│  │  ├─ api/           # 路由与接口
│  │  ├─ core/          # 配置、安全、数据库
│  │  ├─ models/        # SQLAlchemy 模型
│  │  ├─ schemas/       # Pydantic Schema
│  │  └─ services/      # 分析、检索、缓存、通知等核心服务
│  └─ requirements.txt
├─ frontend/
│  ├─ src/
│  │  ├─ api/
│  │  ├─ components/
│  │  ├─ router/
│  │  ├─ stores/
│  │  └─ views/
│  └─ package.json
├─ .env
├─ .env.example
└─ README.md
```

## Implemented Analysis Design

当前版本已经实现了一个“同类目标、独立实现”的多 Agent 分析骨架，重点包括：

- 问题识别
  - 自动判断问题意图、分析周期、风格偏好、任务链路
- 模型路由
  - 为 `planner`、`research`、`risk`、`execution` 等角色分配不同模型职责
- 检索融合
  - 对多路证据打分，并输出 `data_quality`
- 研究员对抗
  - 多头研究员与空头研究员进行轮次讨论
- 风控裁决
  - 风控委员会基于证据质量与团队置信度给出约束
- Loop 机制
  - 多轮检查结论漂移，并对建议进行收紧或保守化处理
- 执行计划
  - 输出目标仓位、入场规则、退出规则和观察项

## Quick Start

### 1. Clone / Prepare

如果你要迁移到新的仓库，保留以下文件即可：

- `backend/`
- `frontend/`
- `.env.example`
- `README.md`

### 2. Configure Environment

复制环境变量模板并填写自己的 Token：

```bash
copy .env.example .env
```

关键环境变量：

```env
SECRET_KEY=
MYSQL_URL=
REDIS_URL=
MONGO_URL=
CHROMA_HOST=localhost
CHROMA_PORT=8001
TUSHARE_TOKEN=
AKSHARE_TOKEN=
BAOSTOCK_TOKEN=
OPENAI_API_KEY=
MOONSHOT_API_KEY=
DEEPSEEK_API_KEY=
QWEN_API_KEY=
```

### 3. Start Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

启动后默认地址：

- API: `http://localhost:8000`
- Health Check: `http://localhost:8000/health`

默认管理员账号：

- Username: `admin`
- Password: `Admin123!`

### 4. Start Frontend

```bash
cd frontend
npm install
npm run dev
```

默认前端地址：

- Frontend: `http://localhost:5173`

## Main Pages

- `/login`
  - 登录页
- `/analysis`
  - 批量分析工作台、实时进度、模型路由、研究轮次、执行计划
- `/screener`
  - 智能选股与排序
- `/watchlist`
  - 自选股分组管理
- `/trading`
  - 模拟交易
- `/config`
  - 配置中心、用户角色、审计日志、缓存状态、数据源同步
- `/stocks/:symbol`
  - 个股详情页

## Current Status

这是一个“可运行骨架 + 核心流程样例实现”的版本，适合继续往真实生产能力演进。

### Already Available

- 完整前后端工程结构
- 用户认证、角色管理、审计日志
- 配置中心与系统参数
- 多 Agent 分析流程
- 批量分析接口
- 实时 SSE / WebSocket 通知
- 缓存管理
- 选股 / 自选股 / 个股详情 / 模拟交易
- Markdown 报告导出

### Placeholder / To Be Integrated

- 真实 LLM API 调用
- 真实 Tushare / AkShare / BaoStock 数据接入
- ChromaDB collection 与向量入库
- MySQL 实际检索表与 BM25 / ES 检索引擎
- Word / PDF 导出
- 更完整的单元测试与集成测试

## Suggested Next Steps

1. 把 [backend/app/services/market_service.py](e:/Agent/backend/app/services/market_service.py) 的模拟行情替换为真实证券数据。
2. 把 [backend/app/services/retrieval_service.py](e:/Agent/backend/app/services/retrieval_service.py) 接到真实向量库、结构化检索表和新闻数据源。
3. 把 [backend/app/services/agent_service.py](e:/Agent/backend/app/services/agent_service.py) 中的规则型 Agent 升级为真实 LLM 调用。
4. 为数据库引入 Alembic 迁移。
5. 为关键服务补充测试和基准评估。

## Development Notes

- 默认本地可先使用 `SQLite + 文件缓存` 快速启动
- Redis / MongoDB / ChromaDB 当前以“适配入口”方式保留
- 分析缓存已带版本前缀，避免 schema 升级后读取旧缓存结构
- 项目更适合作为投研系统原型、Agent 工作流平台或金融智能体实验底座

## Disclaimer

本项目用于技术研究、原型验证与系统设计演示，不构成任何投资建议。  
证券分析结果、仓位建议与模拟交易输出仅供参考，接入真实资金前请自行完成合规、风控与数据校验。
