# tests/test_main.py
import pytest
from fastapi.testclient import TestClient
from app.main_exception_handling import app as exception_app
from app.main_validation import app as validation_app

class TestExceptionHandlingAPI:
    
    @pytest.fixture
    def client(self):
        return TestClient(exception_app)
    
    def test_get_existing_item(self, client):
        response = client.get("/items/1")
        assert response.status_code == 200
        assert response.json()["item_id"] == 1
    
    def test_get_non_existing_item(self, client):
        response = client.get("/items/999")
        assert response.status_code == 404
        assert "error_type" in response.json()
        assert response.json()["error_type"] == "CustomExceptionB"
    
    def test_validate_valid_param(self, client):
        response = client.post("/validate/hello")
        assert response.status_code == 200
        assert response.json()["status"] == "success"
    
    def test_validate_invalid_param_short(self, client):
        response = client.post("/validate/ab")
        assert response.status_code == 400
        assert response.json()["error_type"] == "CustomExceptionA"
    
    def test_validate_numeric_param(self, client):
        response = client.post("/validate/12345")
        assert response.status_code == 400
        assert "numeric" in response.json()["message"].lower()

class TestValidationAPI:
    
    @pytest.fixture
    def client(self):
        return TestClient(validation_app)
    
    def test_register_valid_user(self, client):
        user_data = {
            "username": "testuser",
            "age": 25,
            "email": "test@example.com",
            "password": "password123",
            "phone": "1234567890"
        }
        response = client.post("/register", json=user_data)
        assert response.status_code == 201
        assert response.json()["status"] == "success"
    
    def test_register_invalid_age(self, client):
        user_data = {
            "username": "testuser",
            "age": 17,
            "email": "test@example.com",
            "password": "password123"
        }
        response = client.post("/register", json=user_data)
        assert response.status_code == 422
        errors = response.json()["validation_errors"]
        assert any("age" in error["field"] for error in errors)
    
    def test_register_invalid_email(self, client):
        user_data = {
            "username": "testuser",
            "age": 25,
            "email": "invalid-email",
            "password": "password123"
        }
        response = client.post("/register", json=user_data)
        assert response.status_code == 422
    
    def test_register_short_password(self, client):
        user_data = {
            "username": "testuser",
            "age": 25,
            "email": "test@example.com",
            "password": "short"
        }
        response = client.post("/register", json=user_data)
        assert response.status_code == 422