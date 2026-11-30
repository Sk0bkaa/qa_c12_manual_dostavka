"""Тесты API-клиента курьеров."""

import os

import pytest
import requests
from dotenv import load_dotenv

from api_client import CourierAPIClient
from models import CourierModel

load_dotenv()


@pytest.fixture(scope="session")
def client():
    """Создаёт один клиент API на всю сессию тестирования."""
    base_url = os.getenv("API_BASE_URL", "http://127.0.0.1:5001/api")
    token = os.getenv("AUTH_TOKEN", "test_token_123")
    return CourierAPIClient(base_url, token)


@pytest.fixture
def new_courier_data():
    """Возвращает данные для создания курьера."""
    return {
        "first_name": "Мария",
        "last_name": "Сидорова",
        "phone": "+79997654321",
    }


@pytest.mark.usefixtures("fake_server")
class TestCourierClient:
    """Проверяет получение, создание, обновление и удаление курьера."""

    def test_get_courier_by_id(self, client):
        """Получает курьера и проверяет данные через Pydantic."""
        courier = client.get_courier_by_id(1)

        validated = CourierModel(**courier)

        assert validated.id == 1
        assert validated.first_name == "Иван"

    def test_create_courier(self, client, new_courier_data):
        """Создаёт курьера с переданными данными."""
        result = client.create_courier(new_courier_data)

        assert "id" in result
        assert result["first_name"] == new_courier_data["first_name"]

    def test_get_nonexistent_courier_raises(self, client):
        """Проверяет ошибку при запросе несуществующего курьера."""
        with pytest.raises(requests.exceptions.HTTPError):
            client.get_courier_by_id(99999)

    def test_update_courier(self, client, new_courier_data):
        """Обновляет имя созданного курьера."""
        courier = client.create_courier(new_courier_data)
        courier_id = courier["id"]

        updated_data = {"first_name": "Александр"}
        result = client.update_courier(courier_id, updated_data)

        assert result["first_name"] == "Александр"

    def test_delete_courier(self, client):
        """Удаляет курьера и проверяет, что он больше не существует."""
        result = client.delete_courier(2)

        assert result == {"status": "deleted"}

        with pytest.raises(requests.exceptions.HTTPError):
            client.get_courier_by_id(2)

    def test_create_courier_without_first_name(self, client):
        """Проверяет ошибку при создании курьера без имени."""
        courier_data = {
            "last_name": "Сидоров",
            "phone": "+79997654321",
        }

        with pytest.raises(requests.exceptions.HTTPError):
            client.create_courier(courier_data)

    def test_update_nonexistent_courier(self, client):
        """Проверяет ошибку при обновлении несуществующего курьера."""
        with pytest.raises(requests.exceptions.HTTPError):
            client.update_courier(
                99999,
                {"first_name": "Александр"},
            )