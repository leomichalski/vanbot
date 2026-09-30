# script.py
import os
import socket
import argparse
import easyocr
import numpy as np
from openai import OpenAI
import google.generativeai as genai
from captura import tirar_screenshot_com_corte
from overlay import exibir_overlay_discreto

# Caminho do arquivo de comunicação (Socket UNIX)
SOCKET_PATH = "/tmp/assistente_ia.sock"

def run_client():
    """Função chamada apenas quando o atalho de teclado é acionado pelo sistema."""
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
            client.connect(SOCKET_PATH)
            client.sendall(b"CAPTURA")
        print("Sinal enviado ao servidor com sucesso.")
    except FileNotFoundError:
        print("Erro: O servidor não está rodando. Inicie o script normalmente primeiro.")
    except Exception as e:
        print(f"Erro de comunicação: {e}")

def run_server(provider="openai"):
    """Função principal que carrega o modelo pesado e aguarda chamadas."""
    client_openai = None
    model_gemini = None

    # Configuração da IA baseada na escolha do usuário
    if provider == "openai":
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            print("Erro: A variável de ambiente OPENAI_API_KEY não está definida.")
            return
        client_openai = OpenAI(api_key=api_key)
        print("[INFO] Usando provedor: OpenAI")
        
    elif provider == "gemini":
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            print("Erro: A variável de ambiente GEMINI_API_KEY não está definida.")
            return
        genai.configure(api_key=api_key)
        # Utilizando o modelo flash por ser mais rápido e ideal para esse tipo de tarefa
        model_gemini = genai.GenerativeModel('gemini-1.5-flash')
        print("[INFO] Usando provedor: Google Gemini")

    print("Carregando modelo EasyOCR na memória (aguarde)...")
    reader = easyocr.Reader(['pt', 'en'], gpu=True)
    print("Modelo EasyOCR carregado com sucesso!")

    def acao_capturar():
        print("\n--- Sinal recebido! Processando tela... ---")
        try:
            img_cortada = tirar_screenshot_com_corte()
            img_array = np.array(img_cortada)

            print("Extraindo texto...")
            resultados = reader.readtext(img_array, detail=0)
            texto_extraido = "\n".join(resultados)
            
            if not texto_extraido.strip():
                print("Nenhum texto encontrado na imagem capturada.")
                return
                
            print(f"Texto extraído ({len(texto_extraido)} chars): {texto_extraido[:60]}...")

            print(f"Enviando para a API da {provider.capitalize()}...")
            prompt = (
                "Analise a questão abaixo extraída de uma tela e forneça uma resposta. "
                "A questão pode ser: "
                "múltipla escolha com várias respostas (escrever primeiros 30 caracteres de cada alternativa correta em bullet points, e mais nada); "
                "ou múltipla escolha com uma única resposta (escrever primeiros 50 caracteres da alternativa correta); "
                "ou completar com uma palavra (escrever 2~5 sinônimos); "
                "ou até discursiva para escrever um parágrafo. "
                "ATENÇÃO: Sua resposta inteira DEVE conter no máximo 250 caracteres. "
                "Segue a questão:\n\n"
                f"{texto_extraido}"
            )
            
            # Chamada da API ramificada pelo provedor escolhido
            if provider == "openai":
                response = client_openai.chat.completions.create(
                    model="gpt-5.6-luna",
                    messages=[
                        {"role": "user", "content": prompt}
                    ]
                )
                resposta_ia = response.choices[0].message.content.strip()
                
            elif provider == "gemini":
                response = model_gemini.generate_content(prompt)
                resposta_ia = response.text.strip()
            
            # Garantir limite de caracteres no overlay
            if len(resposta_ia) > 250:
                resposta_ia = resposta_ia[:247] + "..."
                
            print("Resposta recebida. Exibindo overlay...")
            exibir_overlay_discreto(resposta_ia)
            print("\nAguardando próximo sinal...")

        except Exception as e:
            print(f"Ocorreu um erro durante a execução: {e}")

    # Prepara o Socket para ouvir solicitações
    if os.path.exists(SOCKET_PATH):
        os.remove(SOCKET_PATH)

    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as server:
        server.bind(SOCKET_PATH)
        server.listen(1)
        print(f"\n[PRONTO] O assistente está rodando em segundo plano.")
        print("Aguardando o sistema operacional enviar o sinal de captura.")
        print("Para sair, pressione Ctrl+C no terminal.")

        try:
            while True:
                conn, addr = server.accept()
                with conn:
                    data = conn.recv(1024)
                    if data == b"CAPTURA":
                        acao_capturar()
        except KeyboardInterrupt:
            print("\nEncerrando servidor...")
        finally:
            if os.path.exists(SOCKET_PATH):
                os.remove(SOCKET_PATH)

if __name__ == "__main__":
    # Configuração do Argparse
    parser = argparse.ArgumentParser(
        description="Assistente de IA com OCR em segundo plano."
    )
    
    parser.add_argument(
        "--trigger", 
        action="store_true", 
        help="Executa o cliente para enviar o sinal de captura para o servidor."
    )
    
    parser.add_argument(
        "--provider",
        choices=["openai", "gemini"],
        default="openai",
        help="Escolha o provedor de IA (openai ou gemini). O padrão é openai."
    )
    
    # Faz o parsing dos argumentos
    args = parser.parse_args()

    # Lógica de decisão
    if args.trigger:
        run_client()
    else:
        # Repassa o provider escolhido para o servidor
        run_server(provider=args.provider)
