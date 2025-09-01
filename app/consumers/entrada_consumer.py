import aio_pika
import json
import asyncio
import random
import logging
from app.services.rabbitmq_service import rabbitmq_service
from app.services import status_service
from app.config import settings

# Logger específico para este consumidor
logger = logging.getLogger(__name__)

async def start_entrada_consumer():
    """
    Consumidor da fila de entrada - Primeira etapa de processamento
    
    Esta é a primeira etapa do pipeline. Aqui simulamos algum processamento inicial
    que pode falhar (ex: validação de dados, chamada para API externa, etc.)
    """
    connection = await aio_pika.connect_robust(settings.RABBITMQ_URL)
    channel = await connection.channel()
    
    # Configura QoS para processar uma mensagem por vez - evita sobrecarga
    await channel.set_qos(prefetch_count=1)
    
    queue = await channel.declare_queue(settings.FILA_ENTRADA, durable=True)
    
    async def process_message(message: aio_pika.IncomingMessage):
        async with message.process():
            try:
                data = json.loads(message.body.decode())
                trace_id = data["traceId"]
                
                logger.info(f"[ENTRADA] Processando mensagem: {trace_id}")
                
                # Simula falha aleatória - na vida real seria algo como timeout de API
                failure_rate = 0.125  # 12.5% - ajustável via config
                if random.random() < failure_rate:
                    logger.warning(f"[ENTRADA] Falha simulada no processamento: {trace_id}")
                    
                    status_service.update_status(trace_id, "FALHA_PROCESSAMENTO_INICIAL")
                    
                    # Envia para retry - na vida real poderia ter um delay aqui
                    await rabbitmq_service.publish_message(settings.FILA_RETRY, data)
                else:
                    # Simula processamento real - ex: validação, enriquecimento de dados
                    processing_time = random.uniform(1, 1.5)
                    await asyncio.sleep(processing_time)
                    
                    logger.info(f"[ENTRADA] Processamento concluído: {trace_id}")
                    
                    status_service.update_status(trace_id, "PROCESSADO_INTERMEDIARIO")
                    
                    # Próxima etapa do pipeline
                    await rabbitmq_service.publish_message(settings.FILA_VALIDACAO, data)
                    
            except json.JSONDecodeError as e:
                logger.error(f"[ENTRADA] Erro ao decodificar JSON: {e}")
            except Exception as e:
                logger.error(f"[ENTRADA] Erro inesperado: {e}")
                # Em produção, enviaríamos para DLQ após algumas tentativas
    
    await queue.consume(process_message)
    
    logger.info(f"[ENTRADA] Consumidor ativo na fila: {settings.FILA_ENTRADA}")
    
    # Mantém o consumidor ativo
    try:
        await asyncio.Future()  # roda indefinidamente
    except asyncio.CancelledError:
        logger.info("[ENTRADA] Consumidor sendo finalizado...")
    finally:
        await connection.close()