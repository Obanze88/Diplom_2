import uuid

import pytest
import requests

from config import REGISTER_URL, USER_URL, INGREDIENTS_URL, TIMEOUT


@pytest.fixture
def user_data():
    unique_id = uuid.uuid4().hex

    return {
        "email": f"qa_{unique_id}@example.com",
        "password": uuid.uuid4().hex,
        "name": "Test User"
    }


@pytest.fixture
def register_user():
    tokens = []

    def register(data):
        response = requests.post(
            REGISTER_URL,
            json=data,
            timeout=TIMEOUT
        )

        if response.ok:
            token = response.json().get("accessToken")
            if token:
                tokens.append(token)

        return response

    yield register

    for token in tokens:
        response = requests.delete(
            USER_URL,
            headers={"Authorization": token},
            timeout=TIMEOUT
        )
        assert response.ok, "Не удалось удалить тестового пользователя"


@pytest.fixture
def registered_user(user_data, register_user):
    response = register_user(user_data)
    assert response.status_code == 200

    return user_data, response.json()["accessToken"]


@pytest.fixture
def ingredients():
    response = requests.get(
        INGREDIENTS_URL,
        timeout=TIMEOUT
    )

    assert response.status_code == 200
    assert response.json()["success"] is True

    data = response.json()["data"]

    bun = next(item["_id"] for item in data if item["type"] == "bun")
    main = next(item["_id"] for item in data if item["type"] == "main")

    return [bun, main, bun]