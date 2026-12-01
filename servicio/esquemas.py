from pydantic import BaseModel, Field


class Consulta(BaseModel):
    pregunta: str = Field(
        description="Pregunta sobre el manual de la tienda.",
        examples=["¿Cuál es el plazo para devolver un producto?"],
    )


class Respuesta(BaseModel):
    respuesta: str = Field(description="Texto de la respuesta del asistente.")
    fuentes: list[str] = Field(
        description="Fuentes que respaldan la respuesta. Lista vacía si no hay respaldo.",
    )


class EstadoEnvio(BaseModel):
    pedido_id: str = Field(description="Identificador del pedido consultado.")
    estado: str = Field(description="Estado del pedido según los datos simulados.")
    simulado: bool | None = Field(
        default=None,
        description="Indica que los datos son simulados cuando se solicita el detalle.",
    )
