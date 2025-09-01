from typing import Dict, Any
import uuid
from app.models import NotificationStatus

class StatusService:
    def __init__(self):
        # Estrutura em memória para armazenar status das notificações
        self._status_storage: Dict[str, Dict[str, Any]] = {}
    
    def create_trace(self, mensagem_id: str, conteudo_mensagem: str, tipo_notificacao: str) -> str:
        """Cria um novo trace para uma notificação"""
        trace_id = str(uuid.uuid4())
        
        self._status_storage[trace_id] = {
            "traceId": trace_id,
            "mensagemId": mensagem_id,
            "conteudoMensagem": conteudo_mensagem,
            "tipoNotificacao": tipo_notificacao,
            "status": "RECEBIDO"
        }
        
        return trace_id
    
    def update_status(self, trace_id: str, status: str) -> bool:
        """Atualiza o status de uma notificação"""
        if trace_id in self._status_storage:
            self._status_storage[trace_id]["status"] = status
            return True
        return False
    
    def get_status(self, trace_id: str) -> NotificationStatus | None:
        """Recupera o status de uma notificação"""
        if trace_id in self._status_storage:
            data = self._status_storage[trace_id]
            return NotificationStatus(**data)
        return None

# Instância global do serviço de status
status_service = StatusService()