from langchain_openai import AzureOpenAIEmbeddings

from app.core.config import settings


class EmbeddingService:

    def __init__(self):
        self.embeddings = AzureOpenAIEmbeddings(
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
            api_key=settings.AZURE_OPENAI_API_KEY,
            api_version=settings.AZURE_OPENAI_API_VERSION,
            azure_deployment=settings.AZURE_OPENAI_EMBEDDING_DEPLOYMENT,
        )

    def embed_text(self, text: str) -> list[float]:
        return self.embeddings.embed_query(text)