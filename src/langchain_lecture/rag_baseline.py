"""Unit 03·05·06에서 공통으로 재사용하는 프레시마켓 이용가이드 PDF 로더·메타데이터 태깅·Chroma 색인 유틸리티.

Unit 03에서는 이 과정의 내부 단계를 직접 구현하며 배우고,
Unit 05(LangGraph)와 Unit 06(LangSmith 평가)에서는 중복 구현 없이 동일한 색인 규격을 호출해 실험합니다.
"""

from collections import Counter
import json
import math
from pathlib import Path
import re
from typing import List

import faiss
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
import numpy as np
from pypdf import PdfReader

from langchain_lecture import get_data_dir, load_course_env

MANUAL_METADATA = {
    "freshmarket_p100_guide_v1.pdf": {
        "doc_title": "프레시마켓 프레시패스 P100 이용가이드",
        "product_model": "P100",
        "model_group": "P형",
        "version": "v1.0",
        "published_at": "2025-03",
        "is_latest": False,
    },
    "freshmarket_p100_guide_v2.pdf": {
        "doc_title": "프레시마켓 프레시패스 P100 이용가이드",
        "product_model": "P100",
        "model_group": "P형",
        "version": "v2.0",
        "published_at": "2026-09",
        "is_latest": True,
    },
    "freshmarket_b200_guide_v2.pdf": {
        "doc_title": "프레시마켓 일반택배 베이직 B200 이용가이드",
        "product_model": "B200",
        "model_group": "B형",
        "version": "v2.0",
        "published_at": "2026-09",
        "is_latest": True,
    },
}


def load_manual_pages(filenames: List[str] | None = None) -> List[Document]:
    """data/docs/ 내 이용가이드 PDF를 읽어 문서명·모델·판본·1-기반 쪽수(page_num) 메타데이터를 부여합니다."""
    docs_dir = get_data_dir() / "docs"
    targets = filenames or list(MANUAL_METADATA.keys())
    all_pages: List[Document] = []

    for fname in targets:
        pdf_path = docs_dir / fname
        reader = PdfReader(str(pdf_path))
        raw_meta = reader.metadata or {}
        pdf_header_meta: dict[str, str] = {}
        for raw_key, raw_val in raw_meta.items():
            clean_key = str(raw_key).lstrip("/").lower()
            if clean_key in ("creationdate", "moddate"):
                continue
            pdf_header_meta[clean_key] = str(raw_val) if raw_val is not None else ""
        for std_key in ("producer", "creator", "author", "title", "subject", "trapped", "keywords"):
            pdf_header_meta.setdefault(std_key, "")

        creation_dt = getattr(raw_meta, "creation_date", None)
        if creation_dt is not None:
            pdf_header_meta["creationdate"] = creation_dt.isoformat()
        elif "/CreationDate" in raw_meta:
            val = raw_meta.get("/CreationDate")
            pdf_header_meta["creationdate"] = str(val) if val is not None else ""

        mod_dt = getattr(raw_meta, "modification_date", None)
        if mod_dt is not None:
            pdf_header_meta["moddate"] = mod_dt.isoformat()
        elif "/ModDate" in raw_meta:
            val = raw_meta.get("/ModDate")
            pdf_header_meta["moddate"] = str(val) if val is not None else ""

        total_pages = len(reader.pages)
        page_labels = [str(lbl) for lbl in list(reader.page_labels)]
        meta_info = MANUAL_METADATA.get(
            fname,
            {"doc_title": fname, "product_model": "ETC", "version": "v1.0", "is_latest": True},
        )
        for page_zero, page in enumerate(reader.pages):
            page_label = page_labels[page_zero] if page_zero < len(page_labels) else str(page_zero + 1)
            all_pages.append(
                Document(
                    page_content=page.extract_text() or "",
                    metadata={
                        **pdf_header_meta,
                        "source": str(pdf_path),
                        "total_pages": total_pages,
                        "page": page_zero,
                        "page_label": page_label,
                        "source_file": fname,
                        "doc_title": meta_info["doc_title"],
                        "product_model": meta_info["product_model"],
                        "model_group": meta_info.get("model_group", ""),
                        "version": meta_info["version"],
                        "published_at": meta_info.get("published_at", ""),
                        "is_latest": meta_info["is_latest"],
                        "page_num": page_zero + 1,
                    },
                )
            )
    return all_pages


def split_manual_pages(
    pages: List[Document],
    chunk_size: int = 420,
    chunk_overlap: int = 90,
) -> List[Document]:
    """쪽수·판본 메타데이터를 보존하면서 청크로 분할하고 고유 chunk_id를 부여합니다."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(pages)
    for idx, ch in enumerate(chunks):
        src = ch.metadata.get("source_file", "doc").replace(".pdf", "")
        ver = ch.metadata.get("version", "v0")
        pg = ch.metadata.get("page_num", 1)
        ch.metadata["chunk_id"] = f"{src}_{ver}_p{pg}_c{idx:03d}"
    return chunks


def get_manual_vectorstore(
    persist_name: str = "chroma_shared_guides_v1",
    chunk_size: int = 420,
    chunk_overlap: int = 90,
    reset: bool = False,
) -> Chroma:
    """격리된 persist_name 폴더에 Chroma 색인을 생성하거나 재사용합니다."""
    load_course_env()
    persist_dir: Path = get_data_dir() / persist_name
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

    if persist_dir.exists() and not reset:
        existing = Chroma(
            collection_name="freshmarket_guides",
            embedding_function=embeddings,
            persist_directory=str(persist_dir),
        )
        if len(existing.get()["ids"]) > 0:
            return existing

    pages = load_manual_pages()
    chunks = split_manual_pages(pages, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    return Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name="freshmarket_guides",
        persist_directory=str(persist_dir),
    )


def format_docs_with_citations(docs: List[Document]) -> str:
    """검색된 문단을 모델이 판본과 쪽수를 명확히 읽을 수 있는 문자열로 포매팅합니다."""
    blocks = []
    for i, d in enumerate(docs, 1):
        m = d.metadata
        header = (
            f"[근거 {i}] 문서={m.get('source_file')} | 모델={m.get('product_model')} "
            f"| 판본={m.get('version')} | {m.get('page_num')}쪽 | ID={m.get('chunk_id')}"
        )
        blocks.append(f"{header}\n{d.page_content.strip()}")
    return "\n\n".join(blocks)


# =============================================================================
# Unit 03 검색 확장 보조 유틸리티 (10강 NativeFAISSStore · 13b~14강 BM25 & RRF)
# =============================================================================

TOKEN_PATTERN = re.compile(
    r"제\d+조(?:의\d+)?|\d+(?:,\d{3})*(?:항|호|쪽|일|년|월|시간|원|%)|[A-Za-z0-9]+(?:[-/.][A-Za-z0-9]+)*|[가-힣]+"
)


def tokenize_ko_en(text: str) -> List[str]:
    """조항 번호(제4조, 제4조의2)·단위·고유 코드를 보존하며 한글 조사를 가볍게 제거합니다."""
    raw = TOKEN_PATTERN.findall(text.lower())
    stripped = [
        re.sub(r"(은|는|이|가|을|를|의|에|에서|로|으로|과|와|도|만|까지|부터)$", "", t) or t
        for t in raw
    ]
    return [t for t in stripped if len(t) >= 2 or t.isdigit()]


class SimpleBM25Retriever:
    """한국어 조항·영숫자 코드를 보존하는 교육용 경량 Okapi BM25 검색기."""

    def __init__(self, docs: List[Document], k1: float = 1.5, b: float = 0.75):
        self.docs, self.k1, self.b = docs, k1, b
        doc_tokens = [tokenize_ko_en(d.page_content) for d in docs]
        self.doc_freqs = [Counter(toks) for toks in doc_tokens]
        self.doc_lens = [len(toks) for toks in doc_tokens]
        self.avgdl = sum(self.doc_lens) / max(len(docs), 1)
        df = Counter(tok for toks in doc_tokens for tok in set(toks))
        self.idf = {t: math.log(1 + (len(docs) - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def search_with_score(
        self,
        query: str,
        k: int = 10,
        allowed_ids: set[str] | None = None,
    ) -> List[tuple[Document, float]]:
        q_tokens, scored = tokenize_ko_en(query), []
        for idx, tf_map in enumerate(self.doc_freqs):
            doc = self.docs[idx]
            if allowed_ids is not None and doc.metadata.get("chunk_id") not in allowed_ids:
                continue
            dl, score = self.doc_lens[idx], 0.0
            for qt in q_tokens:
                tf = tf_map.get(qt, 0)
                if tf > 0:
                    denom = tf + self.k1 * (1 - self.b + self.b * dl / self.avgdl)
                    score += self.idf.get(qt, 0.0) * (tf * (self.k1 + 1)) / denom
            if score > 0:
                scored.append((doc, score))
        scored.sort(key=lambda x: (-x[1], str(x[0].metadata.get("chunk_id", ""))))
        return scored[:k]

    def search(
        self,
        query: str,
        k: int = 10,
        allowed_ids: set[str] | None = None,
    ) -> List[Document]:
        return [d for d, _ in self.search_with_score(query, k=k, allowed_ids=allowed_ids)]


def reciprocal_rank_fusion(
    ranked_lists: List[List[Document]],
    weights: List[float] | None = None,
    rrf_k: int = 60,
) -> List[tuple[Document, float]]:
    """여러 검색기의 순위 리스트를 RRF 공식 w / (rrf_k + rank)로 안전하게 융합합니다."""
    weights = weights or [1.0] * len(ranked_lists)
    fused_scores: dict[str, float] = {}
    doc_map: dict[str, Document] = {}
    for docs, w in zip(ranked_lists, weights):
        for rank, doc in enumerate(docs, start=1):
            cid = str(doc.metadata["chunk_id"])
            doc_map[cid] = doc
            fused_scores[cid] = fused_scores.get(cid, 0.0) + w * (1.0 / (rrf_k + rank))
    ordered = sorted(fused_scores.items(), key=lambda x: (-x[1], x[0]))
    return [(doc_map[cid], sc) for cid, sc in ordered]


class NativeFAISSStore:
    """pickle 의존성 없이 faiss.IndexFlatL2 + JSON으로 동작하는 안전한 로컬 벡터 스토어."""

    def __init__(self, index: faiss.IndexFlatL2, docs: List[Document], embeddings: OpenAIEmbeddings):
        self.index = index
        self.docs = docs
        self.embeddings = embeddings

    @classmethod
    def from_embeddings(
        cls,
        texts: List[str],
        vectors: List[List[float]],
        metadatas: List[dict],
        embeddings: OpenAIEmbeddings,
    ) -> "NativeFAISSStore":
        mat = np.asarray(vectors, dtype=np.float32)
        index = faiss.IndexFlatL2(mat.shape[1])
        index.add(mat)
        docs = [Document(page_content=t, metadata=dict(m)) for t, m in zip(texts, metadatas)]
        return cls(index=index, docs=docs, embeddings=embeddings)

    def save_local(self, folder: Path) -> None:
        folder.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self.index, str(folder / "index.faiss"))
        payload = [{"page_content": d.page_content, "metadata": d.metadata} for d in self.docs]
        (folder / "docstore.json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    @classmethod
    def load_local(cls, folder: Path, embeddings: OpenAIEmbeddings) -> "NativeFAISSStore":
        index = faiss.read_index(str(folder / "index.faiss"))
        payload = json.loads((folder / "docstore.json").read_text(encoding="utf-8"))
        docs = [Document(page_content=row["page_content"], metadata=row["metadata"]) for row in payload]
        return cls(index=index, docs=docs, embeddings=embeddings)

    def similarity_search_with_score_by_vector(
        self,
        query_vec: List[float],
        k: int = 4,
        fetch_k: int | None = None,
        filter: dict | None = None,
    ) -> List[tuple[Document, float]]:
        cand_k = min(fetch_k or (k if filter is None else max(k * 4, k)), self.index.ntotal)
        q = np.asarray([query_vec], dtype=np.float32)
        distances, indices = self.index.search(q, cand_k)
        out: List[tuple[Document, float]] = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx < 0:
                continue
            doc = self.docs[int(idx)]
            if filter and not all(doc.metadata.get(fk) == fv for fk, fv in filter.items()):
                continue
            out.append((doc, float(dist)))
            if len(out) >= k:
                break
        return out

    def similarity_search_with_score(
        self,
        query: str,
        k: int = 4,
        fetch_k: int = 12,
        filter: dict | None = None,
    ) -> List[tuple[Document, float]]:
        qv = self.embeddings.embed_query(query)
        return self.similarity_search_with_score_by_vector(qv, k=k, fetch_k=fetch_k, filter=filter)

    def similarity_search(
        self,
        query: str,
        k: int = 4,
        fetch_k: int = 12,
        filter: dict | None = None,
    ) -> List[Document]:
        return [d for d, _ in self.similarity_search_with_score(query, k=k, fetch_k=fetch_k, filter=filter)]
