from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from src.core.schemas import Claim, Evidence


@dataclass
class RetrievalResult:
    evidence: list[Evidence]
    query: str
    metadata: dict = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class EvidenceRetriever(ABC):
    @abstractmethod
    def retrieve(self, claim: Claim, top_k: int = 5) -> RetrievalResult:
        pass

    @abstractmethod
    def retrieve_batch(self, claims: list[Claim], top_k: int = 5) -> list[RetrievalResult]:
        pass


class LocalCorpusRetriever(EvidenceRetriever):
    def __init__(self, corpus_path: str | None = None):
        self.corpus = self._load_corpus(corpus_path) if corpus_path else self._default_corpus()
        self._index = self._build_index()

    def _default_corpus(self) -> list[dict]:
        return [
            {
                "id": "doc_1",
                "source": "wikipedia",
                "title": "Python Programming Language",
                "text": "Python is a high-level, interpreted programming language created by Guido van Rossum and first released in 1991. It emphasizes code readability with significant indentation.",
            },
            {
                "id": "doc_2",
                "source": "wikipedia",
                "title": "Machine Learning",
                "text": "Machine learning is a field of study in artificial intelligence concerned with the development of algorithms that can learn from and make predictions on data. It was coined by Arthur Samuel in 1959.",
            },
            {
                "id": "doc_3",
                "source": "wikipedia",
                "title": "Neural Networks",
                "text": "A neural network is a series of algorithms that endeavors to recognize underlying relationships in a set of data through a process that mimics the way the human brain operates. The first neural network was the Perceptron, invented by Frank Rosenblatt in 1958.",
            },
            {
                "id": "doc_4",
                "source": "wikipedia",
                "title": "Guido van Rossum",
                "text": "Guido van Rossum is a Dutch programmer best known as the creator of the Python programming language. He was born on 31 January 1956 in the Netherlands.",
            },
            {
                "id": "doc_5",
                "source": "wikipedia",
                "title": "Artificial Intelligence History",
                "text": "The term 'artificial intelligence' was coined by John McCarthy in 1956 at the Dartmouth Conference. The field has experienced several waves of optimism followed by disappointment known as AI winters.",
            },
            {
                "id": "doc_6",
                "source": "wikipedia",
                "title": "Deep Learning",
                "text": "Deep learning is a subset of machine learning based on artificial neural networks with representation learning. It became practical with the advent of GPUs and large datasets in the 2010s.",
            },
            {
                "id": "doc_7",
                "source": "official_docs",
                "title": "Python 3.12 Release Notes",
                "text": "Python 3.12 was released on October 2, 2023. It includes performance improvements, new syntax features like f-string improvements, and better error messages.",
            },
            {
                "id": "doc_8",
                "source": "official_docs",
                "title": "PyTorch Documentation",
                "text": "PyTorch is an open source machine learning framework developed by Facebook's AI Research lab. It provides tensor computation with strong GPU acceleration.",
            },
        ]

    def _load_corpus(self, path: str) -> list[dict]:
        import json
        with open(path) as f:
            return json.load(f)

    def _build_index(self) -> dict:
        index = {}
        for doc in self.corpus:
            words = set(doc["text"].lower().split())
            for word in words:
                if word not in index:
                    index[word] = []
                index[word].append(doc["id"])
        return index

    def _score_document(self, claim_text: str, doc: dict) -> float:
        claim_words = set(claim_text.lower().split())
        doc_words = set(doc["text"].lower().split())
        if not claim_words:
            return 0.0
        overlap = len(claim_words & doc_words)
        return overlap / len(claim_words)

    def retrieve(self, claim: Claim, top_k: int = 5) -> RetrievalResult:
        claim_words = set(claim.text.lower().split())
        candidate_ids = set()
        for word in claim_words:
            if word in self._index:
                candidate_ids.update(self._index[word])

        scored = []
        for doc_id in candidate_ids:
            doc = next((d for d in self.corpus if d["id"] == doc_id), None)
            if doc:
                score = self._score_document(claim.text, doc)
                scored.append((score, doc))

        scored.sort(key=lambda x: x[0], reverse=True)
        top_docs = scored[:top_k]

        evidence = []
        for i, (score, doc) in enumerate(top_docs):
            evidence.append(Evidence(
                id=f"ev_{claim.id}_{i}",
                text=doc["text"],
                source=doc["source"],
                doc_id=doc["id"],
                retrieval_score=score,
                metadata={"title": doc.get("title", "")},
            ))

        return RetrievalResult(
            evidence=evidence,
            query=claim.text,
            metadata={"claim_id": claim.id, "candidates": len(candidate_ids)},
        )

    def retrieve_batch(self, claims: list[Claim], top_k: int = 5) -> list[RetrievalResult]:
        return [self.retrieve(claim, top_k) for claim in claims]


def get_retriever(retriever_type: str = "local", **kwargs) -> EvidenceRetriever:
    if retriever_type == "local":
        return LocalCorpusRetriever(kwargs.get("corpus_path"))
    raise ValueError(f"Unknown retriever type: {retriever_type}")
