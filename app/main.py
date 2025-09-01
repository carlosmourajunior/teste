from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
import uuid
import asyncio
from contextlib import asynccontextmanager

from app.models import NotificationRequest, NotificationResponse, NotificationStatus
from app.services import status_service
from app.services.rabbitmq_service import rabbitmq_service
from app.config import settings
from app.config.logging import setup_logging
from app.consumers.entrada_consumer import start_entrada_consumer
from app.consumers.retry_consumer import start_retry_consumer
from app.consumers.validacao_consumer import start_validacao_consumer
from app.consumers.dlq_consumer import start_dlq_consumer

# Configura logging no início da aplicação
logger = setup_logging()

# Lista para armazenar tasks dos consumidores
consumer_tasks = []

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Iniciando conexão com RabbitMQ...")
    await rabbitmq_service.connect()
    
    # Inicia todos os consumidores - poderia ser melhorado com um pool de workers
    logger.info("Iniciando consumidores...")
    consumer_tasks.extend([
        asyncio.create_task(start_entrada_consumer()),
        asyncio.create_task(start_retry_consumer()),
        asyncio.create_task(start_validacao_consumer()),
        asyncio.create_task(start_dlq_consumer())
    ])
    logger.info("Sistema iniciado com sucesso!")
    
    yield
    
    # Shutdown - cleanup necessário para evitar memory leaks
    logger.info("Parando consumidores...")
    for task in consumer_tasks:
        task.cancel()
    
    logger.info("Fechando conexão com RabbitMQ...")
    await rabbitmq_service.close()

app = FastAPI(
    title="Pipeline de Processamento Assíncrono",
    description="Backend para processamento assíncrono de notificações com RabbitMQ",
    version="1.0.0",
    lifespan=lifespan
)

@app.post("/api/notificar", response_model=NotificationResponse)
async def enviar_notificacao(request: NotificationRequest):
    """
    Endpoint para envio de notificação
    
    Recebe uma notificação e a coloca na fila para processamento assíncrono.
    Retorna imediatamente com um trace_id para acompanhamento.
    """
    try:
        # Gera traceId único - usando UUID4 por ser mais seguro
        trace_id = status_service.create_trace(
            request.mensagemId,
            request.conteudoMensagem,
            request.tipoNotificacao
        )
        
        # Monta payload para o RabbitMQ
        message = {
            "traceId": trace_id,
            "mensagemId": request.mensagemId,
            "conteudoMensagem": request.conteudoMensagem,
            "tipoNotificacao": request.tipoNotificacao
        }
        
        # Publica na fila de entrada - TODO: adicionar retry aqui se falhar
        await rabbitmq_service.publish_message(settings.FILA_ENTRADA, message)
        
        logger.info(f"Notificação recebida - TraceId: {trace_id}, Tipo: {request.tipoNotificacao}")
        
        return NotificationResponse(
            mensagemId=request.mensagemId,
            traceId=trace_id,
            status="RECEBIDO"
        )
        
    except Exception as e:
        logger.error(f"Erro ao processar notificação: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Erro interno: {str(e)}")

@app.get("/api/notificacao/status/{trace_id}", response_model=NotificationStatus)
async def consultar_status(trace_id: str):
    """Endpoint para consulta de status de notificação"""
    status = status_service.get_status(trace_id)
    
    if not status:
        raise HTTPException(status_code=404, detail="TraceId não encontrado")
    
    return status

@app.get("/")
async def root():
    """Health check endpoint - mantido simples por questões de performance"""
    return {
        "message": "Pipeline de Processamento Assíncrono - Online",
        "version": "1.0.0",
        "status": "healthy"
    }