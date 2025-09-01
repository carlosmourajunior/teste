import aio_pika
import json
import asyncio
import logging
from typing import Optional
from app.config import settings

logger = logging.getLogger(__name__)

class RabbitMQService:
    """
    Serviço para gerenciamento de conexões e operações com RabbitMQ
    
    Mantém uma conexão persistente e reutilizável para evitar overhead
    de criação/destruição de conexões a cada operação.
    """
    
    def __init__(self):
        self.connection: Optional[aio_pika.Connection] = None
        self.channel: Optional[aio_pika.Channel] = None
        self._connection_lock = asyncio.Lock()  # Thread safety
    
    async def connect(self):
        """Estabelece conexão robusta com RabbitMQ"""
        async with self._connection_lock:
            if not self.connection or self.connection.is_closed:
                try:
                    logger.info("Conectando ao RabbitMQ...")
                    self.connection = await aio_pika.connect_robust(
                        settings.RABBITMQ_URL,
                        heartbeat=600,  # Heartbeat de 10 minutos
                        blocked_connection_timeout=300  # Timeout de 5 minutos
                    )
                    self.channel = await self.connection.channel()
                    
                    # Configurações de performance
                    await self.channel.set_qos(prefetch_count=10)
                    
                    await self._declare_queues()
                    logger.info("Conexão com RabbitMQ estabelecida com sucesso")
                except Exception as e:
                    logger.error(f"Erro ao conectar com RabbitMQ: {e}")
                    raise
    
    async def _declare_queues(self):
        """Declara todas as filas do pipeline"""
        queues_config = [
            {"name": settings.FILA_ENTRADA, "durable": True},
            {"name": settings.FILA_RETRY, "durable": True},
            {"name": settings.FILA_VALIDACAO, "durable": True},
            {"name": settings.FILA_DLQ, "durable": True}
        ]
        
        for queue_config in queues_config:
            try:
                await self.channel.declare_queue(
                    queue_config["name"], 
                    durable=queue_config["durable"]
                )
                logger.debug(f"Fila declarada: {queue_config['name']}")
            except Exception as e:
                logger.error(f"Erro ao declarar fila {queue_config['name']}: {e}")
                raise
    
    async def publish_message(self, queue_name: str, message: dict):
        """
        Publica mensagem em uma fila específica
        
        Args:
            queue_name: Nome da fila de destino
            message: Dicionário com os dados da mensagem
        """
        if not self.channel:
            await self.connect()
        
        try:
            message_body = json.dumps(message, ensure_ascii=False)
            
            await self.channel.default_exchange.publish(
                aio_pika.Message(
                    message_body.encode('utf-8'),
                    delivery_mode=aio_pika.DeliveryMode.PERSISTENT,  # Persistência
                    content_type='application/json'
                ),
                routing_key=queue_name
            )
            
            logger.debug(f"Mensagem publicada na fila {queue_name}")
            
        except Exception as e:
            logger.error(f"Erro ao publicar mensagem na fila {queue_name}: {e}")
            raise
    
    async def close(self):
        """Fecha conexões com RabbitMQ de forma limpa"""
        try:
            if self.channel:
                await self.channel.close()
                logger.debug("Canal RabbitMQ fechado")
            if self.connection:
                await self.connection.close()
                logger.debug("Conexão RabbitMQ fechada")
        except Exception as e:
            logger.warning(f"Erro ao fechar conexão RabbitMQ: {e}")

# Instância singleton - padrão comum para este tipo de serviço
rabbitmq_service = RabbitMQService()