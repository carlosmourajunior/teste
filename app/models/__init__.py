from pydantic import BaseModel, Field
from typing import Optional
import uuid

class NotificationRequest(BaseModel):
    mensagemId: Optional[str] = Field(default_factory=lambda: str(uuid.uuid4()))
    conteudoMensagem: str
    tipoNotificacao: str

class NotificationResponse(BaseModel):
    mensagemId: str
    traceId: str
    status: str

class NotificationStatus(BaseModel):
    traceId: str
    mensagemId: str
    conteudoMensagem: str
    tipoNotificacao: str
    status: str

class MessagePayload(BaseModel):
    traceId: str
    mensagemId: str
    conteudoMensagem: str
    tipoNotificacao: str