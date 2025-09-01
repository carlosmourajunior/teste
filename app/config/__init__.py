import os
from dotenv import load_dotenv

# Carrega variáveis do .env - importante para desenvolvimento local
load_dotenv()

class Settings:
    """
    Configurações da aplicação
    
    Centraliza todas as configurações em um local, facilitando manutenção
    e permitindo override via variáveis de ambiente.
    """
    
    # Configurações do RabbitMQ
    RABBITMQ_URL: str = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")
    
    # Nome usado nas filas - permite múltiplas instâncias
    SEU_NOME: str = os.getenv("SEU_NOME", "usuario")
    
    # Configurações de filas - geradas dinamicamente
    @property
    def FILA_ENTRADA(self) -> str:
        return f"fila.notificacao.entrada.{self.SEU_NOME}"
    
    @property 
    def FILA_RETRY(self) -> str:
        return f"fila.notificacao.retry.{self.SEU_NOME}"
    
    @property
    def FILA_VALIDACAO(self) -> str:
        return f"fila.notificacao.validacao.{self.SEU_NOME}"
    
    @property
    def FILA_DLQ(self) -> str:
        return f"fila.notificacao.dlq.{self.SEU_NOME}"
    
    # Configurações de retry e timeouts
    MAX_RETRY_ATTEMPTS: int = int(os.getenv("MAX_RETRY_ATTEMPTS", "3"))
    RETRY_DELAY_SECONDS: int = int(os.getenv("RETRY_DELAY_SECONDS", "3"))
    
    # Configurações de log
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

# Instância singleton das configurações
settings = Settings()