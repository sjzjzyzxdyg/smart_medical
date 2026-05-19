# 智慧医疗问答系统

这是一个基于医疗知识图谱和大语言模型 Agent 的智慧医疗问答项目。项目将结构化医疗数据和公开医学标注数据整理为疾病知识图谱，并结合实体对齐、向量检索、Cypher 查询校验和 Neo4j 图数据库查询，为用户提供面向疾病、症状、药物、检查、治疗方式、饮食建议等场景的智能问答能力。

## 项目简介

本项目的核心目标是构建一个可以理解自然语言医疗问题的问答系统。用户在网页端输入问题后，后端会调用 LangChain Agent 分析问题，识别并对齐医学实体，生成或校验 Cypher 查询语句，从 Neo4j 知识图谱中检索相关信息，最后以流式输出的方式返回回答。

项目同时包含医疗数据处理、知识图谱构建、实体标准化、向量索引构建、Web 服务和 UIE 信息抽取相关代码，适合作为智慧医疗、知识图谱问答、RAG/GraphRAG 或大模型 Agent 应用的学习项目。

## 主要功能

- 医疗知识图谱构建：支持从 `medical_kg.jsonl` 和 CMeIE 标注数据中抽取疾病相关知识。
- Neo4j 图数据库存储：将疾病、症状、药物、检查、治疗方式、饮食、人群等实体及关系导入 Neo4j。
- 医学实体对齐：使用 MySQL 维护同义词到标准词的映射，并结合 Chroma 向量检索进行实体标准化。
- 大模型 Agent 问答：基于 LangChain/LangGraph 构建 Agent，自动调用实体对齐、Cypher 校验和图数据库查询工具。
- 流式聊天接口：使用 FastAPI 提供 `/chat` 接口，支持类似 ChatGPT 的流式输出。
- Web 页面交互：提供简单的前端页面，用户可以直接在浏览器中进行问答。
- UIE 信息抽取：包含 `uie_pytorch` 相关代码，可用于医疗文本信息抽取和知识图谱补充。

## 技术栈

- Python
- FastAPI / Uvicorn
- LangChain / LangGraph
- Neo4j
- MySQL
- ChromaDB
- Sentence Transformers
- HuggingFace Embeddings
- OpenAI API 兼容大模型接口
- PyTorch / Transformers

## 目录结构

```text
smart_medical/
├── data/
│   ├── annotated_data/          # 医疗标注数据，例如 CMeIE-V2.jsonl
│   ├── knowledge_graph/         # 知识图谱 jsonl 数据
│   └── vectorstore/             # Chroma 向量数据库
├── pretrained/
│   ├── bge-base-zh-v1.5/        # 本地中文向量模型
│   └── mengzi-t5-base/          # 本地预训练模型
├── src/
│   ├── agent/                   # Agent、提示词、工具定义和数据结构
│   ├── backend/                 # FastAPI 服务和网页模板
│   ├── configuration/           # 配置和数据库依赖
│   └── datasync/                # 数据清洗、实体对齐、图谱导入
├── uie_pytorch/                 # UIE 信息抽取相关代码
├── .env                         # 大模型和 Embedding 接口配置
└── 智慧医疗项目.txt              # 数据说明
```

## 核心流程

1. 读取医疗结构化数据和公开标注数据。
2. 对原始文本进行清洗和格式标准化。
3. 抽取疾病、症状、药物、检查、治疗方式等实体关系。
4. 使用向量模型生成实体 embedding，并写入 Chroma。
5. 将实体同义词和标准词映射写入 MySQL。
6. 将知识图谱数据导入 Neo4j。
7. 用户通过网页发起问题。
8. Agent 调用实体对齐、Cypher 校验和 Neo4j 查询工具。
9. 后端以流式响应返回问答结果。

## 环境准备

建议使用 Python 3.10 或以上版本，并提前安装和启动以下服务：

- MySQL
- Neo4j

项目默认数据库配置位于 `src/configuration/config.py`：

```python
MYSQL_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "...",
    "database": "smart_medical"
}

NEO4J_CONFIG = {
    "uri": "neo4j://localhost",
    "auth": ("neo4j", "...")
}
```

使用前请根据本地数据库账号密码修改配置。

## 配置环境变量

在项目根目录创建或修改 `.env` 文件：

```env
LLM_API_KEY="your_llm_api_key"
LLM_API_BASE="your_llm_api_base"
LLM_MODEL="your_llm_model"

EMBEDDING_API_KEY="your_embedding_api_key"
EMBEDDING_API_BASE="your_embedding_api_base"
EMBEDDING_MODEL="your_embedding_model"
```

注意：不要将真实 API Key 提交到公开仓库。

## 安装依赖

项目依赖分布在主程序和 `uie_pytorch` 模块中，可以根据实际环境安装所需包：

```bash
pip install fastapi uvicorn python-dotenv pymysql neo4j chromadb torch tqdm scikit-learn sentence-transformers
pip install langchain langchain-core langchain-openai langchain-deepseek langchain-neo4j langchain-huggingface langgraph
pip install -r uie_pytorch/requirements.txt
```

如果只运行知识图谱问答服务，通常不需要完整安装 UIE 模块依赖。

## 构建知识图谱

确保 MySQL 和 Neo4j 已启动，并确认 `data/knowledge_graph/medical_kg.jsonl`、`data/annotated_data/CMeIE-V2.jsonl` 等数据文件存在。

然后进入 `src/datasync` 相关环境运行数据准备脚本：

```bash
python src/datasync/data_prepare.py
```

该脚本会执行以下任务：

- 清空并初始化 Neo4j 约束。
- 读取并清洗医疗知识数据。
- 构建 Chroma 向量索引。
- 写入 MySQL 实体映射表。
- 将知识图谱批量导入 Neo4j。
- 处理 CMeIE 标注数据并补充到知识图谱。

## 启动服务

进入 `src/backend` 目录启动 FastAPI 服务：

```bash
cd src/backend
python app.py
```

服务默认运行在：

```text
http://localhost:8000
```

浏览器访问根路径后会自动跳转到：

```text
http://localhost:8000/static/index.html
```

## API 说明

### 聊天接口

```http
POST /chat
```

请求体示例：

```json
{
  "message": "感冒应该吃什么药？"
}
```

接口返回 `text/plain` 类型的流式文本响应。

## Agent 工具

项目中的 Agent 主要使用三个工具：

- `entity_alignment`：将用户问题中的医学实体对齐到知识图谱中的标准实体。
- `check_syntax_error`：在执行 Cypher 前检查语句是否合法、是否符合当前 Neo4j schema。
- `neo4j_query`：执行 Cypher 查询并返回图数据库结果。

这些工具定义在 `src/agent/tools_def.py` 中。

## 数据说明

- `data/knowledge_graph/medical_kg.jsonl`：项目内部结构化医疗知识数据，用于构建基础知识图谱。
- `data/annotated_data/CMeIE-V2.jsonl`：公开医学关系抽取数据，可用于补充知识图谱。
- `data/knowledge_graph/medical_kg_from_annotation.jsonl`：由标注数据处理得到的知识图谱补充数据。
- `data/vectorstore/`：Chroma 持久化向量数据库目录。

## 注意事项

- 当前配置中数据库账号、密码和模型接口均需要按本地环境调整。
- 首次运行数据构建脚本时，需要保证本地模型文件和数据文件已经准备好。
- `data_prepare.py` 会清空 Neo4j 中已有约束和数据，运行前请确认数据库中没有需要保留的内容。
- `.env` 中不要保存或提交真实密钥到公开仓库。
- 本项目用于学习和实验，不应直接作为医疗诊断依据。

## 项目亮点

- 将知识图谱查询与大语言模型 Agent 结合，提升医疗问答的可解释性。
- 引入实体对齐机制，缓解用户自然语言表达和标准医学实体之间的不一致问题。
- 同时使用 Neo4j、MySQL 和 Chroma，覆盖图数据库、关系数据库和向量数据库三类存储场景。
- 支持流式输出和多轮会话记忆，具备较完整的智能问答应用形态。

