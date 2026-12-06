"""API FastAPI du TP3 : operations arithmetiques et message de bienvenue."""
import socket
from fastapi import FastAPI,HTTPException, Header
from pydantic import BaseModel

app = FastAPI()


class Operation(BaseModel):  # pylint: disable=too-few-public-methods
    """Corps de requete contenant deux nombres."""
    a: float
    b: float


@app.get("/")
def accueil():
    """Retourne un message d'accueil."""
    return {"message": "Hello World"}


@app.get("/addition")
def addition(a: int, b: int):
    """Additionne deux nombres entiers."""
    return {"result": a + b, "developer": "Dev1"}


@app.get("/greeting")
def greeting(name: str):
    """Salue l'utilisateur et renvoie le nom et l'adresse IP de la machine."""
    hostname = socket.gethostname()
    ip = socket.gethostbyname(hostname)
    return {
        "message": f"Hello, {name}",
        "developer": "Dev2",
        "hostname": hostname,
        "ip": ip,
    }


@app.post("/multiply")
def multiply(operation: Operation):
    """Multiplie deux nombres envoyes dans le corps de la requete."""
    return {"result": operation.a * operation.b, "developer": "Dev1"}


@app.get("/soustraction")
def soustraction(a: float, b: float):
    """Soustrait b de a et retourne le resultat."""
    return {"result": a - b}

@app.get("/secure")
async def secure_endpoint(api_key: str = Header(...)):
    """Vérifie la clé API avant d'autoriser l'accès."""
    if api_key != "mysecretkey":
        raise HTTPException(
            status_code=401,
            detail="Unauthorized"
        )

    return {"message": "Welcome to the secure endpoint!"}

@app.get("/division")
def division(a: float, b: float):
    """Divise a par b."""
    if b == 0:
        raise HTTPException(
            status_code=400,
            detail="Division par zéro impossible"
        )

    return {"result": a / b}