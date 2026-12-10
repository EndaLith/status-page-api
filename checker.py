import os
import time

import httpx
from dotenv import load_dotenv


def probe(url: str, timeout: float = 5.0):

    start = time.perf_counter()
    try:
        response = httpx.get(url, timeout=timeout)
    except httpx.HTTPError as error:
        return False, None, str(error)
    elapsed_ms = int((time.perf_counter() - start) * 1000)
    if response.status_code >= 400:
        return False, elapsed_ms, f"HTTP {response.status_code}"
    return True, elapsed_ms, None


load_dotenv()

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")


def get_token() -> str:
    response = httpx.post(
        f"{API_URL}/auth/login",
        data={
            "username": os.getenv("CHECKER_USERNAME"),
            "password": os.getenv("CHECKER_PASSWORD"),
        },
    )
    response.raise_for_status()
    return response.json()["access_token"]


def get_services() -> list[dict]:
    response = httpx.get(f"{API_URL}/services")
    response.raise_for_status()
    return response.json()


def send_check(
    service_id: int,
    token: str,
    is_up: bool,
    response_ms: int | None,
    message: str | None,
) -> dict:
    response = httpx.post(
        f"{API_URL}/services/{service_id}/health_checks",
        headers={"Authorization": f"Bearer {token}"},
        json={"is_up": is_up, "response_ms": response_ms, "message": message},
    )
    response.raise_for_status()
    return response.json()


def check_all() -> None:
    token = get_token()
    services = get_services()
    for service in services:
        is_up, elapsed_ms, message = probe(service["url"])
        try:
            send_check(
                service["id"],
                token,
                is_up,
                elapsed_ms,
                message,
            )
        except httpx.HTTPError as exc:
            print(f"{service['name']}: failed to send ({exc})")
            continue
        print(f"{service['name']}: {'up' if is_up else 'down'}")


if __name__ == "__main__":
    while True:
        try:
            check_all()
        except Exception as exc:  # noqa: BLE001 - a failed run must not stop the loop
            print(f"run failed: {exc}")
        time.sleep(300)
