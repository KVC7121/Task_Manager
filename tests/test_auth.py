def test_user_registration(client):
    payload = {
        "username": "testuser",
        "email": "testuser@example.com",
        "password": "TestPassword123"
    }

    response = client.post("/auth/register", json=payload)

    assert response.status_code == 201
    data = response.json()

    assert data["username"] == payload["username"]
    assert data["email"] == payload["email"]
    assert "password_hash" not in data


def test_duplicate_registration(client):
    payload = {
        "username": "duplicateuser",
        "email": "duplicate@example.com",
        "password": "TestPassword123"
    }

    # First registration should succeed
    first_response = client.post("/auth/register", json=payload)
    assert first_response.status_code == 201

    # Second registration with the same details should fail
    second_response = client.post("/auth/register", json=payload)
    assert second_response.status_code == 400    

# User Login Test
def test_user_login(client):
    # Register a user first
    register_payload = {
        "username": "loginuser",
        "email": "login@example.com",
        "password": "TestPassword123"
    }

    register_response = client.post(
        "/auth/register",
        json=register_payload
    )
    assert register_response.status_code == 201

    # Attempt login
    login_payload = {
        "email": "login@example.com",
        "password": "TestPassword123"
    }

    response = client.post("/auth/login", json=login_payload)

    assert response.status_code == 200

    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"



# Invalid login test
def test_login_wrong_password(client):
    # Register a user
    register_payload = {
        "username": "wrongpassuser",
        "email": "wrongpass@example.com",
        "password": "CorrectPassword123"
    }

    client.post("/auth/register", json=register_payload)

    # Attempt login with an incorrect password
    login_payload = {
        "email": "wrongpass@example.com",
        "password": "WrongPassword123"
    }

    response = client.post("/auth/login", json=login_payload)

    assert response.status_code == 401



# Testing Authorization

def test_get_current_user(client):
    # Register a user
    register_payload = {
        "username": "currentuser",
        "email": "current@example.com",
        "password": "TestPassword123"
    }

    client.post("/auth/register", json=register_payload)

    # Login and obtain JWT
    login_response = client.post(
        "/auth/login",
        json={
            "email": "current@example.com",
            "password": "TestPassword123"
        }
    )

    token = login_response.json()["access_token"]

    # Access protected endpoint
    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["email"] == "current@example.com"
    assert response.json()["username"] == "currentuser"
    assert "password_hash" not in response.json()


def test_get_current_user_without_token(client):
    response = client.get("/auth/me")

    assert response.status_code == 401

def test_get_current_user_with_invalid_token(client):
    response = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer invalid.token.here"}
    )

    assert response.status_code == 401