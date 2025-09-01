import pytest
import json
from unittest.mock import AsyncMock, MagicMock, patch
from app.services.rabbitmq_service import RabbitMQService

@pytest.mark.asyncio
class TestRabbitMQService:
    """Testes unitários para o serviço RabbitMQ"""
    
    def setup_method(self):
        """Setup para cada teste"""
        self.rabbitmq_service = RabbitMQService()
    
    @patch('app.services.rabbitmq_service.aio_pika.connect_robust')
    async def test_connect_success(self, mock_connect):
        """Testa conexão bem-sucedida com RabbitMQ"""
        # Arrange
        mock_connection = AsyncMock()
        mock_channel = AsyncMock()
        mock_connect.return_value = mock_connection
        mock_connection.channel.return_value = mock_channel
        
        # Act
        await self.rabbitmq_service.connect()
        
        # Assert
        mock_connect.assert_called_once_with(
            "amqp://guest:guest@rabbitmq:5672/",
            heartbeat=600,
            blocked_connection_timeout=300
        )
        mock_connection.channel.assert_called_once()
        assert self.rabbitmq_service.connection == mock_connection
        assert self.rabbitmq_service.channel == mock_channel
    
    @patch('app.services.rabbitmq_service.aio_pika.connect_robust')
    async def test_declare_queues(self, mock_connect):
        """Testa declaração das filas necessárias"""
        # Arrange
        mock_connection = AsyncMock()
        mock_channel = AsyncMock()
        mock_connect.return_value = mock_connection
        mock_connection.channel.return_value = mock_channel
        
        # Act
        await self.rabbitmq_service.connect()
        
        # Assert
        # Verifica se declare_queue foi chamado 4 vezes (uma para cada fila)
        assert mock_channel.declare_queue.call_count == 4
        
        # Verifica se as filas corretas foram declaradas
        call_args_list = mock_channel.declare_queue.call_args_list
        queue_names = [call[0][0] for call in call_args_list]
        
        expected_queues = [
            "fila.notificacao.entrada.usuario",
            "fila.notificacao.retry.usuario", 
            "fila.notificacao.validacao.usuario",
            "fila.notificacao.dlq.usuario"
        ]
        
        for expected_queue in expected_queues:
            assert expected_queue in queue_names
    
    @patch('app.services.rabbitmq_service.aio_pika.Message')
    @patch('app.services.rabbitmq_service.aio_pika.connect_robust')
    async def test_publish_message_success(self, mock_connect, mock_message_class):
        """Testa publicação bem-sucedida de mensagem"""
        # Arrange
        mock_connection = AsyncMock()
        mock_channel = AsyncMock()
        mock_exchange = AsyncMock()
        mock_message = MagicMock()
        
        mock_connect.return_value = mock_connection
        mock_connection.channel.return_value = mock_channel
        mock_channel.default_exchange = mock_exchange
        mock_message_class.return_value = mock_message
        
        queue_name = "fila.notificacao.entrada.usuario"
        message_data = {
            "traceId": "test-trace-id",
            "mensagemId": "test-message-id",
            "conteudoMensagem": "Teste de mensagem",
            "tipoNotificacao": "EMAIL"
        }
        
        # Setup da conexão
        await self.rabbitmq_service.connect()
        
        # Act
        await self.rabbitmq_service.publish_message(queue_name, message_data)
        
        # Assert
        # Verifica se a mensagem foi criada corretamente
        mock_message_class.assert_called_once()
        call_args = mock_message_class.call_args
        
        # Verifica o conteúdo da mensagem
        message_body = call_args[0][0]
        assert json.loads(message_body.decode()) == message_data
        
        # Verifica se a mensagem foi publicada no exchange correto
        mock_exchange.publish.assert_called_once_with(
            mock_message,
            routing_key=queue_name
        )
    
    @patch('app.services.rabbitmq_service.aio_pika.connect_robust')
    async def test_publish_message_auto_connect(self, mock_connect):
        """Testa se publish_message conecta automaticamente quando não há conexão"""
        # Arrange
        mock_connection = AsyncMock()
        mock_channel = AsyncMock()
        mock_exchange = AsyncMock()
        
        mock_connect.return_value = mock_connection
        mock_connection.channel.return_value = mock_channel
        mock_channel.default_exchange = mock_exchange
        
        queue_name = "test-queue"
        message_data = {"test": "data"}
        
        # Act
        await self.rabbitmq_service.publish_message(queue_name, message_data)
        
        # Assert
        # Verifica se connect foi chamado automaticamente
        mock_connect.assert_called_once()
        mock_exchange.publish.assert_called_once()
    
    @patch('app.services.rabbitmq_service.aio_pika.connect_robust')
    async def test_close_connection(self, mock_connect):
        """Testa fechamento da conexão"""
        # Arrange
        mock_connection = AsyncMock()
        mock_channel = AsyncMock()
        mock_connect.return_value = mock_connection
        mock_connection.channel.return_value = mock_channel
        
        # Setup da conexão
        await self.rabbitmq_service.connect()
        
        # Act
        await self.rabbitmq_service.close()
        
        # Assert
        mock_channel.close.assert_called_once()
        mock_connection.close.assert_called_once()

@pytest.mark.asyncio 
async def test_publish_message_with_correct_parameters():
    """Teste adicional focado na validação dos parâmetros de publicação"""
    # Arrange
    service = RabbitMQService()
    
    with patch('app.services.rabbitmq_service.aio_pika.connect_robust') as mock_connect, \
         patch('app.services.rabbitmq_service.aio_pika.Message') as mock_message_class:
        
        mock_connection = AsyncMock()
        mock_channel = AsyncMock()
        mock_exchange = AsyncMock()
        mock_message = MagicMock()
        
        mock_connect.return_value = mock_connection
        mock_connection.channel.return_value = mock_channel
        mock_channel.default_exchange = mock_exchange
        mock_message_class.return_value = mock_message
        
        expected_queue = "fila.notificacao.entrada.usuario"
        expected_message = {
            "traceId": "abc-123",
            "mensagemId": "msg-456", 
            "conteudoMensagem": "Conteúdo de teste",
            "tipoNotificacao": "SMS"
        }
        
        # Act
        await service.publish_message(expected_queue, expected_message)
        
        # Assert
        # Verifica se a função foi chamada com a fila correta
        mock_exchange.publish.assert_called_once()
        call_args = mock_exchange.publish.call_args
        
        # Verifica o routing_key (nome da fila)
        assert call_args.kwargs['routing_key'] == expected_queue
        
        # Verifica se a mensagem foi serializada corretamente
        mock_message_class.assert_called_once()
        message_creation_args = mock_message_class.call_args[0]
        
        # Desserializa e verifica o conteúdo
        actual_message = json.loads(message_creation_args[0].decode())
        assert actual_message == expected_message