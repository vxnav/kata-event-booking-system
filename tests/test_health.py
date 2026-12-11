# name starts with test_ so pytest knows to run it
def test_health_check_reports_database_connected(client):
    # client asks for the client fixture
    # pytest builds the practice db and fake visitor using conftest.py
    # the fake visitor then visits /health
    # everything that comes back is stored in response
    response = client.get("/health")

    # assert = this must be true, otherwise fail the test
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "connected"}

''' What happens when pytest runs:
1. pytest reads pytest.ini -> looks in tests/
2. It loads conftest.py -> the fixtures are ready
3. It finds test_health.py -> finds the test function
4. It builds session_factory -> then client
5. It runs the test -> visits /health -> both asserts are true
6. It cleans up: removes the swap, closes and deletes the practice database
7. It prints 1 passed 
'''