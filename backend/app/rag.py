"""Small local lexical retriever for the company Markdown knowledge base."""
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class CompanyRetriever:
    def __init__(self, docs_dir: Path):
        self.paths = sorted(docs_dir.glob("*.md"))
        self.texts = [p.read_text(encoding="utf-8") for p in self.paths]
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), strip_accents="unicode")
        self.matrix = self.vectorizer.fit_transform(self.texts) if self.texts else None

    def search(self, query: str, k: int = 3) -> list[dict[str, str | float]]:
        if self.matrix is None:
            return []
        scores = cosine_similarity(self.vectorizer.transform([query]), self.matrix)[0]
        ranked = scores.argsort()[::-1][:k]
        return [
            {"source": self.paths[i].name, "content": self.texts[i][:5000], "score": float(scores[i])}
            for i in ranked if scores[i] > 0
        ]


retriever = CompanyRetriever(Path(__file__).resolve().parents[1] / "data" / "company")
