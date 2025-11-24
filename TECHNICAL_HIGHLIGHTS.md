# 技術亮點總覽

## 一、LLM 應用架構

### Plan-and-Execute Agent
- **Planner**：LLM 分析需求，輸出結構化 JSON 計畫
- **Executor**：程式化執行工具調用
- **Synthesizer**：LLM 整合結果，生成報告
- 優點：可控性高、易除錯、步驟可視化

### LangChain Expression Language (LCEL)
```python
chain = prompt | llm | parser
```
- 使用管道語法組合元件
- 支援串流輸出
- 統一的 invoke/stream 介面

## 二、進階 RAG 技術

### Hybrid Retrieval（混合檢索）
- **BM25**：關鍵字檢索（稀疏向量）
- **FAISS**：語意檢索（密集向量）
- **EnsembleRetriever**：加權融合 (0.4 / 0.6)
- 解決單一檢索方式的局限性

### Reranker（重排序）
- 使用 **BGE Reranker** (`BAAI/bge-reranker-base`)
- CrossEncoder 計算 query-document 相關性
- Top-10 → Top-3 精準篩選
- 大幅提升檢索精準度

### 向量資料庫
- **FAISS**：Facebook AI 相似度搜尋
- **OpenAI Embeddings**：`text-embedding-3-small`

## 三、Prompt Engineering

### 結構化輸出
- JSON 格式約束
- JsonOutputParser 解析
- 明確的工具參數規範

### Few-shot / 指令設計
- 可用工具列表與參數說明
- 輸出格式範例
- 規劃原則指導

## 四、工具整合

### 真實 API 整合
- **匯率 API**：tw.rter.info（即時匯率）
- 預留 OpenWeatherMap / Google Weather API

### Mock Data 設計
- 航班查詢（可替換真實 API）
- 天氣查詢（預留 API 接口）
- 結構化設計便於擴展

### LangChain Tools
- 使用 `@tool` 裝飾器
- 完整的 docstring 作為工具描述
- 參數驗證與錯誤處理

## 五、對話管理

### 記憶機制
- 使用 `trim_messages`（LangChain v1 新方式）
- 滑動窗口管理對話歷史
- 避免 token 超限

### 多輪對話
- 歷史上下文傳遞給 Planner
- 支援指代消解（如「那換成人民幣呢？」）

## 六、串流輸出

### 三階段串流
1. **Planner Streaming**：即時顯示思考過程
2. **Executor Streaming**：步驟執行進度
3. **Synthesizer Streaming**：逐字輸出報告

### 實現方式
- Generator 函數
- LLM `.stream()` 方法
- `yield` 逐步輸出

## 七、軟體工程實踐

### 模組化設計
```
src/
├── rag/      # RAG 模組
├── tools/    # 工具層
└── agent/    # Agent 模組
```

### 配置管理
- 環境變數 (`.env`)
- 集中配置 (`config.py`)
- 參數可調整（chunk_size、weights 等）

### 測試
- 端到端測試
- 多場景覆蓋
- 自動化驗證

### 單例模式
- RAG Chain 全域實例
- 避免重複初始化

## 八、使用的套件與技術

### LangChain 生態
- `langchain` / `langchain-openai` / `langchain-community`
- `langchain-classic`（EnsembleRetriever）
- LCEL 管道語法

### 向量檢索
- `faiss-cpu`：向量相似度搜尋
- `rank-bm25`：BM25 關鍵字檢索
- `sentence-transformers`：BGE Reranker

### NLP 工具
- `python-dateutil`：日期解析
- 自訂中文日期解析（正則表達式）

### API 整合
- `requests`：HTTP 請求
- `python-dotenv`：環境變數管理

## 九、技術決策與權衡

### 為什麼用 Plan-and-Execute 而非 ReAct？
- 更好的可控性和可視化
- 適合多步驟任務
- 便於除錯和優化

### 為什麼用 Hybrid Retrieval？
- BM25 擅長精確匹配
- FAISS 擅長語意理解
- 融合兩者優點

### 為什麼用 BGE Reranker？
- 對中文支援更好
- 開源免費
- 效果優於 ms-marco

### 為什麼用 FAISS 而非 Pinecone/Chroma？
- 適合 Demo/小型專案
- 無需外部服務
- 快速啟動

## 十、可擴展方向

1. **持久化**：向量資料庫改用 Chroma/Pinecone
2. **真實 API**：接入 Skyscanner、OpenWeatherMap
3. **LangGraph**：更複雜的 Agent 流程
4. **評估系統**：RAG 評估指標（Recall、Precision）
5. **使用者界面**：Streamlit/Gradio Web UI

---

## Demo 重點提示

### 核心展示
1. 輸入「我下週一要去東京出差三天」→ 展示完整規劃能力
2. 展示 JSON 計畫輸出 → Plan-and-Execute 架構
3. 多輪對話 → 記憶機制

### 技術深度問題準備
- 為什麼選擇 Hybrid Retrieval？
- Reranker 如何提升精準度？
- Plan-and-Execute vs ReAct 的差異？
- 如何處理 LLM 輸出不穩定？

### 程式碼亮點
- `src/rag/hybrid_retriever.py`：混合檢索實現
- `src/agent/planner.py`：LCEL 與 Prompt 設計
- `src/agent/agent.py`：完整 Agent 流程
