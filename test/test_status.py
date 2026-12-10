def create_service(client, admin_header, name="A"):
    response = client.post(
        "/services",
        json={"name": name, "description": "d", "url": "http://x.com"},
        headers=admin_header,
    )
    return response.json()["id"]


def add_checks(client, admin_header, service_id, results):
    for is_up in results:
        client.post(
            f"/services/{service_id}/health_checks",
            json={"is_up": is_up},
            headers=admin_header,
        )


def status_of(client, service_id):
    for item in client.get("/status").json()["services"]:
        if item["id"] == service_id:
            return item["current_status"]


def test_status_unknown_without_checks(client, admin_header):
    service_id = create_service(client, admin_header)
    assert status_of(client, service_id) == "unknown"


def test_status_operational_after_up_check(client, admin_header):
    service_id = create_service(client, admin_header)
    add_checks(client, admin_header, service_id, [True])
    assert status_of(client, service_id) == "operational"


def test_status_down_after_down_check(client, admin_header):
    service_id = create_service(client, admin_header)
    add_checks(client, admin_header, service_id, [False])
    assert status_of(client, service_id) == "down"


def test_latest_check_decides(client, admin_header):
    service_id = create_service(client, admin_header)
    add_checks(client, admin_header, service_id, [True, False])
    assert status_of(client, service_id) == "down"


def test_services_are_independent(client, admin_header):
    first = create_service(client, admin_header, "A")
    second = create_service(client, admin_header, "B")
    add_checks(client, admin_header, first, [True])
    assert status_of(client, first) == "operational"
    assert status_of(client, second) == "unknown"
