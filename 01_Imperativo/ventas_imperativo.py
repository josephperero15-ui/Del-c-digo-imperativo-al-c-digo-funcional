from typing import List, Dict, Any


def procesar_ventas_imperativo(
    ventas: List[Dict[str, Any]], iva: float = 0.15
) -> Dict[str, Any]:
    total_ingresos = 0.0
    total_items_validos = 0
    por_categoria: Dict[str, float] = {}

    for venta in ventas:
        precio = venta.get("precio", 0)
        cantidad = venta.get("cantidad", 0)
        categoria = venta.get("categoria", "desconocida")

        if not isinstance(precio, (int, float)) or not isinstance(cantidad, (int, float)):
            continue
        if precio <= 0 or cantidad <= 0:
            continue

        subtotal = precio * cantidad
        if subtotal > 200:
            subtotal = subtotal * 0.90

        total_con_impuesto = subtotal * (1 + iva)

        total_ingresos += total_con_impuesto
        total_items_validos += int(cantidad)

        if categoria not in por_categoria:
            por_categoria[categoria] = 0.0
        por_categoria[categoria] += total_con_impuesto

    return {
        "total_ingresos": round(total_ingresos, 4),
        "total_items_validos": total_items_validos,
        "por_categoria": {k: round(v, 4) for k, v in por_categoria.items()},
    }