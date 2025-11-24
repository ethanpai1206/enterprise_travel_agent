import os
from dotenv import load_dotenv

load_dotenv()

# OpenAI
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# RAG 配置
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
BM25_WEIGHT = 0.4
FAISS_WEIGHT = 0.6
TOP_K_RETRIEVAL = 10
TOP_K_RERANK = 3

# 記憶配置
MEMORY_WINDOW_SIZE = 5

# 路徑
KNOWLEDGE_BASE_PATH = "knowledge_base"
