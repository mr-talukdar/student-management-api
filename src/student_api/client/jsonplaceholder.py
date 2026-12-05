import httpx


def create_http_client(limits: httpx.Limits, timeout: int) -> httpx.AsyncClient:

    client = httpx.AsyncClient(
        base_url="https://jsonplaceholder.typicode.com", limits=limits, timeout=timeout
    )
    return client
