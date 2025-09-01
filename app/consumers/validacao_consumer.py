import aio_pika
import json
import asyncio
import random
from app.services.rabbitmq_service import rabbitmq_service
from app.services import status_service
from app.config import settings

async def start_validacao_consumer():
    """Consumidor da fila de validação - Etapa final de validação/envio"""
    connection = await aio_pika.connect_robust(settings.RABBITMQ_URL)
    channel = await connection.channel()
    
    # Declara a fila
    queue = await channel.declare_queue(settings.FILA_VALIDACAO, durable=True)
    
    async def process_message(message: aio_pika.IncomingMessage):
        async with message.process():
            try:
                # Decodifica a mensagem
                data = json.loads(message.body.decode())
                trace_id = data["traceId"]
                tipo_notificacao = data["tipoNotificacao"]
                
                print(f"[VALIDACAO] Processando envio final: {trace_id} - Tipo: {tipo_notificacao}")
                
                # Simula o processamento baseado no tipo de notificação
                tempo_processamento = random.uniform(0.5, 1)
                await asyncio.sleep(tempo_processamento)
                
                # Simulação de falha no envio (5%)
                if random.random() < 0.05:
                    print(f"[VALIDACAO] Falha no envio final: {trace_id}")
                    
                    # Atualiza status para falha no envio
                    status_service.update_status(trace_id, "FALHA_ENVIO_FINAL")
                    
                    # Publica na DLQ
                    await rabbitmq_service.publish_message(settings.FILA_DLQ, data)
                else:
                    print(f"[VALIDACAO] Envio bem-sucedido: {trace_id} - Tipo: {tipo_notificacao}")
                    
                    # Atualiza status para enviado com sucesso
                    status_service.update_status(trace_id, "ENVIADO_SUCESSO")
                    
            except Exception as e:
                print(f"[VALIDACAO] Erro ao processar envio: {e}")
    
    # Configura o consumidor
    await queue.consume(process_message)
    
    print(f"[VALIDACAO] Consumidor iniciado para fila: {settings.FILA_VALIDACAO}")
    
    # Mantém o consumidor rodando
    try:
        await asyncio.Future()  # run forever
    finally:
        await connection.close()