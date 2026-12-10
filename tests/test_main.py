from fastapi.testclient import TestClient

from wishlist_backend import main


def test_readiness():
    response = TestClient(main.app).get("/readiness")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_database_url_is_built_from_environment():
    assert main.database_url == "mysql+aiomysql://wishlist:secret@localhost:3306/wishlist"


def test_openapi_schema_contains_all_routes():
    schema = TestClient(main.app).get("/openapi.json").json()

    assert set(schema["paths"]) == {
        "/readiness",
        "/wishes",
        "/wish",
        "/wish/{id}",
        "/wish/by_id/{id}",
        "/wish/by_name/{wish}",
    }
