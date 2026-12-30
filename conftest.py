import logging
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
def cleanup_user():
    tokens = set()

    def remember(response):
        try:
            token = response.json().get("accessToken")
        except ValueError:
            return

        if token:
            tokens.add(token)

    yield remember

    for token in tokens:
        try:
            response = requests.delete(
                USER_URL,
                headers={"Authorization": token},
                timeout=TIMEOUT
            )
            if not response.ok:
                logging.warning(
                    "Не удалось удалить тестового пользователя: HTTP %s",
                    response.status_code
                )
        except requests.RequestException as error:
            logging.warning(
                "Ошибка удаления тестового пользователя: %s", error
            )


@pytest.fixture
def registered_user(user_data, cleanup_user):
    response = requests.post(
        REGISTER_URL,
        json=user_data,
        timeout=TIMEOUT
    )
    cleanup_user(response)
    response.raise_for_status()

    return user_data, response.json()["accessToken"]


@pytest.fixture
def ingredients():
    response = requests.get(
        INGREDIENTS_URL,
        timeout=TIMEOUT
    )

    response.raise_for_status()

    data = response.json()["data"]

    bun = next(item["_id"] for item in data if item["type"] == "bun")
    main = next(item["_id"] for item in data if item["type"] == "main")

    return [bun, main, bun]