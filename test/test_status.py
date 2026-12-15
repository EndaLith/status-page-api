from conftest import engine
from sqlalchemy import event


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


def test_status_page_shape(client):
    body = client.get("/status").json()

    assert set(body) == {
        "overall",
        "services",
        "active_incidents",
        "upcoming_maintenance",
    }
    assert isinstance(body["services"], list)
    assert isinstance(body["active_incidents"], list)
    assert isinstance(body["upcoming_maintenance"], list)


def test_overall_is_worst_status(client, admin_header):
    up_id = create_service(client, admin_header, name="Up")
    down_id = create_service(client, admin_header, name="Down")
    add_checks(client, admin_header, up_id, [True])
    add_checks(client, admin_header, down_id, [False])

    assert client.get("/status").json()["overall"] == "down"


def test_active_incident_appears_on_status_page(client, admin_header):
    service_id = create_service(client, admin_header, name="Inc")
    response = client.post(
        "/incidents",
        json={"title": "Outage", "message": "looking", "service_ids": [service_id]},
        headers=admin_header,
    )
    assert response.status_code == 201

    incidents = client.get("/status").json()["active_incidents"]
    titles = [i["title"] for i in incidents]
    assert "Outage" in titles


def count_queries(fn):
    count = 0

    def listener(*args, **kwargs):
        nonlocal count
        count += 1
        print(args[2])

    event.listen(engine, "before_cursor_execute", listener)
    try:
        fn()
    finally:
        event.remove(engine, "before_cursor_execute", listener)

    return count


def test_status_uses_few_queries(client, admin_header):

    service_id = create_service(client, admin_header, name="Q")
    for i in range(3):
        response = client.post(
            "/incidents",
            json={
                "title": f"Outage {i}",
                "message": "x",
                "service_ids": [service_id],
            },
            headers=admin_header,
        )
        assert response.status_code == 201

    count = count_queries(lambda: client.get("/status"))
    assert count <= 9, f"too many queries: {count}"
