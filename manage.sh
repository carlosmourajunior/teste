#!/bin/bash

echo "=== Pipeline de Processamento Assíncrono - Scripts de Gerenciamento ==="
echo ""

case "$1" in
    "start")
        echo "🚀 Iniciando todos os serviços..."
        docker-compose up -d
        echo ""
        echo "✅ Serviços iniciados!"
        echo "📊 RabbitMQ Management: http://localhost:15672 (guest/guest)"
        echo "🔗 FastAPI Backend: http://localhost:8000"
        echo "📖 Documentação API: http://localhost:8000/docs"
        ;;
    
    "stop")
        echo "🛑 Parando todos os serviços..."
        docker-compose down
        echo "✅ Serviços parados!"
        ;;
    
    "restart")
        echo "🔄 Reiniciando todos os serviços..."
        docker-compose restart
        echo "✅ Serviços reiniciados!"
        ;;
    
    "logs")
        echo "📋 Exibindo logs dos serviços..."
        docker-compose logs -f
        ;;
    
    "logs-backend")
        echo "📋 Exibindo logs do backend FastAPI..."
        docker-compose logs -f fastapi-backend
        ;;
    
    "logs-rabbitmq")
        echo "📋 Exibindo logs do RabbitMQ..."
        docker-compose logs -f rabbitmq
        ;;
    
    "test")
        echo "🧪 Executando testes..."
        docker build -f Dockerfile.test -t notification-pipeline-test .
        docker run --rm notification-pipeline-test
        ;;
    
    "build")
        echo "🔨 Construindo imagens Docker..."
        docker-compose build
        echo "✅ Build concluído!"
        ;;
    
    "clean")
        echo "🧹 Limpando containers e volumes..."
        docker-compose down -v
        docker system prune -f
        echo "✅ Limpeza concluída!"
        ;;
    
    "status")
        echo "📊 Status dos serviços:"
        docker-compose ps
        ;;
    
    *)
        echo "Uso: $0 {start|stop|restart|logs|logs-backend|logs-rabbitmq|test|build|clean|status}"
        echo ""
        echo "Comandos disponíveis:"
        echo "  start         - Inicia todos os serviços"
        echo "  stop          - Para todos os serviços"
        echo "  restart       - Reinicia todos os serviços"
        echo "  logs          - Exibe logs de todos os serviços"
        echo "  logs-backend  - Exibe logs apenas do backend"
        echo "  logs-rabbitmq - Exibe logs apenas do RabbitMQ"
        echo "  test          - Executa os testes"
        echo "  build         - Constrói as imagens Docker"
        echo "  clean         - Remove containers e volumes"
        echo "  status        - Mostra status dos serviços"
        exit 1
        ;;
esac