from httpx import AsyncClient


async def test_get_root(test_client: AsyncClient):
    response = await test_client.get("/")
    assert response.status_code == 200


async def test_get_shares_pooling(test_client: AsyncClient):
    response = await test_client.get("/components/shares_pooling")
    assert response.status_code == 200

    # CHECK THAT THE ETAG CACHE IS WORKING.
    response_cached = await test_client.get(
        "/components/shares_pooling",
        headers={"If-None-Match": response.headers["Etag"]},
    )
    assert response_cached.status_code == 304


async def test_no_if_match(test_client: AsyncClient):
    response_get = await test_client.post("/components/update_shares")
    assert response_get.status_code == 428


async def test_mid_air_collision(test_client: AsyncClient):
    response = await test_client.post(
        "/components/update_shares", headers={"if-match": "hello world"}
    )
    assert response.status_code == 412
