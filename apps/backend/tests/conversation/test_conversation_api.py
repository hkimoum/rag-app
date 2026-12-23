from datetime import timedelta

import pytest

from utils.utc_datetime import get_datetime_utc

URL = "/api/v1/conversations/"
MISSING_ID = "22222222-2222-2222-2222-222222222222"


def assert_validation_error(response) -> None:
    assert response.status_code == 422
    body = response.json()
    assert body["message"] == "Validation failed"
    assert isinstance(body["data"], list) and body["data"]


def test_create_returns_conversation_and_persists_it(
    client, read_committed_conversation
):
    response = client.post(URL, json={"title": "Release plan", "description": "Q3"})

    assert response.status_code == 200
    body = response.json()
    assert body["message"] == "Conversation created successfully"
    created = body["data"]
    assert created["title"] == "Release plan"
    assert created["description"] == "Q3"
    assert created["updated_at"] == created["created_at"]

    stored = read_committed_conversation(created["id"])
    assert stored is not None
    assert (stored.title, stored.description) == ("Release plan", "Q3")


def test_create_without_description_uses_default(client, read_committed_conversation):
    response = client.post(URL, json={"title": "No description"})

    assert response.status_code == 200
    assert response.json()["data"]["description"] == "Description of the conversation"
    stored = read_committed_conversation(response.json()["data"]["id"])
    assert stored.description == "Description of the conversation"


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"title": ""},
        {"title": None},
        {"title": "x" * 256},
        {"title": "ok", "description": "x" * 256},
    ],
    ids=[
        "missing-title",
        "empty-title",
        "null-title",
        "long-title",
        "long-description",
    ],
)
def test_create_rejects_invalid_body(client, body):
    assert_validation_error(client.post(URL, json=body))


def test_list_empty(client):
    response = client.get(URL)

    assert response.status_code == 200
    assert response.json() == {
        "message": "0 conversations were fetched successfully",
        "data": {"items": [], "total": 0, "page": 1, "size": 50, "pages": 0},
    }


def test_list_is_newest_first(client, insert_conversation):
    now = get_datetime_utc()
    insert_conversation(title="Older", created_at=now - timedelta(hours=1))
    insert_conversation(title="Newer", created_at=now)

    body = client.get(URL).json()

    assert body["message"] == "2 conversations were fetched successfully"
    assert [item["title"] for item in body["data"]["items"]] == ["Newer", "Older"]


def test_list_pages(client, insert_conversation):
    now = get_datetime_utc()
    for minutes_ago, title in [(3, "A"), (2, "B"), (1, "C")]:
        insert_conversation(
            title=title, created_at=now - timedelta(minutes=minutes_ago)
        )

    first = client.get(URL, params={"page": 1, "size": 2}).json()
    second = client.get(URL, params={"page": 2, "size": 2}).json()
    past_end = client.get(URL, params={"page": 3, "size": 2}).json()

    assert [item["title"] for item in first["data"]["items"]] == ["C", "B"]
    assert [item["title"] for item in second["data"]["items"]] == ["A"]
    assert second["message"] == "1 conversation was fetched successfully"
    assert past_end["data"]["items"] == []
    for page in (first, second, past_end):
        assert (page["data"]["total"], page["data"]["pages"]) == (3, 2)


def test_list_walks_every_row_once_when_created_at_ties(
    client, insert_conversation, run_sql
):
    tie = get_datetime_utc()
    for number in range(5):
        insert_conversation(title=f"T{number}", created_at=tie)

    first = client.get(URL, params={"page": 1, "size": 2}).json()["data"]["items"]
    # An UPDATE writes a new row version, which can reorder rows that tie on created_at.
    run_sql(
        "UPDATE conversation SET description = 'touched' WHERE id = :id",
        id=first[0]["id"],
    )
    rest = [
        item
        for page in (2, 3)
        for item in client.get(URL, params={"page": page, "size": 2}).json()["data"][
            "items"
        ]
    ]

    titles = [item["title"] for item in first + rest]
    assert sorted(titles) == ["T0", "T1", "T2", "T3", "T4"]


@pytest.mark.parametrize(
    "params",
    [{"page": 0}, {"size": 0}, {"size": 101}],
    ids=["page-0", "size-0", "size-101"],
)
def test_list_rejects_invalid_paging(client, params):
    assert_validation_error(client.get(URL, params=params))


def test_get_returns_conversation(client, insert_conversation):
    conversation = insert_conversation(title="Seeded")

    response = client.get(f"{URL}{conversation.id}")

    assert response.status_code == 200
    assert response.json()["message"] == "Conversation fetched successfully"
    assert response.json()["data"]["title"] == "Seeded"


def test_get_missing_returns_404(client):
    response = client.get(f"{URL}{MISSING_ID}")

    assert response.status_code == 404
    assert response.json() == {
        "message": f"Conversation {MISSING_ID} not found",
        "data": None,
    }


def test_get_rejects_malformed_id(client):
    assert_validation_error(client.get(f"{URL}not-a-uuid"))


def test_update_changes_all_fields_and_persists(
    client, insert_conversation, read_committed_conversation
):
    conversation = insert_conversation(title="Seeded", description="seed row")

    response = client.put(
        f"{URL}{conversation.id}", json={"title": "Renamed", "description": "edited"}
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Conversation updated successfully"
    stored = read_committed_conversation(conversation.id)
    assert (stored.title, stored.description) == ("Renamed", "edited")


def test_update_partial_keeps_other_fields_and_bumps_updated_at(
    client, insert_conversation, read_committed_conversation
):
    conversation = insert_conversation(
        title="Seeded",
        description="seed row",
        created_at=get_datetime_utc() - timedelta(hours=1),
    )

    response = client.put(f"{URL}{conversation.id}", json={"title": "Renamed"})

    assert response.status_code == 200
    stored = read_committed_conversation(conversation.id)
    assert (stored.title, stored.description) == ("Renamed", "seed row")
    assert stored.updated_at > stored.created_at


def test_update_with_empty_body_changes_nothing(
    client, insert_conversation, read_committed_conversation
):
    conversation = insert_conversation(title="Seeded", description="seed row")

    response = client.put(f"{URL}{conversation.id}", json={})

    assert response.status_code == 200
    stored = read_committed_conversation(conversation.id)
    assert (stored.title, stored.description) == ("Seeded", "seed row")


@pytest.mark.parametrize(
    "body",
    [{"title": None}, {"description": None}, {"title": ""}, {"title": "x" * 256}],
    ids=["null-title", "null-description", "empty-title", "long-title"],
)
def test_update_rejects_invalid_body(
    client, insert_conversation, read_committed_conversation, body
):
    conversation = insert_conversation(title="Seeded", description="seed row")

    assert_validation_error(client.put(f"{URL}{conversation.id}", json=body))
    stored = read_committed_conversation(conversation.id)
    assert (stored.title, stored.description) == ("Seeded", "seed row")


def test_update_missing_returns_404(client):
    response = client.put(f"{URL}{MISSING_ID}", json={"title": "x"})

    assert response.status_code == 404
    assert response.json()["data"] is None


def test_delete_removes_conversation(
    client, insert_conversation, read_committed_conversation
):
    conversation = insert_conversation()

    response = client.delete(f"{URL}{conversation.id}")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Conversation deleted successfully",
        "data": None,
    }
    assert read_committed_conversation(conversation.id) is None
    assert client.get(f"{URL}{conversation.id}").status_code == 404


def test_delete_twice_returns_404(client, insert_conversation):
    conversation = insert_conversation()
    client.delete(f"{URL}{conversation.id}")

    response = client.delete(f"{URL}{conversation.id}")

    assert response.status_code == 404
    assert response.json() == {
        "message": f"Conversation {conversation.id} not found",
        "data": None,
    }
