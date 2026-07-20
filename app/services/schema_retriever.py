from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from azure.search.documents.models import VectorizedQuery

from app.core.config import settings
from app.services.embedding_service import EmbeddingService


class SchemaRetriever:

    def __init__(self):
        self.embedding_service = EmbeddingService()

        self.search_client = SearchClient(
            endpoint=settings.AZURE_SEARCH_ENDPOINT,
            index_name=settings.AZURE_SEARCH_INDEX_NAME,
            credential=AzureKeyCredential(
                settings.AZURE_SEARCH_API_KEY
            ),
        )

    def retrieve(self, question: str, top_k: int = 5) -> list[str]:

        embedding = self.embedding_service.embed_text(question)

        vector_query = VectorizedQuery(
            vector=embedding,
            k_nearest_neighbors=top_k,
            fields="content_vector",
        )

        results = self.search_client.search(
            search_text=None,
            vector_queries=[vector_query],
            select=["id"],
        )

        tables = []

        for result in results:
            tables.append(
                {
                    "table": result["id"],
                    "score": result["@search.score"],
                }
            )

        if not tables:
            return []

        best_score = tables[0]["score"]

        threshold = best_score * 0.85

        return [
            table["table"]
            for table in tables
            if table["score"] >= threshold
        ]