from fastapi.testclient import TestClient

from servicio.main import app

PREGUNTA_DEVOLUCION = "¿Cuál es el plazo para devolver un producto?"
ENVIO_ESPERADO = {
    "pedido_id": "PED-1001",
    "estado": "en transito, llega en 2 dias habiles",
}


def documentacion(cliente: TestClient) -> tuple[bool, str]:
    docs = cliente.get("/docs")
    openapi = cliente.get("/openapi.json")
    rutas = openapi.json()["paths"]
    esperadas = {
        "/salud": "get",
        "/consultas": "post",
        "/envios/{pedido_id}": "get",
    }
    completas = all(
        metodo in rutas.get(ruta, {}) for ruta, metodo in esperadas.items()
    )
    correcto = docs.status_code == openapi.status_code == 200 and completas
    return correcto, f"/docs HTTP {docs.status_code}, rutas {sorted(rutas)}"


def campos_documentados(cliente: TestClient) -> tuple[bool, str]:
    modelos = cliente.get("/openapi.json").json()["components"]["schemas"]
    consulta = modelos["Consulta"]["properties"]["pregunta"]
    sin_descripcion = [
        f"{nombre}.{campo}"
        for nombre in ("Consulta", "Respuesta", "EstadoEnvio")
        for campo, datos in modelos[nombre]["properties"].items()
        if not datos.get("description")
    ]
    tiene_ejemplo = bool(consulta.get("examples"))
    return (
        not sin_descripcion and tiene_ejemplo,
        f"campos sin descripción: {sin_descripcion}, ejemplo: {tiene_ejemplo}",
    )


def forma_de_respuesta(cliente: TestClient) -> tuple[bool, str]:
    respuesta = cliente.post("/consultas", json={"pregunta": PREGUNTA_DEVOLUCION})
    campos = set(respuesta.json())
    return (
        respuesta.status_code == 200 and campos == {"respuesta", "fuentes"},
        f"HTTP {respuesta.status_code}, campos {sorted(campos)}",
    )


def plazo_y_fuente(cliente: TestClient) -> tuple[bool, str]:
    respuesta = cliente.post("/consultas", json={"pregunta": PREGUNTA_DEVOLUCION})
    datos = respuesta.json()
    correcto = (
        respuesta.status_code == 200
        and "30 días" in datos.get("respuesta", "")
        and "manual.pdf" in datos.get("fuentes", [])
    )
    return correcto, f"HTTP {respuesta.status_code}, cuerpo {datos}"


def consulta_sin_respaldo(cliente: TestClient) -> tuple[bool, str]:
    respuesta = cliente.post("/consultas", json={"pregunta": "¿Venden gift cards?"})
    datos = respuesta.json()
    correcto = (
        respuesta.status_code == 200
        and set(datos) == {"respuesta", "fuentes"}
        and datos["respuesta"].startswith("No encuentro")
        and datos["fuentes"] == []
    )
    return correcto, f"HTTP {respuesta.status_code}, cuerpo {datos}"


def estado_del_envio(cliente: TestClient) -> tuple[bool, str]:
    respuesta = cliente.get("/envios/PED-1001")
    datos = respuesta.json()
    return respuesta.status_code == 200 and datos == ENVIO_ESPERADO, str(datos)


def estado_con_detalle(cliente: TestClient) -> tuple[bool, str]:
    detallado = cliente.get("/envios/PED-1001", params={"detalle": "true"})
    normal = cliente.get("/envios/PED-1001", params={"detalle": "false"})
    datos = detallado.json()
    correcto = (
        detallado.status_code == normal.status_code == 200
        and datos == {**ENVIO_ESPERADO, "simulado": True}
        and normal.json() == ENVIO_ESPERADO
    )
    return correcto, f"detalle=true: {datos}, detalle=false: {normal.json()}"


def pedido_desconocido(cliente: TestClient) -> tuple[bool, str]:
    respuesta = cliente.get("/envios/PED-9999")
    datos = respuesta.json()
    esperado = {"pedido_id": "PED-9999", "estado": "sin informacion"}
    return respuesta.status_code == 200 and datos == esperado, str(datos)


def salud_del_servicio(cliente: TestClient) -> tuple[bool, str]:
    respuesta = cliente.get("/salud")
    datos = respuesta.json()
    return respuesta.status_code == 200 and datos == {"estado": "ok"}, str(datos)


def consulta_incompleta(cliente: TestClient) -> tuple[bool, str]:
    respuesta = cliente.post("/consultas", json={})
    return respuesta.status_code == 422, f"HTTP {respuesta.status_code}"


COMPROBACIONES = (
    ("DOC-1 Documentación y rutas", documentacion),
    ("DOC-2 Campos descritos y ejemplo de entrada", campos_documentados),
    ("CA-01 Forma de la respuesta", forma_de_respuesta),
    ("CA-02 Plazo de devolución y fuente", plazo_y_fuente),
    ("CA-03 Consulta sin respaldo", consulta_sin_respaldo),
    ("CA-04 Estado del envío", estado_del_envio),
    ("Detalle del envío", estado_con_detalle),
    ("Pedido desconocido", pedido_desconocido),
    ("Salud del servicio", salud_del_servicio),
    ("Consulta sin campo obligatorio", consulta_incompleta),
)


def verificar(cliente: TestClient) -> bool:
    total = 0
    for nombre, comprobar in COMPROBACIONES:
        try:
            correcto, evidencia = comprobar(cliente)
        except Exception as error:
            correcto, evidencia = False, f"{type(error).__name__}: {error}"

        resultado = "PASA" if correcto else "FALLA"
        print(f"{resultado} {nombre} -> {evidencia}")
        total += correcto

    print(f"\n{total} de {len(COMPROBACIONES)} comprobaciones cumplidas")
    return total == len(COMPROBACIONES)


if __name__ == "__main__":
    with TestClient(app) as cliente:
        correcto = verificar(cliente)
    raise SystemExit(0 if correcto else 1)
