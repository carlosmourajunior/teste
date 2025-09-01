import aio_pika
import json
import asyncio
import random
from app.services.rabbitmq_service import rabbitmq_service
from app.services import status_service
from app.config import settings

async def start_retry_consumer():
    """Consumidor da fila de retry - Reprocessamento de mensagens que falharam"""
    connection = await aio_pika.connect_robust(settings.RABBITMQ_URL)
    channel = await connection.channel()
    
    # Declara a fila
    queue = await channel.declare_queue(settings.FILA_RETRY, durable=True)
    
    async def process_message(message: aio_pika.IncomingMessage):
        async with message.process():
            try:
                # Decodifica a mensagem
                data = json.loads(message.body.decode())
                trace_id = data["traceId"]
                
                print(f"[RETRY] Reprocessando mensagem: {trace_id}")
                
                # Simula atraso antes do reprocessamento (3 segundos)
                await asyncio.sleep(3)
                
                # Simulação de falha no reprocessamento (20%)
                if random.random() < 0.2:
                    print(f"[RETRY] Falha final no reprocessamento: {trace_id}")
                    
                    # Atualiza status para falha final
                    status_service.update_status(trace_id, "FALHA_FINAL_REPROCESSAMENTO")
                    
                    # Publica na DLQ
                    await rabbitmq_service.publish_message(settings.FILA_DLQ, data)
                else:
                    print(f"[RETRY] Reprocessamento bem-sucedido: {trace_id}")
                    
                    # Atualiza status para reprocessado com sucesso
                    status_service.update_status(trace_id, "REPROCESSADO_COM_SUCESSO")
                    
                    # Publica na fila de validação
                    await rabbitmq_service.publish_message(settings.FILA_VALIDACAO, data)
                    
            except Exception as e:
                print(f"[RETRY] Erro ao reprocessar mensagem: {e}")
    
    # Configura o consumidor
    await queue.consume(process_message)
    
    print(f"[RETRY] Consumidor iniciado para fila: {settings.FILA_RETRY}")
    
    # Mantém o consumidor rodando
    try:
        await asyncio.Future()  # run forever
    finally:
        await connection.close()