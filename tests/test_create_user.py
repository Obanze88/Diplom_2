import allure
import pytest
import requests

from config import REGISTER_URL, TIMEOUT


@allure.epic("Stellar Burgers API")
@allure.feature("Регистрация пользователя")
class TestCreateUser:

    @allure.title("Создание уникального пользователя")
    def test_create_unique_user(self, user_data, cleanup_user):
        response = requests.post(
            REGISTER_URL,
            json=user_data,
            timeout=TIMEOUT
        )
        cleanup_user(response)

        assert response.status_code == 200

        body = response.json()
        assert body["success"] is True
        assert body["user"]["email"] == user_data["email"]
        assert body["user"]["name"] == user_data["name"]
        assert body.get("accessToken")
        assert body.get("refreshToken")

    @allure.title("Повторная регистрация пользователя")
    def test_create_existing_user(self, registered_user, cleanup_user):
        user_data, _ = registered_user

        response = requests.post(
            REGISTER_URL,
            json=user_data,
            timeout=TIMEOUT
        )
        cleanup_user(response)

        assert response.status_code == 403
        assert response.json()["success"] is False
        assert response.json()["message"] == "User already exists"

    @allure.title("Регистрация без обязательного поля: {field}")
    @pytest.mark.parametrize("field", ["email", "password", "name"])
    def test_create_user_without_required_field(
        self, user_data, cleanup_user, field
    ):
        user_data.pop(field)

        response = requests.post(
            REGISTER_URL,
            json=user_data,
            timeout=TIMEOUT
        )
        cleanup_user(response)

        assert response.status_code == 403
        assert response.json()["success"] is False
        assert response.json()["message"] == (
            "Email, password and name are required fields"
        )