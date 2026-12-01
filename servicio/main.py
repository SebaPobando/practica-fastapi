from typing import Annotated

from fastapi import FastAPI, Path, Query

from servicio import logica
from servicio.esquemas import Consulta, EstadoEnvio, Respuesta

app = FastAPI(
    title="Asistente de soporte",
    version="0.1.0",
    description="Consultas sobre el manual y estados de pedidos con datos simulados.",
)


@app.get("/salud", tags=["sistema"], summary="Comprobar el servicio")
def salud() -> dict[str, str]:
    return {"estado": "ok"}


@app.post(
    "/consultas",
    response_model=Respuesta,
    tags=["consultas"],
    summary="Consultar el manual",
)
def consultar(consulta: Consulta) -> Respuesta:
    """Devuelve la respuesta y las fuentes que la respaldan."""
    texto, fuentes = logica.responder(consulta.pregunta)
    return Respuesta(respuesta=texto, fuentes=fuentes)


@app.get(
    "/envios/{pedido_id}",
    response_model=EstadoEnvio,
    response_model_exclude_none=True,
    tags=["envíos"],
    summary="Consultar el estado de un envío",
)
def consultar_envio(
    pedido_id: Annotated[str, Path(description="Identificador del pedido.", examples=["PED-1001"])],
    detalle: Annotated[bool, Query(description="Incluir el indicador de datos simulados.")] = False,
) -> EstadoEnvio:
    """Devuelve el estado del pedido según los datos simulados."""
    return EstadoEnvio(
        pedido_id=pedido_id,
        estado=logica.estado_envio(pedido_id),
        simulado=True if detalle else None,
    )
