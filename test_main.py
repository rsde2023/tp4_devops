"""Tests unitaires de l'API FastAPI du TP3."""
from fastapi.testclient import TestClient

import main
from main import app
client = TestClient(main.app)


def test_accueil():
    """Verifie le message d'accueil."""
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": "Hello World"}


def test_addition():
    """Verifie l'addition de deux nombres."""
    response = client.get("/addition?a=10&b=5")

    assert response.status_code == 200
    assert response.json() == {"result": 15, "developer": "Dev1"}


def test_greeting(monkeypatch):
    """Verifie le message de bienvenue avec un nom d'hote simule."""
    monkeypatch.setattr(main.socket, "gethostname", lambda: "test-host")
    monkeypatch.setattr(main.socket, "gethostbyname", lambda hostname: "127.0.0.1")

    response = client.get("/greeting?name=Test")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Hello, Test",
        "developer": "Dev2",
        "hostname": "test-host",
        "ip": "127.0.0.1",
    }


def test_multiply():
    """Verifie la multiplication de deux nombres."""
    response = client.post("/multiply", json={"a": 5, "b": 4})

    assert response.status_code == 200
    assert response.json() == {"result": 20, "developer": "Dev1"}


def test_soustraction_positifs():
    """Soustraction de deux nombres positifs."""
    response = client.get("/soustraction?a=10&b=4")

    assert response.status_code == 200
    assert response.json() == {"result": 6}


def test_soustraction_resultat_negatif():
    """Soustraction donnant un resultat negatif."""
    response = client.get("/soustraction?a=4&b=10")

    assert response.status_code == 200
    assert response.json() == {"result": -6}


def test_soustraction_nombres_decimaux():
    """Soustraction de nombres decimaux."""
    response = client.get("/soustraction?a=10.5&b=2.5")

    assert response.status_code == 200
    assert response.json() == {"result": 8.0}


def test_soustraction_zero():
    """Soustraction avec zero."""
    response = client.get("/soustraction?a=10&b=0")

    assert response.status_code == 200
    assert response.json() == {"result": 10}


def test_soustraction_nombres_egaux():
    """Soustraction de deux nombres egaux."""
    response = client.get("/soustraction?a=5&b=5")

    assert response.status_code == 200
    assert response.json() == {"result": 0}


def test_soustraction_parametre_manquant():
    """Un parametre manquant doit renvoyer une erreur 422."""
    response = client.get("/soustraction?a=10")

    assert response.status_code == 422
def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
def test_secure_valid_key():
    response = client.get(
        "/secure",
        headers={"api-key": "mysecretkey"}
    )
    assert response.status_code == 200


def test_secure_invalid_key():
    response = client.get(
        "/secure",
        headers={"api-key": "wrongkey"}
    )
    assert response.status_code == 401
def test_division():
    response = client.get("/division?a=10&b=2")
    assert response.status_code == 200
    assert response.json() == {"result": 5.0}


def test_division_decimale():
    response = client.get("/division?a=5&b=2")
    assert response.status_code == 200
    assert response.json() == {"result": 2.5}


def test_division_par_zero():
    response = client.get("/division?a=10&b=0")
    assert response.status_code == 400
    assert response.json()["detail"] == "Division par zéro impossible"