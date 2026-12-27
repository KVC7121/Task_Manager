
import requests
import uuid

BASE_URL = "http://127.0.0.1:8000"

# Generate unique users for every test run
unique_id = uuid.uuid4().hex[:8]

users = [
    {
        "username": f"john_{unique_id}",
        "email": f"john_{unique_id}@example.com",
        "password": "SecurePass123"
    },
    {
        "username": f"david_{unique_id}",
        "email": f"david_{unique_id}@example.com",
        "password": "SecurePass123"
    }
]


def check(condition, message):
    if not condition:
        raise AssertionError(f"FAILED: {message}")
    print(f"PASS: {message}")


def register_and_login(user):
    # Registration
    response = requests.post(
        f"{BASE_URL}/auth/register",
        json=user
    )
    check(response.status_code == 201, f"Register {user['username']}")

    # Login
    response = requests.post(
        f"{BASE_URL}/auth/login",
        json={
            "email": user["email"],
            "password": user["password"]
        }
    )
    check(response.status_code == 200, f"Login {user['username']}")

    token = response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }


def run_tests():

    print("\n========== AUTHENTICATION TESTS ==========\n")

    john_headers = register_and_login(users[0])
    david_headers = register_and_login(users[1])

    # Unauthorized request
    response = requests.get(f"{BASE_URL}/tasks")
    check(response.status_code == 401, "Reject request without JWT")

    # Profile verification
    response = requests.get(
        f"{BASE_URL}/auth/me",
        headers=john_headers
    )
    check(
        response.status_code == 200
        and response.json()["email"] == users[0]["email"],
        "Identify authenticated user"
    )

    print("\n========== TASK CREATION TESTS ==========\n")

    john_task_data = {
        "title": "John's test task",
        "description": "Created by John",
        "status": "pending",
        "priority": "high"
    }

    david_task_data = {
        "title": "David's test task",
        "description": "Created by David",
        "status": "pending",
        "priority": "medium"
    }

    response = requests.post(
        f"{BASE_URL}/tasks",
        json=john_task_data,
        headers=john_headers
    )
    check(response.status_code == 201, "John creates task")
    john_task_id = response.json()["id"]

    response = requests.post(
        f"{BASE_URL}/tasks",
        json=david_task_data,
        headers=david_headers
    )
    check(response.status_code == 201, "David creates task")
    david_task_id = response.json()["id"]

    print("\n========== TASK RETRIEVAL TESTS ==========\n")

    response = requests.get(
        f"{BASE_URL}/tasks",
        headers=john_headers
    )
    john_tasks = response.json()

    check(
        response.status_code == 200
        and all(task["title"] != david_task_data["title"]
                for task in john_tasks),
        "John sees only his tasks"
    )

    response = requests.get(
        f"{BASE_URL}/tasks",
        headers=david_headers
    )
    david_tasks = response.json()

    check(
        response.status_code == 200
        and all(task["title"] != john_task_data["title"]
                for task in david_tasks),
        "David sees only his tasks"
    )

    response = requests.get(
        f"{BASE_URL}/tasks/{john_task_id}",
        headers=john_headers
    )
    check(response.status_code == 200, "John retrieves own task")

    response = requests.get(
        f"{BASE_URL}/tasks/{david_task_id}",
        headers=john_headers
    )
    check(response.status_code == 404, "John cannot retrieve David's task")

    print("\n========== TASK UPDATE TESTS ==========\n")

    # PUT
    put_data = {
        "title": "John's updated task",
        "description": "Updated using PUT",
        "status": "in_progress",
        "priority": "high",
        "due_date": None
    }

    response = requests.put(
        f"{BASE_URL}/tasks/{john_task_id}",
        json=put_data,
        headers=john_headers
    )
    check(response.status_code == 200, "John updates own task using PUT")

    response = requests.put(
        f"{BASE_URL}/tasks/{david_task_id}",
        json=put_data,
        headers=john_headers
    )
    check(response.status_code == 404, "John cannot update David's task using PUT")

    # PATCH
    response = requests.patch(
        f"{BASE_URL}/tasks/{john_task_id}",
        json={"status": "completed"},
        headers=john_headers
    )
    check(
        response.status_code == 200
        and response.json()["status"] == "completed",
        "John updates own task using PATCH"
    )

    response = requests.patch(
        f"{BASE_URL}/tasks/{david_task_id}",
        json={"status": "completed"},
        headers=john_headers
    )
    check(response.status_code == 404, "John cannot update David's task using PATCH")

    print("\n========== TASK DELETION TESTS ==========\n")

    response = requests.delete(
        f"{BASE_URL}/tasks/{john_task_id}",
        headers=john_headers
    )
    check(response.status_code == 204, "John deletes own task")

    response = requests.delete(
        f"{BASE_URL}/tasks/{david_task_id}",
        headers=john_headers
    )
    check(response.status_code == 404, "John cannot delete David's task")

    response = requests.get(
        f"{BASE_URL}/tasks/{john_task_id}",
        headers=john_headers
    )
    check(response.status_code == 404, "Deleted task no longer exists")

    print("\n========== ALL TESTS PASSED ==========\n")


if __name__ == "__main__":
    run_tests()
