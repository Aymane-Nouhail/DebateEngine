from typing import List, Tuple
from langchain_community.retrievers import WikipediaRetriever

# Simple retriever-based fact checker (swap for your preferred source)
class FactChecker:
    def __init__(self, top_k: int = 3):
        self.retriever = WikipediaRetriever(top_k_results=top_k, lang="en")

    def check_claim(self, claim: str) -> Tuple[str, List[str]]:
        """Return (status, evidence_snippets)."""
        try:
            docs = self.retriever.get_relevant_documents(claim)
        except Exception:
            return "unverified", []
        if not docs:
            return "unverified", []
        # Naive heuristic scoring by presence of key terms
        text = "\n".join(d.page_content for d in docs)
        if any(w in text.lower() for w in ["not", "disputed", "controversy", "false"]):
            status = "weak"
        else:
            status = "verified"
        snippets = [f"{d.metadata.get('title','(untitled)')}: {d.page_content[:240]}…" for d in docs]
        return status, snippets
