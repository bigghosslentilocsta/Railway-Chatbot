from dataclasses import dataclass
from typing import List, Dict, Any


@dataclass
class SearchResult:
    text: str
    metadata: Dict[str, Any]
    score: float


class LocalVectorStore:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self._model = None
        self._index = None
        self._texts: List[str] = []
        self._metas: List[Dict[str, Any]] = []

    def reset(self):
        self._index = None
        self._texts = []
        self._metas = []

    @property
    def model(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(self.model_name)
        return self._model

    def add_texts(self, texts: List[str], metadatas: List[Dict[str, Any]]):
        if not texts:
            return 0
        import numpy as np
        import faiss
        vectors = self.model.encode(texts, normalize_embeddings=True)
        vectors = np.array(vectors).astype("float32")
        if self._index is None:
            self._index = faiss.IndexFlatIP(vectors.shape[1])
        self._index.add(vectors)
        self._texts.extend(texts)
        self._metas.extend(metadatas)
        return len(texts)

    def similarity_search(self, query: str, k: int = 4) -> List[SearchResult]:
        if self._index is None:
            return []
        import numpy as np
        qvec = self.model.encode([query], normalize_embeddings=True)
        qvec = np.array(qvec).astype("float32")
        scores, indices = self._index.search(qvec, k)
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= len(self._texts):
                continue
            results.append(
                SearchResult(
                    text=self._texts[idx],
                    metadata=self._metas[idx],
                    score=float(score),
                )
            )
        return results


VECTOR_STORE = LocalVectorStore()
