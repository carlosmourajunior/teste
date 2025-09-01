# Health check script para o container FastAPI
import requests
import sys
import time

def health_check():
    """Verifica se a aplicação está saudável"""
    try:
        response = requests.get("http://localhost:8000/", timeout=10)
        if response.status_code == 200:
            print("✅ Aplicação está saudável")
            return True
        else:
            print(f"❌ Aplicação retornou status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Erro ao verificar saúde da aplicação: {e}")
        return False

if __name__ == "__main__":
    # Aguarda um pouco para a aplicação inicializar
    time.sleep(2)
    
    if health_check():
        sys.exit(0)
    else:
        sys.exit(1)