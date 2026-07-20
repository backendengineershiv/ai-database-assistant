try:
    from azure.core.credentials import AzureKeyCredential
    from azure.search.documents import SearchClient
    from azure.search.documents.indexes import SearchIndexClient
except ImportError:  # pragma: no cover - depends on environment
    AzureKeyCredential = None
    SearchClient = None
    SearchIndexClient = None

from azure.search.documents.indexes.models import (
    SearchField,
    SearchFieldDataType,
    SearchIndex,
    SearchableField,
    SimpleField,
    VectorSearch,
    HnswAlgorithmConfiguration,
    VectorSearchProfile,
)

from app.core.config import settings
from app.services.embedding_service import EmbeddingService


class AzureSearchIndexer:

    def __init__(self):
        self.client = None
        self.error = None
        self.endpoint = None
        self.api_key = None

        endpoint = str(settings.AZURE_SEARCH_ENDPOINT or "").strip()
        api_key = str(settings.AZURE_SEARCH_API_KEY or "").strip()

        if not endpoint or not api_key:
            self.error = (
                "Azure Search is not configured. "
                "Set AZURE_SEARCH_ENDPOINT and AZURE_SEARCH_API_KEY."
            )
            return

        if (
            AzureKeyCredential is None
            or SearchIndexClient is None
            or SearchClient is None
        ):
            self.error = (
                "Azure Search SDK is not installed. "
                "Install azure-search-documents."
            )
            return

        self.endpoint = endpoint
        self.api_key = api_key

        self.client = SearchIndexClient(
            endpoint=self.endpoint,
            credential=AzureKeyCredential(self.api_key),
        )

    def list_indexes(self):
        if self.client is None:
            return []

        return [index.name for index in self.client.list_indexes()]

    def create_index(self):
        if self.client is None:
            return None

        index = SearchIndex(
            name=settings.AZURE_SEARCH_INDEX_NAME,
            fields=[
                SimpleField(
                    name="id",
                    type=SearchFieldDataType.String,
                    key=True,
                ),
                SearchableField(
                    name="schema_text",
                    type=SearchFieldDataType.String,
                ),
                SearchField(
                    name="content_vector",
                    type=SearchFieldDataType.Collection(
                        SearchFieldDataType.Single
                    ),
                    searchable=True,
                    vector_search_dimensions=3072,
                    vector_search_profile_name="vector-profile",
                ),
            ],
            vector_search=VectorSearch(
                algorithms=[
                    HnswAlgorithmConfiguration(
                        name="hnsw-config"
                    )
                ],
                profiles=[
                    VectorSearchProfile(
                        name="vector-profile",
                        algorithm_configuration_name="hnsw-config",
                    )
                ],
            ),
        )

        self.client.create_or_update_index(index)

    def get_search_client(self):
        if AzureKeyCredential is None or SearchClient is None:
            raise RuntimeError("Azure Search SDK is not installed. Install azure-search-documents.")

        endpoint = str(self.endpoint or "").strip()
        api_key = str(self.api_key or "").strip()
        index_name = str(settings.AZURE_SEARCH_INDEX_NAME or "").strip()

        if not endpoint or not api_key or not index_name:
            raise RuntimeError(
                "Azure Search is not configured. Set AZURE_SEARCH_ENDPOINT, "
                "AZURE_SEARCH_API_KEY, and AZURE_SEARCH_INDEX_NAME."
            )

        return SearchClient(
            endpoint=endpoint,
            index_name=index_name,
            credential=AzureKeyCredential(api_key),
        )

    def upload_documents(self, documents):
        """
        Generate embeddings and upload schema documents to Azure AI Search.
        """

        search_client = self.get_search_client()
        embedding_service = EmbeddingService()

        upload_docs = []

        for doc in documents:
            vector = embedding_service.embed_text(doc["schema_text"])

            upload_docs.append(
                {
                    "id": doc["id"],
                    "schema_text": doc["schema_text"],
                    "content_vector": vector,
                }
            )

        result = search_client.upload_documents(upload_docs)

        success_count = sum(
            1 for item in result if item.succeeded
        )

        print(
            f"Successfully indexed {success_count} documents."
        )

        return result