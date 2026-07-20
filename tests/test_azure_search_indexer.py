from app.core import config
from app.indexing.azure_search_indexer import AzureSearchIndexer


def test_init_without_config_returns_error(monkeypatch):
    monkeypatch.setattr(config.settings, "AZURE_SEARCH_ENDPOINT", "   ")
    monkeypatch.setattr(config.settings, "AZURE_SEARCH_API_KEY", None)

    indexer = AzureSearchIndexer()

    assert indexer.client is None
    assert "configured" in indexer.error.lower()
    assert indexer.list_indexes() == []


def test_create_index_without_config_returns_none(monkeypatch):
    monkeypatch.setattr(config.settings, "AZURE_SEARCH_ENDPOINT", "   ")
    monkeypatch.setattr(config.settings, "AZURE_SEARCH_API_KEY", None)

    indexer = AzureSearchIndexer()

    assert indexer.create_index() is None
