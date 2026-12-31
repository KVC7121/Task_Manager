# def test_addition():
#     result = 10 + 20
#     assert result == 30

# def test_task_priority():
#     priority = "high"

#     assert priority=="high"
#     assert priority!="low"
#     assert isinstance(priority,str)

# import pytest

# @pytest.fixture
# def sample_user():
#     return {
#         "username": "john123",
#         "email": "john@example.com"
#     }

# def test_username(sample_user):
#     assert sample_user["username"] == "john123"

# import pytest

# @pytest.fixture(scope="module")
# def sample_data():
#     print("\nSetting up test data")

#     data = {"name": "John"}

#     yield data

#     print("\nCleaning up test data")


# def test_sample_data(sample_data):
#     assert sample_data["name"] == "John"


# def test_sample_data_type(sample_data):
#     assert isinstance(sample_data, dict)


def test_database_connection(db_session):
    from sqlalchemy import text

    result = db_session.execute(text("SELECT 1"))
    assert result.scalar() == 1

def test_about_endpoint(client):
    response = client.get("/about")

    assert response.status_code == 200
    assert response.json()["name"] == "TASK MANAGEMENT API"