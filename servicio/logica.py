PEDIDOS = {
    "PED-1001": "en transito, llega en 2 dias habiles",
    "PED-1002": "entregado",
}


def responder(pregunta: str) -> tuple[str, list[str]]:
    texto = pregunta.casefold()
    if "devol" in texto or "reembols" in texto:
        return "Tienes 30 días desde la compra para devolver.", ["manual.pdf"]
    if any(palabra in texto for palabra in ("envio", "envío", "entrega")):
        return "Los envíos tardan 5 días hábiles.", ["manual.pdf"]
    return "No encuentro esa información en el manual.", []


def estado_envio(pedido_id: str) -> str:
    return PEDIDOS.get(pedido_id, "sin informacion")
