import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ventas_imperativo import procesar_ventas_imperativo  # type: ignore
from ventas_funcional import procesar_ventas_funcional  # type: ignore

sys.path.insert(0, str(ROOT / "01_Imperativo"))
sys.path.insert(0, str(ROOT / "02_Funcional"))


def comparar_cerca(a: dict, b: dict, tol: float = 1e-2) -> bool:
    if a["total_items_validos"] != b["total_items_validos"]:
        return False
    if abs(a["total_ingresos"] - b["total_ingresos"]) > tol:
        return False
    if set(a["por_categoria"].keys()) != set(b["por_categoria"].keys()):
        return False
    for k in a["por_categoria"]:
        if abs(a["por_categoria"][k] - b["por_categoria"][k]) > tol:
            return False
    return True


def ejecutar_pruebas():
    casos = [
        ("1. Coleccion vacia", []),
        ("2. Unico registro", [{"id": 1, "categoria": "hogar", "precio": 50.0, "cantidad": 2}]),
        (
            "3. Limite descuento (subtotal = 200.0 exacto -> sin desc)",
            [{"id": 1, "categoria": "ropa", "precio": 100.0, "cantidad": 2}],
        ),
        (
            "4. Sobre limite descuento (subtotal = 200.01 -> con 10% desc)",
            [{"id": 1, "categoria": "ropa", "precio": 200.01, "cantidad": 1}],
        ),
        (
            "5. Datos invalidos y negativos",
            [
                {"id": 1, "categoria": "alimentos", "precio": -10, "cantidad": 2},
                {"id": 2, "categoria": "alimentos", "precio": 10, "cantidad": 0},
                {"id": 3, "categoria": "alimentos", "precio": "N/A", "cantidad": 3},
                {"id": 4, "categoria": "alimentos", "precio": 20.0, "cantidad": 2},
            ],
        ),
    ]

    for nombre, entrada in casos:
        copia_antes = copy.deepcopy(entrada)
        r_imp = procesar_ventas_imperativo(entrada)
        r_fun = procesar_ventas_funcional(entrada)
        sin_mutar = entrada == copia_antes
        eq = comparar_cerca(r_imp, r_fun)
        print(f"{nombre} -> Equivalente: {eq} | Inmutable: {sin_mutar}")
        assert eq, f"Fallo en {nombre}: {r_imp} vs {r_fun}"
        assert sin_mutar, f"La entrada fue mutada en {nombre}"


if __name__ == "__main__":
    ejecutar_pruebas()