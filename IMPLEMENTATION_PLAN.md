# 企業差旅智能助手 - 實作步驟

## 總覽

共分 **6 個階段**，建議按順序實作，每個階段都可獨立測試。

---

## 階段 1：環境與基礎設置（1-1.5 小時）

### 1.1 安裝依賴
```bash
pip install langchain langchain-openai langchain-community langchain-classic
pip install faiss-cpu rank-bm25
pip install sentence-transformers  # 本地 Reranker
pip install python-dateutil requests
pip install python-dotenv
```

### 1.2 建立專案結構
```bash
mkdir -p src/{rag,tools,agent}
mkdir -p knowledge_base/{policies,cities}
touch src/__init__.py src/rag/__init__.py src/tools/__init__.py src/agent/__init__.py
touch .env config.py main.py requirements.txt
```

### 1.3 設定環境變數
```bash
# .env
OPENAI_API_KEY=your_key_here
```

### 1.4 準備知識庫文檔
- 建立 3-5 份 Markdown 文檔
- 內容：差旅政策、費用標準、城市指南

### 完成標準
- [ ] 所有套件安裝成功
- [ ] 目錄結構建立完成
- [ ] API Key 設定完成
- [ ] 至少 3 份文檔準備好

---

## 階段 2：進階 RAG 層（3-4 小時）

### 2.1 文檔載入器 `src/rag/loader.py`
- DirectoryLoader 載入 MD 文件
- RecursiveCharacterTextSplitter 切分
  - chunk_size=1000
  - chunk_overlap=200
- 添加 metadata（來源、標題）

### 2.2 Hybrid Retriever `src/rag/hybrid_retriever.py`
- BM25Retriever（關鍵字檢索）
- FAISS Retriever（向量檢索）
- EnsembleRetriever 融合
  - weights=[0.4, 0.6]

### 2.3 Reranker `src/rag/reranker.py`
- 使用 CrossEncoder
- 模型：`BAAI/bge-reranker-base`
- Top-10 → Top-3

### 2.4 整合測試
```python
# 測試查詢
query = "東京住宿預算是多少？"
results = rag_chain.invoke(query)
print(results)
```

### 完成標準
- [ ] 文檔成功載入和切分
- [ ] BM25 + FAISS 檢索正常
- [ ] Reranker 重排序有效
- [ ] 測試查詢返回相關結果

---

## 階段 3：工具層（2-3 小時）

### 3.1 RAG 查詢工具 `src/tools/rag_tool.py`
- 調用階段 2 的 RAG
- 返回檢索到的政策文檔

### 3.2 航班查詢工具 `src/tools/flight_tool.py`
- 輸入：目的地、日期、預算
- 模擬返回航班資料（Mock Data）

### 3.3 天氣查詢工具 `src/tools/weather_tool.py`
- 輸入：城市名稱
- 模擬返回天氣預報

### 3.4 匯率查詢工具 `src/tools/exchange_tool.py`
- 輸入：來源貨幣、目標貨幣、金額
- 使用 tw.rter.info API 獲取即時匯率

### 3.5 費用計算工具 `src/tools/calculator_tool.py`
- 輸入：費用明細 JSON
- 計算總費用 + 合規檢查

### 3.6 日期解析工具 `src/tools/date_tool.py`
- 使用 `python-dateutil` + 自訂中文日期解析
- 「下週一」、「三天後」→ 具體日期

### 完成標準
- [ ] 每個工具獨立測試通過
- [ ] 工具輸入輸出格式一致
- [ ] 錯誤處理完善

---

## 階段 4：Plan-and-Execute Agent（3-4 小時）

### 4.1 Planner `src/agent/planner.py`
- 分析用戶需求
- 輸出執行步驟（JSON 格式）
- Prompt 設計重點：
  - 明確輸出格式
  - 包含可用工具列表
  - 考慮對話歷史

### 4.2 Executor `src/agent/executor.py`
- 解析 Planner 輸出
- 逐步調用對應工具
- 收集每步結果

### 4.3 Synthesizer `src/agent/synthesizer.py`
- 整合所有執行結果
- 生成結構化報告
- 格式化輸出（行程表、費用明細）

### 4.4 主 Agent `src/agent/agent.py`
- 串接 Planner → Executor → Synthesizer
- 使用 `trim_messages` 管理對話記憶（LangChain v1 新方式）
- 處理多輪對話

### 完成標準
- [ ] Planner 輸出有效的執行計畫
- [ ] Executor 正確調用工具
- [ ] Synthesizer 生成完整報告
- [ ] 多輪對話記憶正常

---

## 階段 5：Streaming 輸出（1.5-2 小時）

### 5.1 Planner Streaming
- 展示規劃思考過程

### 5.2 Executor Streaming
- 展示每步執行進度
- 顯示工具調用狀態

### 5.3 Synthesizer Streaming
- 逐步輸出最終報告

### 完成標準
- [ ] 三個階段都支援 Streaming
- [ ] 輸出流暢、無卡頓
- [ ] 用戶體驗良好

---

## 階段 6：整合測試與優化（2-3 小時）

### 6.1 端到端測試
- 測試場景 1：完整差旅規劃
- 測試場景 2：多輪對話
- 測試場景 3：RAG 精準度

### 6.2 錯誤處理
- 工具調用失敗處理
- API 超時處理
- 無效輸入處理

### 6.3 效能優化
- RAG 檢索速度
- 減少不必要的 LLM 調用

### 6.4 Demo 準備
- 準備測試數據
- 準備說明話術
- （可選）錄製 Demo 影片

### 完成標準
- [ ] 所有測試場景通過
- [ ] 錯誤處理完善
- [ ] Demo 流程順暢

---

## 時間估算

| 階段 | 內容 | 預估時間 |
|------|------|----------|
| 1 | 環境與基礎設置 | 1-1.5h |
| 2 | 進階 RAG 層 | 3-4h |
| 3 | 工具層 | 2-3h |
| 4 | Plan-and-Execute Agent | 3-4h |
| 5 | Streaming 輸出 | 1.5-2h |
| 6 | 整合測試與優化 | 2-3h |
| **總計** | | **13-17.5h** |

---

## 實作順序建議

```
優先級排序：

1. 階段 2（RAG）- 核心功能，必須先完成
2. 階段 3（工具）- Agent 依賴工具
3. 階段 4（Agent）- 主要邏輯
4. 階段 1（環境）- 可以邊做邊補
5. 階段 6（測試）- 持續進行
6. 階段 5（Streaming）- 最後加入，錦上添花
```

---

## 風險與備案

### 風險 1：RAG 效果不佳
- **備案**：調整 chunk_size、weights 權重
- **簡化**：先不用 Reranker，確保基本功能

### 風險 2：Plan-and-Execute 輸出不穩定
- **備案**：加強 Prompt 約束
- **簡化**：固定執行步驟，減少 LLM 決策

### 風險 3：時間不足
- **優先保證**：RAG + 3 個核心工具 + 基本 Agent
- **可捨棄**：Streaming、部分工具

---

## 快速開始

```bash
# 1. 進入專案目錄
cd /home/ubuntu/workspace/enterprise_travel_agent

# 2. 建立虛擬環境
python -m venv venv
source venv/bin/activate

# 3. 安裝依賴
pip install -r requirements.txt

# 4. 設定環境變數
cp .env.example .env
# 編輯 .env 填入 API Key

# 5. 開始實作階段 2（RAG）
```
