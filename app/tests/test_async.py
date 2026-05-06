# tests/test_async.py
import pytest
from httpx import AsyncClient, ASGITransport
from faker import Faker
from app.main import app, db, _id_seq, _id_lock
from itertools import count

fake = Faker()

class TestUserAPIAsync:
    
    @pytest.fixture(autouse=True)
    def cleanup(self):
        db.clear()
        with _id_lock:
            while True:
                try:
                    next(_id_seq)
                except StopIteration:
                    break
            global _id_seq
            _id_seq = count(start=1)
        yield
        db.clear()
    
    @pytest.fixture
    async def async_client(self):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            yield client
    
    async def test_create_user(self, async_client):
        user_data = {
            "username": fake.user_name(),
            "age": fake.random_int(min=18, max=100)
        }
        
        response = await async_client.post("/users", json=user_data)
        
        assert response.status_code == 201
        data = response.json()
        assert "id" in data
        assert data["username"] == user_data["username"]
        assert data["age"] == user_data["age"]
    
    async def test_create_user_with_faker_data(self, async_client):
        for _ in range(5):
            user_data = {
                "username": fake.user_name(),
                "age": fake.random_int(min=18, max=99)
            }
            response = await async_client.post("/users", json=user_data)
            assert response.status_code == 201
    
    async def test_get_existing_user(self, async_client):
        user_data = {
            "username": fake.user_name(),
            "age": fake.random_int(min=18, max=100)
        }
        create_response = await async_client.post("/users", json=user_data)
        user_id = create_response.json()["id"]
        
        get_response = await async_client.get(f"/users/{user_id}")
        
        assert get_response.status_code == 200
        data = get_response.json()
        assert data["id"] == user_id
        assert data["username"] == user_data["username"]
        assert data["age"] == user_data["age"]
    
    async def test_get_non_existing_user(self, async_client):
        non_existent_id = 99999
        response = await async_client.get(f"/users/{non_existent_id}")
        
        assert response.status_code == 404
        assert response.json()["detail"] == "User not found"
    
    async def test_delete_existing_user(self, async_client):
        user_data = {
            "username": fake.user_name(),
            "age": fake.random_int(min=18, max=100)
        }
        create_response = await async_client.post("/users", json=user_data)
        user_id = create_response.json()["id"]
        
        delete_response = await async_client.delete(f"/users/{user_id}")
        assert delete_response.status_code == 204
        
        get_response = await async_client.get(f"/users/{user_id}")
        assert get_response.status_code == 404
    
    async def test_delete_non_existing_user(self, async_client):
        non_existent_id = 99999
        response = await async_client.delete(f"/users/{non_existent_id}")
        
        assert response.status_code == 404
        assert response.json()["detail"] == "User not found"
    
    async def test_create_user_boundary_values(self, async_client):
        test_cases = [
            {"username": "a", "age": 18},
            {"username": "very_long_username" * 10, "age": 120},
            {"username": "normal_user", "age": 100}
        ]
        
        for user_data in test_cases:
            response = await async_client.post("/users", json=user_data)
            assert response.status_code in [200, 201]
    
    async def test_create_and_delete_multiple_users(self, async_client):
        created_ids = []
        
        for _ in range(3):
            user_data = {
                "username": fake.user_name(),
                "age": fake.random_int(min=18, max=100)
            }
            response = await async_client.post("/users", json=user_data)
            assert response.status_code == 201
            created_ids.append(response.json()["id"])
        
        assert len(set(created_ids)) == 3
        
        for user_id in created_ids:
            delete_response = await async_client.delete(f"/users/{user_id}")
            assert delete_response.status_code == 204
        
        for user_id in created_ids:
            get_response = await async_client.get(f"/users/{user_id}")
            assert get_response.status_code == 404