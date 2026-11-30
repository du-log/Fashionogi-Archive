from main import app

def test_app_boots_and_serves_openapi(client):
    response = client.get('/openapi.json')
    assert response.status_code == 200