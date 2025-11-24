"""
Hybrid Retriever - 混合檢索器（BM25 + FAISS）
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from typing import List
from langchain_core.documents import Document
from langchain_community.retrievers import BM25Retriever
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain_classic.retrievers import EnsembleRetriever

from config import BM25_WEIGHT, FAISS_WEIGHT, TOP_K_RETRIEVAL
from src.rag.loader import DocumentLoader


class HybridRetriever:
    """混合檢索器：結合 BM25 和 FAISS"""

    def __init__(self, documents: List[Document] = None):
        self.documents = documents
        self.bm25_retriever = None
        self.faiss_retriever = None
        self.ensemble_retriever = None

        if documents:
            self._build_retrievers()

    def _build_retrievers(self):
        """建立 BM25 和 FAISS 檢索器"""
        # BM25 Retriever（關鍵字檢索）
        self.bm25_retriever = BM25Retriever.from_documents(
            self.documents,
            k=TOP_K_RETRIEVAL
        )

        # FAISS Retriever（向量檢索）
        embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
        vectorstore = FAISS.from_documents(self.documents, embeddings)
        self.faiss_retriever = vectorstore.as_retriever(
            search_kwargs={"k": TOP_K_RETRIEVAL}
        )

        # Ensemble Retriever（融合）
        self.ensemble_retriever = EnsembleRetriever(
            retrievers=[self.bm25_retriever, self.faiss_retriever],
            weights=[BM25_WEIGHT, FAISS_WEIGHT]
        )

        print(f"Hybrid Retriever 建立完成")
        print(f"  - BM25 權重: {BM25_WEIGHT}")
        print(f"  - FAISS 權重: {FAISS_WEIGHT}")
        print(f"  - Top-K: {TOP_K_RETRIEVAL}")

    def retrieve(self, query: str) -> List[Document]:
        """執行混合檢索"""
        if not self.ensemble_retriever:
            raise ValueError("Retriever 尚未初始化")

        results = self.ensemble_retriever.invoke(query)
        return results

    def load_and_build(self):
        """載入文檔並建立檢索器"""
        loader = DocumentLoader()
        self.documents = loader.load_and_split()
        self._build_retrievers()
        return self


# 測試用
if __name__ == "__main__":
    # 建立檢索器
    retriever = HybridRetriever().load_and_build()

    # 測試查詢
    test_queries = [
        "東京住宿預算是多少？",
        "報銷流程",
        "上海交通"
    ]

    for query in test_queries:
        print(f"\n{'='*50}")
        print(f"查詢: {query}")
        print("="*50)

        results = retriever.retrieve(query)
        for i, doc in enumerate(results[:3], 1):
            print(f"\n[結果 {i}] {doc.metadata.get('title')}")
            print(f"內容: {doc.page_content[:150]}...")
