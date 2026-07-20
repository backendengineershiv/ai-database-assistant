from app.indexing.azure_search_indexer import AzureSearchIndexer
from app.indexing.schema_extractor import SchemaExtractor


def main():
    extractor = SchemaExtractor()
    documents = extractor.to_search_documents()

    indexer = AzureSearchIndexer()

    indexer.create_index()
    indexer.upload_documents(documents)

    print(f"Indexed {len(documents)} tables.")


if __name__ == "__main__":
    main()