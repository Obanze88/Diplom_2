import allure
import requests

from config import LOGIN_URL, TIMEOUT


@allure.epic("Stellar Burgers API")
@allure.feature("Авторизация пользователя")
class TestLoginUser:

    @allure.title("Вход под существующим пользователем")
    def test_login_existing_user(self, registered_user):
        user_data, _ = registered_user

        credentials = {
            "email": user_data["email"],
            "password": user_data["password"]
        }

        response = requests.post(
            LOGIN_URL,
            json=credentials,
            timeout=TIMEOUT
        )

        assert response.status_code == 200

        body = response.json()
        assert body["success"] is True
        assert body["user"]["email"] == user_data["email"]
        assert body.get("accessToken")
        assert body.get("refreshToken")

    @allure.title("Вход с неверным логином и паролем")
    def test_login_invalid_credentials(self, user_data):
        credentials = {
            "email": user_data["email"],
            "password": "incorrect_password"
        }

        response = requests.post(
            LOGIN_URL,
            json=credentials,
            timeout=TIMEOUT
        )

        assert response.status_code == 401
        assert response.json()["success"] is False
        assert response.json()["message"] == (
            "email or password are incorrect"
        )