"""
Configuração de logging para a aplicação

Define formatação e níveis de log apropriados para desenvolvimento e produção.
"""

import logging
import sys
from app.config import settings

def setup_logging():
    """Configura o sistema de logging da aplicação"""
    
    # Formato dos logs - inclui timestamp, nível, módulo e mensagem
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Configuração básica
    logging.basicConfig(
        level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
        format=log_format,
        handlers=[
            logging.StreamHandler(sys.stdout),
            # TODO: Adicionar RotatingFileHandler para produção
        ]
    )
    
    # Reduz verbosidade de bibliotecas externas
    logging.getLogger("aio_pika").setLevel(logging.WARNING)
    logging.getLogger("asyncio").setLevel(logging.WARNING)
    
    # Logger principal da aplicação
    logger = logging.getLogger("app")
    logger.info("Sistema de logging configurado")
    
    return logger