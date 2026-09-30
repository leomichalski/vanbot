# script.py
import os
import socket
import argparse
import easyocr
import numpy as np
from openai import OpenAI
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

def run_server():
    """Função principal que carrega o modelo pesado e aguarda chamadas."""
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("Erro: A variável de ambiente OPENAI_API_KEY não está definida.")
        return

    client = OpenAI(api_key=api_key)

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

            print("Enviando para a OpenAI...")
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
            
            response = client.chat.completions.create(
                model="gpt-5.6-luna",
                messages=[
                    #{"role": "system", "content": "Você é um assistente conciso que responde estritamente em menos de 250 caracteres."},
                    {"role": "user", "content": prompt}
                ],
                # max_tokens=200
            )
            
            resposta_openai = response.choices[0].message.content.strip()
            if len(resposta_openai) > 250:
                resposta_openai = resposta_openai[:247] + "..."
                
            print("Resposta recebida. Exibindo overlay...")
            exibir_overlay_discreto(resposta_openai)
            print("\nAguardando próximo sinal...")

        except Exception as e:
            print(f"Ocorreu um erro durante a execução: {e}")

    # Prepara o Socket para ouvir solicitações
    if os.path.exists(SOCKET_PATH):
        os.remove(SOCKET_PATH)

    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as server:
        server.bind(SOCKET_PATH)
        server.listen(1)
        print(f"\n[PRONTO] O assistente está rodando em segundo plano no Wayland.")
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
    
    # Faz o parsing dos argumentos
    args = parser.parse_args()

    # Lógica de decisão
    if args.trigger:
        run_client()
    else:
        # Sem argumentos, ele roda o servidor pesado
        run_server()
