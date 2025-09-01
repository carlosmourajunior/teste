@echo off
setlocal

echo === Pipeline de Processamento Assincrono - Scripts de Gerenciamento ===
echo.

if "%1"=="start" (
    echo 🚀 Iniciando todos os serviços...
    docker-compose up -d
    echo.
    echo ✅ Serviços iniciados!
    echo 📊 RabbitMQ Management: http://localhost:15672 ^(guest/guest^)
    echo 🔗 FastAPI Backend: http://localhost:8000
    echo 📖 Documentação API: http://localhost:8000/docs
) else if "%1"=="stop" (
    echo 🛑 Parando todos os serviços...
    docker-compose down
    echo ✅ Serviços parados!
) else if "%1"=="restart" (
    echo 🔄 Reiniciando todos os serviços...
    docker-compose restart
    echo ✅ Serviços reiniciados!
) else if "%1"=="logs" (
    echo 📋 Exibindo logs dos serviços...
    docker-compose logs -f
) else if "%1"=="logs-backend" (
    echo 📋 Exibindo logs do backend FastAPI...
    docker-compose logs -f fastapi-backend
) else if "%1"=="logs-rabbitmq" (
    echo 📋 Exibindo logs do RabbitMQ...
    docker-compose logs -f rabbitmq
) else if "%1"=="test" (
    echo 🧪 Executando testes...
    docker build -f Dockerfile.test -t notification-pipeline-test .
    docker run --rm notification-pipeline-test
) else if "%1"=="build" (
    echo 🔨 Construindo imagens Docker...
    docker-compose build
    echo ✅ Build concluído!
) else if "%1"=="clean" (
    echo 🧹 Limpando containers e volumes...
    docker-compose down -v
    docker system prune -f
    echo ✅ Limpeza concluída!
) else if "%1"=="status" (
    echo 📊 Status dos serviços:
    docker-compose ps
) else (
    echo Uso: %0 {start^|stop^|restart^|logs^|logs-backend^|logs-rabbitmq^|test^|build^|clean^|status}
    echo.
    echo Comandos disponíveis:
    echo   start         - Inicia todos os serviços
    echo   stop          - Para todos os serviços
    echo   restart       - Reinicia todos os serviços
    echo   logs          - Exibe logs de todos os serviços
    echo   logs-backend  - Exibe logs apenas do backend
    echo   logs-rabbitmq - Exibe logs apenas do RabbitMQ
    echo   test          - Executa os testes
    echo   build         - Constrói as imagens Docker
    echo   clean         - Remove containers e volumes
    echo   status        - Mostra status dos serviços
    exit /b 1
)