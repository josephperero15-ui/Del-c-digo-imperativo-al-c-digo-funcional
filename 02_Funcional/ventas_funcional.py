from functools import reduce
from typing import Callable, Iterable, Iterator, List, Dict, Any


# --- Funciones puras ---
def es_venta_valida(venta: Dict[str, Any]) -> bool:
    precio = venta.get("precio", 0)
    cantidad = venta.get("cantidad", 0)
    es_num = isinstance(precio, (int, float)) and isinstance(cantidad, (int, float))
    return es_num and precio > 0 and cantidad > 0


def aplicar_descuento_regla(subtotal: float) -> float:
    return subtotal * 0.90 if subtotal > 200 else subtotal


def consolidar_acumulador(
    acc: Dict[str, Any], venta_calc: Dict[str, Any]
) -> Dict[str, Any]:
    cat = venta_calc["categoria"]
    nuevo_cat = {
        **acc["por_categoria"],
        cat: acc["por_categoria"].get(cat, 0.0) + venta_calc["total_item"],
    }
    return {
        "total_ingresos": acc["total_ingresos"] + venta_calc["total_item"],
        "total_items_validos": acc["total_items_validos"] + int(venta_calc["cantidad"]),
        "por_categoria": nuevo_cat,
    }


def finalizar_resumen(estado: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "total_ingresos": round(estado["total_ingresos"], 4),
        "total_items_validos": estado["total_items_validos"],
        "por_categoria": {k: round(v, 4) for k, v in estado["por_categoria"].items()},
    }


# --- Closure ---
def crear_calculador_impuesto(tasa_impuesto: float) -> Callable[[float], float]:
    def calcular(monto: float) -> float:
        return monto * (1 + tasa_impuesto)

    return calcular


# --- Función de orden superior + inmutabilidad ---
def transformar_venta(
    fn_impuesto: Callable[[float], float],
) -> Callable[[Dict[str, Any]], Dict[str, Any]]:
    def _transformar(venta: Dict[str, Any]) -> Dict[str, Any]:
        subtotal = venta["precio"] * venta["cantidad"]
        con_descuento = aplicar_descuento_regla(subtotal)
        total_item = fn_impuesto(con_descuento)
        return {**venta, "total_item": total_item}

    return _transformar


# --- Composición de funciones ---
def componer(*funciones: Callable[[Any], Any]) -> Callable[[Any], Any]:
    return reduce(lambda f, g: lambda x: f(g(x)), funciones)


# --- Generadores / Evaluación perezosa ---
def flujo_ventas_perezoso(
    ventas: Iterable[Dict[str, Any]], tasa_impuesto: float = 0.15
) -> Iterator[Dict[str, Any]]:
    calc_impuesto = crear_calculador_impuesto(tasa_impuesto)
    enriquecer = transformar_venta(calc_impuesto)
    validas = filter(es_venta_valida, ventas)
    return map(enriquecer, validas)


def procesar_ventas_funcional(
    ventas: List[Dict[str, Any]], iva: float = 0.15
) -> Dict[str, Any]:
    estado_inicial = {
        "total_ingresos": 0.0,
        "total_items_validos": 0,
        "por_categoria": {},
    }
    pipeline = componer(
        finalizar_resumen,
        lambda flujo: reduce(consolidar_acumulador, flujo, estado_inicial),
        lambda datos: flujo_ventas_perezoso(datos, tasa_impuesto=iva),
    )
    return pipeline(ventas)


# --- Evaluación inmediata (para comparar en Fase 05) ---
def procesar_ventas_funcional_inmediato(
    ventas: List[Dict[str, Any]], iva: float = 0.15
) -> Dict[str, Any]:
    calc_impuesto = crear_calculador_impuesto(iva)
    enriquecer = transformar_venta(calc_impuesto)
    validas = list(filter(es_venta_valida, ventas))
    transformadas = list(map(enriquecer, validas))
    estado_inicial = {
        "total_ingresos": 0.0,
        "total_items_validos": 0,
        "por_categoria": {},
    }
    acumulado = reduce(consolidar_acumulador, transformadas, estado_inicial)
    return finalizar_resumen(acumulado)