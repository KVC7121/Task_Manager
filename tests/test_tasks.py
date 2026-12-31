
def get_auth_headers(
    client,
    username="cruduser",
    email="cruduser@example.com"
):

    # 1. Register one user
    register_payload = {
        "username": username,
        "email": email,
        "password": "TestPassword123"
    }

    register_response = client.post(
    "/auth/register",
    json=register_payload
    )

    print("Registration:", register_response.status_code)
    print("Response:", register_response.json())

    assert register_response.status_code == 201

    # 2. Login once
    login_response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": "TestPassword123"
        }
    )

    print("Login status:", login_response.status_code)
    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    from app.security import decode_access_token
    print("Decoded token:", decode_access_token(token))

    return {"Authorization": f"Bearer {token}"}


def test_task_crud_flow(client):

    # Authenticate once
    headers = get_auth_headers(client)

    
    # CREATE TASK - POST
    

    create_payload = {
        "title": "Learn FastAPI",
        "description": "Practice CRUD operations",
        "priority": "high"
    }

    create_response = client.post(
        "/tasks",
        json=create_payload,
        headers=headers
    )

    assert create_response.status_code == 201

    task = create_response.json()
    task_id = task["id"]

    assert task["title"] == "Learn FastAPI"
    assert task["priority"] == "high"
    assert task["status"] == "pending"



    # GET ALL TASKS - GET
  
    get_all_response = client.get(
        "/tasks",
        headers=headers
    )

    assert get_all_response.status_code == 200

    tasks = get_all_response.json()

    assert len(tasks) == 1
    assert tasks[0]["id"] == task_id


    
    # GET SINGLE TASK - GET
    
    get_single_response = client.get(
        f"/tasks/{task_id}",
        headers=headers
    )

    assert get_single_response.status_code == 200
    assert get_single_response.json()["id"] == task_id
    assert get_single_response.json()["title"] == "Learn FastAPI"


    
    # FULL UPDATE - PUT
    
    update_payload = {
        "title": "Learn Backend Development",
        "description": "Practice complete API development",
        "status": "in_progress",
        "priority": "medium"
    }

    update_response = client.put(
        f"/tasks/{task_id}",
        json=update_payload,
        headers=headers
    )

    assert update_response.status_code == 200

    updated_task = update_response.json()

    assert updated_task["title"] == "Learn Backend Development"
    assert updated_task["status"] == "in_progress"
    assert updated_task["priority"] == "medium"



    # PARTIAL UPDATE - PATCH

    patch_response = client.patch(
        f"/tasks/{task_id}",
        json={"priority": "high"},
        headers=headers
    )

    assert patch_response.status_code == 200

    patched_task = patch_response.json()

    assert patched_task["priority"] == "high"
    assert patched_task["title"] == "Learn Backend Development"
    assert patched_task["status"] == "in_progress"



    # DELETE TASK - DELETE

    delete_response = client.delete(
        f"/tasks/{task_id}",
        headers=headers
    )

    assert delete_response.status_code == 204


    
    # VERIFY DELETION

    verify_response = client.get(
        f"/tasks/{task_id}",
        headers=headers
    )

    assert verify_response.status_code == 404


def test_user_cannot_access_another_users_task(client):

    # Register and login User A
    user_a_headers = get_auth_headers(client)

    # User A creates a task
    create_response = client.post(
        "/tasks",
        json={
            "title": "User A private task",
            "description": "This belongs to User A",
            "priority": "high"
        },
        headers=user_a_headers
    )

    assert create_response.status_code == 201
    task_id = create_response.json()["id"]

    user_b_headers = get_auth_headers(
        client,
        username="userb",
        email="userb@example.com"
    )

    user_a_response = client.get(
    "/auth/me",
    headers=user_a_headers
    )

    user_b_response = client.get(
        "/auth/me",
        headers=user_b_headers
    )

    print("User A:", user_a_response.json())
    print("User B:", user_b_response.json())

    assert user_a_response.json()["id"] != user_b_response.json()["id"]

    # User B attempts to access User A's task
    response = client.get(
        f"/tasks/{task_id}",
        headers=user_b_headers
    )

    assert response.status_code == 404


    # User B cannot update User A's task
    response = client.put(
        f"/tasks/{task_id}",
        json={
            "title": "Unauthorized update",
            "description": "Should not work",
            "status": "completed",
            "priority": "low"
        },
        headers=user_b_headers
    )
    assert response.status_code == 404

    # User B cannot partially update User A's task
    response = client.patch(
        f"/tasks/{task_id}",
        json={"title": "Unauthorized patch"},
        headers=user_b_headers
    )
    assert response.status_code == 404

    # User B cannot delete User A's task
    response = client.delete(
        f"/tasks/{task_id}",
        headers=user_b_headers
    )
    assert response.status_code == 404

    # Confirm User A's task still exists
    response = client.get(
        f"/tasks/{task_id}",
        headers=user_a_headers
    )
    assert response.status_code == 200

def test_task_validation(client):
    user_headers=get_auth_headers(client)

    # Title shorter than 3 characters.
    client_response1=client.post("/tasks",
        json={
            "title": "Us",
            "description": "This belongs to User A",
            "priority": "high"
        },
        headers=user_headers                           
    )

    assert client_response1.status_code == 422

    # Title longer than 100 characters.
    client_response2=client.post("/tasks",
        json={
            "title": "This is an intentionally very long task title created specifically to test the maximum character validation limit of one hundred characters in the Task Management API.",

            "description": "This belongs to User A",
            "priority": "high"
        },
        headers=user_headers                            
    )

    assert client_response2.status_code == 422

    # Invalid status.
    client_response3=client.post("/tasks",
        json={
            "title": "User invalid status",
            "description": "This belongs to User A",
            "priority": "high",
            "status": "ignored"
        },
        headers=user_headers                            
    )

    assert client_response3.status_code == 422


    # Invalid priority.
    client_response4=client.post("/tasks",
        json={
            "title": "User does have invalid priority",
            "description": "This belongs to User A",
            "priority": "ultra high"
        },
        headers=user_headers                            
    )

    assert client_response4.status_code == 422    


    # Description longer than 500 characters.

    client_response5=client.post("/tasks",
        json={
            "title": "User is busy",

            "description": "This description is intentionally longer than five hundred characters. It is being used to test the input validation rules implemented in the Task Management API using Pydantic. The API should reject this request because the description exceeds the maximum allowed length of five hundred characters. This test helps ensure that users cannot submit excessively long descriptions that may affect data consistency, database storage, application performance, or the overall usability of the task management system. The expected response status code for this validation failure is 422 Unprocessable Entity. Additional text is included here to ensure that the description comfortably exceeds the configured character limit.",

            "priority": "high"
        },
        headers=user_headers                            
    )

    assert client_response5.status_code == 422

    # Empty title.
    client_response6=client.post("/tasks",
        json={
            "title": "",
            "description": "This belongs to User A",
            "priority": "high"
        },
        headers=user_headers                            
    )

    assert client_response6.status_code == 422  