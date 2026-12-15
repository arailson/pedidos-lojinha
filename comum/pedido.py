import json
import random
import uuid

CLIENTES = ["Ana", "Bruno", "Carla", "Diego"]
PRODUTOS = ["Caneta", "Caderno", "Mochila", "Borracha"]


def criar_pedido() -> dict:
    return {
        "id": str(uuid.uuid4())[:8],
        "cliente": random.choice(CLIENTES),
        "produto": random.choice(PRODUTOS),
        "quantidade": random.randint(1, 5),
    }


def para_bytes(pedido: dict) -> bytes:
    return json.dumps(pedido).encode()


def de_bytes(corpo: bytes) -> dict:
    return json.loads(corpo)
