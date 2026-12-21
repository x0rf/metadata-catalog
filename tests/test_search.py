import pytest
from src.catalog import DataCatalog


@pytest.fixture
def sample_catalog():
    catalog = DataCatalog()
    catalog.add_source({
        'id': 'shop_db',
        'type': 'sqlite',
        'tables': [
            {
                'name': 'Customer',
                'row_count': 100,
                'columns': [
                    {'name': 'CustomerId', 'type': 'INTEGER', 'samples': [1, 2]},
                    {'name': 'Email', 'type': 'TEXT', 'pii_type': 'email', 'samples': ['a@test.ru']},
                ],
            },
            {
                'name': 'Invoice',
                'row_count': 200,
                'columns': [
                    {'name': 'InvoiceId', 'type': 'INTEGER', 'samples': [10, 20]},
                    {'name': 'Total', 'type': 'REAL', 'samples': [99.9, 150.0]},
                ],
            },
        ],
    })
    return catalog


def test_bm25_finds_exact_keyword(sample_catalog):
    results = sample_catalog.search_bm25('CustomerId', top_k=2)
    assert len(results) >= 1
    assert results[0]['table'] == 'Customer'
    assert results[0]['score'] > 0


def test_bm25_expands_russian_query_to_customer(sample_catalog):
    bm25_results = sample_catalog.search_bm25('данные о клиентах', top_k=2)
    assert len(bm25_results) >= 1
    assert any(item['table'] == 'Customer' for item in bm25_results)


def test_semantic_finds_russian_query(sample_catalog):
    sem_results = sample_catalog.search_semantic('данные о клиентах', top_k=2)
    assert len(sem_results) >= 1
    assert sem_results[0]['table'] == 'Customer'


def test_hybrid_search_combines_and_deduplicates(sample_catalog):
    response = sample_catalog.search('Customer данные о клиентах', top_k=5)
    assert response['query'] == 'Customer данные о клиентах'
    assert len(response['results']) >= 1

    top_hit = response['results'][0]
    assert top_hit['source'] == 'shop_db'
    assert top_hit['table'] == 'Customer'
    assert set(top_hit['matched_by']) == {'bm25', 'semantic'}
