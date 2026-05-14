from app.modules.rag.schemas.retrieval import RetrievalResult


class RerankingService:
    def rerank(self, query: str, results: list[RetrievalResult], weight: float) -> list[RetrievalResult]:
        query_terms = {term.lower() for term in query.split() if term.strip()}
        reranked: list[RetrievalResult] = []
        for result in results:
            content_terms = {term.lower().strip(".,:;!?()[]{}") for term in result.content.split()}
            overlap = len(query_terms & content_terms) / max(len(query_terms), 1)
            final_score = result.final_score + (overlap * weight)
            reranked.append(result.model_copy(update={"rerank_score": overlap, "final_score": final_score}))
        return sorted(reranked, key=lambda item: item.final_score, reverse=True)
