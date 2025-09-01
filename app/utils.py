"""
Utilitários comuns para o projeto

Funções auxiliares que são reutilizadas em diferentes partes do sistema.
"""

import uuid
import time
from datetime import datetime
from typing import Dict, Any

def generate_trace_id() -> str:
    """
    Gera um trace_id único para rastreamento
    
    Usa UUID4 por ser criptograficamente seguro e evitar colisões.
    """
    return str(uuid.uuid4())

def generate_message_id() -> str:
    """Gera um ID único para mensagens"""
    return str(uuid.uuid4())

def get_timestamp() -> float:
    """Retorna timestamp atual em segundos"""
    return time.time()

def format_timestamp(timestamp: float = None) -> str:
    """
    Formata timestamp para exibição
    
    Args:
        timestamp: Timestamp em segundos (usa atual se None)
    """
    if timestamp is None:
        timestamp = get_timestamp()
    
    return datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M:%S")

def sanitize_message_content(content: str) -> str:
    """
    Sanitiza conteúdo de mensagem removendo caracteres perigosos
    
    Em produção, seria mais robusto com bibliotecas específicas.
    """
    if not content:
        return ""
    
    # Remove caracteres de controle básicos
    sanitized = content.replace('\x00', '').replace('\r', '').replace('\n', ' ')
    
    # Limita tamanho para evitar spam
    max_length = 1000
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length] + "..."
    
    return sanitized.strip()

def validate_notification_type(notification_type: str) -> bool:
    """
    Valida se o tipo de notificação é suportado
    
    Args:
        notification_type: Tipo da notificação
        
    Returns:
        True se válido, False caso contrário
    """
    valid_types = {"EMAIL", "SMS", "PUSH", "SLACK", "WEBHOOK"}
    return notification_type.upper() in valid_types

def create_error_response(error_code: str, message: str, trace_id: str = None) -> Dict[str, Any]:
    """
    Cria resposta padronizada de erro
    
    Args:
        error_code: Código do erro
        message: Mensagem de erro
        trace_id: ID de rastreamento (opcional)
    """
    response = {
        "error": True,
        "error_code": error_code,
        "message": message,
        "timestamp": get_timestamp()
    }
    
    if trace_id:
        response["trace_id"] = trace_id
    
    return response