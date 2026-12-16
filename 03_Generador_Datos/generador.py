import random
from typing import List, Dict, Any

CATEGORIAS = ["electronica", "hogar", "ropa", "alimentos"]


def generar_ventas(cantidad: int, seed: int = 42) -> List[Dict[str, Any]]:
    rng = random.Random(seed)
    return [
        {
            "id": i + 1,
            "categoria": rng.choice(CATEGORIAS),
            "precio": round(rng.uniform(5.0, 500.0), 2),
            "cantidad": rng.randint(1, 10),
        }
        for i in range(cantidad)
    ]