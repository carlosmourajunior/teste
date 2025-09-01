import aio_pika
import json
import asyncio
from app.config import settings

async def start_dlq_consumer():
    """Consumidor da Dead Letter Queue - Recebe mensagens que falharam após todas as tentativas"""
    connection = await aio_pika.connect_robust(settings.RABBITMQ_URL)
    channel = await connection.channel()
    
    # Declara a fila
    queue = await channel.declare_queue(settings.FILA_DLQ, durable=True)
    
    async def process_message(message: aio_pika.IncomingMessage):
        async with message.process():
            try:
                # Decodifica a mensagem
                data = json.loads(message.body.decode())
                trace_id = data["traceId"]
                mensagem_id = data["mensagemId"]
                tipo_notificacao = data["tipoNotificacao"]
                
                # Apenas loga a mensagem que chegou na DLQ
                print(f"[DLQ] Mensagem recebida na Dead Letter Queue:")
                print(f"  TraceId: {trace_id}")
                print(f"  MensagemId: {mensagem_id}")
                print(f"  Tipo: {tipo_notificacao}")
                print(f"  Conteúdo: {data['conteudoMensagem']}")
                print(f"  Esta mensagem não será mais processada.")
                print("=" * 50)
                    
            except Exception as e:
                print(f"[DLQ] Erro ao processar mensagem na DLQ: {e}")
    
    # Configura o consumidor
    await queue.consume(process_message)
    
    print(f"[DLQ] Consumidor iniciado para fila: {settings.FILA_DLQ}")
    
    # Mantém o consumidor rodando
    try:
        await asyncio.Future()  # run forever
    finally:
        await connection.close()