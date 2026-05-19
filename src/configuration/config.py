from pathlib import Path
import os
import sys
import dotenv # type: ignore
dotenv.load_dotenv() # 加载环境变量，通过langsmith来记录每次调用数据

# LLM 相关配置
LLM_API_KEY = os.getenv("LLM_API_KEY")                     # 必填，无默认值（可设为 None）
LLM_API_BASE = os.getenv("LLM_API_BASE")                   # 可选，如使用 OpenAI 官方则可不填
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o")               # 默认模型，可根据需要调整

# Embedding 模型相关配置
EMBEDDING_API_KEY = os.getenv("EMBEDDING_API_KEY")         # 必填（若使用 API）
EMBEDDING_API_BASE = os.getenv("EMBEDDING_API_BASE")       # 可选，如使用 OpenAI 则通常不需要
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-ada-002")

# 数据库配置
MYSQL_CONFIG = {
    "host":"localhost",
    "port":3306,
    "user":"root",
    "password":"Zhangliyun.123",
    "database":"smart_medical"
}

NEO4J_CONFIG = {
    "uri":"neo4j://localhost",
    "auth":("neo4j","Zhangliyun.123")
}

# 路径配置
ROOT_DIR = Path(__file__).parent.parent.parent
WEB_STATIC_DIR = ROOT_DIR / "src" / "backend" /"templates"
EMBEDDING_MODEL_PATH = ROOT_DIR / "pretrained" / "bge-base-zh-v1.5"
VECTOR_STORE_DIR = ROOT_DIR / 'data' / 'vectorstore'
# 其他配置
AGENT_WITH_MEMORY = True
AGENT_STREAM_OUTPUT = True