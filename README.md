# Pipeline de Processamento Assíncrono com FastAPI e RabbitMQ

## Visão Geral

Este projeto implementa um sistema de processamento assíncrono de notificações usando FastAPI como backend e RabbitMQ como message broker. O sistema foi desenvolvido para ser escalável e resiliente, com tratamento de falhas e reprocessamento automático.

**Principais funcionalidades:**
- Pipeline de processamento em múltiplas etapas
- Sistema de retry automático para falhas transientes  
- Dead Letter Queue para mensagens irrecuperáveis
- Rastreamento completo do status de cada notificação
- API REST para envio e consulta de notificações

## Arquitetura do Sistema

O sistema segue uma arquitetura baseada em filas com as seguintes etapas:

1. **Recepção** - API recebe notificação e gera trace_id
2. **Processamento Inicial** - Validação e enriquecimento 
3. **Retry** - Reprocessamento em caso de falhas
4. **Validação/Envio** - Envio final baseado no tipo
5. **DLQ** - Mensagens que falharam após todas as tentativas

## Estrutura do Projeto

```
teste/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── models/
│   │   ├── __init__.py
│   │   └── notification.py
│   ├── consumers/
│   │   ├── __init__.py
│   │   ├── entrada_consumer.py
│   │   ├── retry_consumer.py
│   │   ├── validacao_consumer.py
│   │   └── dlq_consumer.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── rabbitmq_service.py
│   │   └── status_service.py
│   └── config/
│       ├── __init__.py
│       └── settings.py
├── tests/
│   ├── __init__.py
│   └── test_rabbitmq_service.py
├── requirements.txt
├── .env
└── README.md
```

## Configuração

### Usando Docker (Recomendado)

1. Certifique-se de ter o Docker e Docker Compose instalados
2. Clone o projeto e navegue até o diretório
3. Execute o comando para iniciar todos os serviços:

**Windows:**
```cmd
manage.bat start
```

**Linux/Mac:**
```bash
chmod +x manage.sh
./manage.sh start
```

### Configuração Manual (Opcional)

1. Instale as dependências:
```bash
pip install -r requirements.txt
```

2. Configure as variáveis de ambiente no arquivo `.env`:
```
RABBITMQ_URL=amqp://guest:guest@localhost:5672/
```

3. Execute o RabbitMQ (Docker):
```bash
docker run -d --name rabbitmq -p 5672:5672 -p 15672:15672 rabbitmq:3-management
```

## Execução

### Com Docker
```bash
# Iniciar todos os serviços
manage.bat start          # Windows
./manage.sh start         # Linux/Mac

# Parar todos os serviços  
manage.bat stop           # Windows
./manage.sh stop          # Linux/Mac

# Ver logs
manage.bat logs           # Windows
./manage.sh logs          # Linux/Mac
```

### Manual
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Endpoints

### POST /api/notificar
Envia uma nova notificação para processamento.

**Payload:**
```json
{
  "mensagemId": "uuid4",
  "conteudoMensagem": "Conteúdo da notificação",
  "tipoNotificacao": "EMAIL"
}
```

**Resposta:**
```json
{
  "mensagemId": "uuid4",
  "traceId": "uuid4",
  "status": "RECEBIDO"
}
```

### GET /api/notificacao/status/{traceId}
Consulta o status de uma notificação.

**Resposta:**
```json
{
  "traceId": "uuid4",
  "mensagemId": "uuid4",
  "conteudoMensagem": "Conteúdo da notificação",
  "tipoNotificacao": "EMAIL",
  "status": "ENVIADO_SUCESSO"
}
```

## Pipeline de Processamento

1. **Entrada** (`fila.notificacao.entrada.[SEU-NOME]`)
   - Processa notificações recebidas
   - 10-15% chance de falha
   - Sucesso → `fila.notificacao.validacao.[SEU-NOME]`
   - Falha → `fila.notificacao.retry.[SEU-NOME]`

2. **Retry** (`fila.notificacao.retry.[SEU-NOME]`)
   - Reprocessa notificações que falharam
   - 20% chance de falha
   - Sucesso → `fila.notificacao.validacao.[SEU-NOME]`
   - Falha → `fila.notificacao.dlq.[SEU-NOME]`

3. **Validação/Envio** (`fila.notificacao.validacao.[SEU-NOME]`)
   - Processa envio final baseado no tipo
   - 5% chance de falha
   - Sucesso → Status "ENVIADO_SUCESSO"
   - Falha → `fila.notificacao.dlq.[SEU-NOME]`

4. **Dead Letter Queue** (`fila.notificacao.dlq.[SEU-NOME]`)
   - Recebe mensagens que falharam em todas as tentativas
   - Apenas loga a mensagem

## Status Possíveis

- `RECEBIDO`: Notificação recebida
- `PROCESSADO_INTERMEDIARIO`: Processamento inicial bem-sucedido
- `FALHA_PROCESSAMENTO_INICIAL`: Falha no processamento inicial
- `REPROCESSADO_COM_SUCESSO`: Reprocessamento bem-sucedido
- `FALHA_FINAL_REPROCESSAMENTO`: Falha final no reprocessamento
- `ENVIADO_SUCESSO`: Envio bem-sucedido
- `FALHA_ENVIO_FINAL`: Falha no envio final

## Testes

### Com Docker
```bash
manage.bat test           # Windows
./manage.sh test          # Linux/Mac
```

### Manual
Execute os testes com pytest:
```bash
pytest
```

## Scripts de Gerenciamento

O projeto inclui scripts para facilitar o gerenciamento:

- `manage.bat` (Windows) / `manage.sh` (Linux/Mac)
- Comandos disponíveis:
  - `start` - Inicia todos os serviços
  - `stop` - Para todos os serviços  
  - `restart` - Reinicia todos os serviços
  - `logs` - Exibe logs de todos os serviços
  - `test` - Executa os testes
  - `build` - Constrói as imagens Docker
  - `clean` - Remove containers e volumes
  - `status` - Mostra status dos serviços

## URLs Importantes

- **FastAPI Backend**: http://localhost:8000
- **Documentação da API**: http://localhost:8000/docs
- **RabbitMQ Management**: http://localhost:15672 (guest/guest)