import allure
import requests

from config import ORDERS_URL, TIMEOUT


@allure.epic("Stellar Burgers API")
@allure.feature("Создание заказа")
class TestCreateOrder:

    @allure.title("Создание заказа с авторизацией")
    def test_create_order_with_authorization(
        self, registered_user, ingredients
    ):
        _, token = registered_user

        response = requests.post(
            ORDERS_URL,
            json={"ingredients": ingredients},
            headers={"Authorization": token},
            timeout=TIMEOUT
        )

        assert response.status_code == 200
        assert response.json()["success"] is True

    @allure.title("Создание заказа без авторизации")
    def test_create_order_without_authorization(self, ingredients):
        response = requests.post(
            ORDERS_URL,
            json={"ingredients": ingredients},
            timeout=TIMEOUT
        )

        assert response.status_code == 200
        assert response.json()["success"] is True

    @allure.title("Создание заказа с валидными ингредиентами")
    def test_create_order_with_ingredients(
        self, registered_user, ingredients
    ):
        _, token = registered_user

        response = requests.post(
            ORDERS_URL,
            json={"ingredients": ingredients},
            headers={"Authorization": token},
            timeout=TIMEOUT
        )

        assert response.status_code == 200

        body = response.json()
        assert body["success"] is True
        assert body["name"]
        assert isinstance(body["order"]["number"], int)

    @allure.title("Создание заказа без ингредиентов")
    def test_create_order_without_ingredients(self, registered_user):
        _, token = registered_user

        response = requests.post(
            ORDERS_URL,
            json={"ingredients": []},
            headers={"Authorization": token},
            timeout=TIMEOUT
        )

        assert response.status_code == 400
        assert response.json()["success"] is False
        assert response.json()["message"] == (
            "Ingredient ids must be provided"
        )

    @allure.title("Создание заказа с неверным хешем ингредиента")
    def test_create_order_with_invalid_ingredient(self, registered_user):
        _, token = registered_user

        response = requests.post(
            ORDERS_URL,
            json={"ingredients": ["invalid-hash"]},
            headers={"Authorization": token},
            timeout=TIMEOUT
        )

        assert response.status_code == 400