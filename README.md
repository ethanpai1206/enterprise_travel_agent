# 企業差旅智能助手

基於 LangChain 的企業差旅規劃 AI 助手，整合 RAG 檢索、多工具協作與串流輸出。

## 功能特色

- **進階 RAG 檢索**：BM25 + FAISS 混合檢索，BGE Reranker 重排序
- **多工具協作**：政策查詢、航班、天氣、匯率、費用計算、日期解析
- **Plan-and-Execute Agent**：自動規劃執行步驟
- **串流輸出**：即時顯示思考過程與執行進度
- **多輪對話記憶**：使用 `trim_messages` 管理對話歷史

## 快速開始

### 1. 安裝依賴

```bash
pip install -r requirements.txt
```

### 2. 設定環境變數

```bash
cp .env.example .env
# 編輯 .env 填入 API Key
```

必要的環境變數：
- `OPENAI_API_KEY`：OpenAI API 金鑰

### 3. 執行程式

```bash
# Demo 展示模式
python demo.py

# 一般使用模式
python main.py
```

## 使用範例

### 完整差旅規劃
```
👤 您: 我下週一要去東京出差三天，幫我規劃一下
```

### 匯率換算
```
👤 您: 台幣 10000 換成日圓是多少？
```

### 政策查詢
```
👤 您: 東京住宿預算是多少？
👤 您: 報銷流程怎麼走？
```

### 費用計算
```
👤 您: 幫我算一下東京出差三天的費用：住宿 9000，餐費 4000，交通 1500
```

## 專案結構

```
enterprise_travel_agent/
├── main.py                 # 主程式入口
├── demo.py                 # Demo 展示腳本
├── config.py               # 配置設定
├── requirements.txt        # 依賴套件
├── src/
│   ├── rag/                # RAG 模組
│   │   ├── loader.py       # 文檔載入器
│   │   ├── hybrid_retriever.py  # 混合檢索器
│   │   ├── reranker.py     # 重排序器
│   │   └── rag_chain.py    # RAG 整合
│   ├── tools/              # 工具層
│   │   ├── rag_tool.py     # 政策查詢工具
│   │   ├── flight_tool.py  # 航班查詢工具
│   │   ├── weather_tool.py # 天氣查詢工具
│   │   ├── exchange_tool.py # 匯率換算工具
│   │   ├── calculator_tool.py # 費用計算工具
│   │   └── date_tool.py    # 日期解析工具
│   └── agent/              # Agent 模組
│       ├── planner.py      # 規劃器
│       ├── executor.py     # 執行器
│       ├── synthesizer.py  # 合成器
│       └── agent.py        # 主 Agent
├── knowledge_base/         # 知識庫文檔
│   ├── policies/           # 差旅政策
│   └── cities/             # 城市指南
└── tests/                  # 測試
    └── test_e2e.py         # 端到端測試
```

## 技術架構

### RAG 層
- **文檔切分**：RecursiveCharacterTextSplitter (chunk_size=1000, overlap=200)
- **混合檢索**：BM25 (0.4) + FAISS (0.6) EnsembleRetriever
- **重排序**：BGE Reranker (`BAAI/bge-reranker-base`)
- **向量資料庫**：FAISS (記憶體內)

### Agent 層
- **Planner**：分析需求，產出 JSON 執行計畫
- **Executor**：逐步調用工具，收集結果
- **Synthesizer**：整合結果，生成結構化報告

### 工具層
| 工具 | 功能 | 資料來源 |
|------|------|----------|
| query_policy | 查詢差旅政策 | RAG 檢索 |
| search_flights | 查詢航班 | Mock Data |
| get_weather | 查詢天氣 | Mock Data |
| exchange_rate | 匯率換算 | tw.rter.info API |
| calculate_expenses | 費用計算 | 內建邏輯 |
| parse_date | 日期解析 | python-dateutil |

## 測試

執行端到端測試：

```bash
python tests/test_e2e.py
```

測試涵蓋：
- 完整差旅規劃
- 多輪對話記憶
- RAG 精準度
- 錯誤處理

## 配置說明

編輯 `config.py` 調整系統參數：

```python
# RAG 配置
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
BM25_WEIGHT = 0.4
FAISS_WEIGHT = 0.6
TOP_K_RETRIEVAL = 10
TOP_K_RERANK = 3

# 記憶配置
MEMORY_WINDOW_SIZE = 5
```

## 依賴套件

- langchain / langchain-openai / langchain-community / langchain-classic
- faiss-cpu / rank-bm25
- sentence-transformers (BGE Reranker)
- python-dateutil / requests
- python-dotenv / openai

## License

MIT
