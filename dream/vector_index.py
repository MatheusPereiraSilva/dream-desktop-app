from typing import List
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from dream.episodic_unit import EpisodicUnit


class VectorIndex:
    """
    Local vector index for semantic retrieval of episodic memories.
    Falls back to lightweight text matching if embeddings are unavailable.
    """

    def __init__(
        self,
        model_name: str | None = "all-MiniLM-L6-v2",
        embedding_dim: int = 384,
        top_k: int = 5,
    ) -> None:
        self.embedding_dim = embedding_dim
        self.top_k = top_k
        self._episodic_units: List[EpisodicUnit] = []

        self.model = None
        self.index = faiss.IndexFlatL2(self.embedding_dim)

        if model_name is None:
            return

        try:
            self.model = SentenceTransformer(model_name)
        except Exception:
            self.model = None

    def add(self, episodic_unit: EpisodicUnit) -> None:
        """
        Add an episodic unit to the index.
        """
        if not episodic_unit.summary:
            return

        self._episodic_units = [
            unit for unit in self._episodic_units
            if unit.id != episodic_unit.id
        ]

        if self.model is None:
            self._episodic_units.append(episodic_unit)
            return

        if episodic_unit.embedding is None:
            episodic_unit.embedding = self._encode(episodic_unit.summary)

        vector = np.array([episodic_unit.embedding]).astype("float32")
        self._episodic_units.append(episodic_unit)
        self._rebuild_index()

    def search(self, query: str) -> List[EpisodicUnit]:
        """
        Search for episodic units semantically similar to the query.
        """
        if not self._episodic_units:
            return []

        if self.model is None:
            query_tokens = {
                token.strip(" ,;:-.!?")
                for token in query.lower().split()
                if len(token) > 2
            }
            scored: list[tuple[int, EpisodicUnit]] = []

            for unit in self._episodic_units:
                haystack = f"{unit.summary} {unit.topic or ''}".lower()
                score = sum(1 for token in query_tokens if token in haystack)
                if score > 0:
                    scored.append((score, unit))

            scored.sort(key=lambda item: item[0], reverse=True)
            return [unit for _, unit in scored[:self.top_k]]

        query_vector = np.array([self._encode(query)]).astype("float32")
        distances, indices = self.index.search(query_vector, self.top_k)

        results: List[EpisodicUnit] = []
        for idx in indices[0]:
            if idx < len(self._episodic_units):
                results.append(self._episodic_units[idx])

        return results

    def _encode(self, text: str) -> List[float]:
        """
        Generate an embedding vector for the given text.
        """
        return self.model.encode(text, normalize_embeddings=True).tolist()

    def _rebuild_index(self) -> None:
        self.index = faiss.IndexFlatL2(self.embedding_dim)
        if not self._episodic_units:
            return

        vectors = np.array([
            unit.embedding for unit in self._episodic_units
            if unit.embedding is not None
        ]).astype("float32")

        if len(vectors) > 0:
            self.index.add(vectors)
