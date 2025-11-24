"""
文檔載入器 - 載入和切分知識庫文檔
"""

import os
from typing import List
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config import CHUNK_SIZE, CHUNK_OVERLAP, KNOWLEDGE_BASE_PATH


class DocumentLoader:
    """知識庫文檔載入器"""

    def __init__(self, knowledge_base_path: str = None):
        self.knowledge_base_path = knowledge_base_path or KNOWLEDGE_BASE_PATH
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
            separators=["\n## ", "\n### ", "\n\n", "\n", " ", ""]
        )

    def load_documents(self) -> List[Document]:
        """載入所有 Markdown 文檔"""
        loader = DirectoryLoader(
            self.knowledge_base_path,
            glob="**/*.md",
            loader_cls=TextLoader,
            loader_kwargs={"encoding": "utf-8"}
        )
        documents = loader.load()
        print(f"載入了 {len(documents)} 份文檔")
        return documents

    def split_documents(self, documents: List[Document]) -> List[Document]:
        """切分文檔並增強 metadata"""
        splits = self.text_splitter.split_documents(documents)

        # 增強 metadata
        for doc in splits:
            source = doc.metadata.get("source", "")

            # 提取標題（從檔名）
            filename = os.path.basename(source)
            title = os.path.splitext(filename)[0]
            doc.metadata["title"] = title

            # 提取分類（從路徑）
            if "policies" in source:
                doc.metadata["category"] = "政策"
            elif "cities" in source:
                doc.metadata["category"] = "城市指南"
            else:
                doc.metadata["category"] = "其他"

        print(f"切分為 {len(splits)} 個文檔片段")
        return splits

    def load_and_split(self) -> List[Document]:
        """載入並切分文檔（主要入口）"""
        documents = self.load_documents()
        splits = self.split_documents(documents)
        return splits


# 測試用
if __name__ == "__main__":
    loader = DocumentLoader()
    splits = loader.load_and_split()

    print("\n--- 文檔片段範例 ---")
    if splits:
        doc = splits[0]
        print(f"標題: {doc.metadata.get('title')}")
        print(f"分類: {doc.metadata.get('category')}")
        print(f"來源: {doc.metadata.get('source')}")
        print(f"內容預覽: {doc.page_content[:200]}...")
