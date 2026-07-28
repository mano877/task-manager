from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_app_is_alive():
    response = client.get("/docs")
    assert response.status_code == 200


def test_register_invalid_email(client):
    response = client.post("/auth/register" , json={
        "username" : "testuser",
        "gmail" : "not_an_gmail", 
        "password" : "test1234" 
    })
    assert response.status_code ==422 #validation error 


def test_register_success(client):
    response = client.post("/auth/register", json= {
        "username": "testuser",
        "email": "testuser@gmail.com",
        "password": "password123"
    })
    assert response.status_code == 201
    data= response.json()
    assert data["username"] == "testuser"
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert "password" not in data
    assert "hashed_password" not in data
    assert data["gmail"] == "testuser@gmail.com"
    assert "id" in data  


def test_login_success(client):
    response = client.post("/auth/register" , json= {
        "username": "testuser",
        "gmail": "testuser@gmail.com",
        "password": "password123"
    })
    assert response.status_code == 201

    response = client.post("/auth/login" , json= {
        "username": "testuser",
        "password": "password123"
    })
    assert response.status_code== 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"]== "bearer"
      

    