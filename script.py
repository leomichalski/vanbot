# script.py
import os
import io
import socket
import argparse
import numpy as np
from PIL import Image
from openai import OpenAI
import google.generativeai as genai
from captura_client import tirar_screenshot_com_corte_api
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

def run_server(provider="openai", kb_path=None, use_vision=False):
    """Função principal que carrega o modelo pesado e aguarda chamadas."""
    client_openai = None
    model_gemini = None

    # 1. Constrói o System Prompt (Lido e processado APENAS UMA VEZ)
    system_prompt = (
        "Você é um assistente especializado em analisar questões extraídas de uma tela via OCR.\n\n"
        "REGRAS DE FORMATAÇÃO DA RESPOSTA:\n"
        "- Questão de múltipla escolha com várias respostas: escrever apenas os primeiros 30 caracteres de cada alternativa correta em bullet points;\n"
        "- Questão de múltipla escolha com uma única resposta: escrever apenas os primeiros 50 caracteres da alternativa correta;\n"
        "- Questão de completar com palavra: escrever de 2 a 5 sinônimos;\n"
        "- Questão discursiva: escrever um parágrafo conciso.\n"
        "ATENÇÃO: Sua resposta inteira DEVE conter estritamente no máximo 250 caracteres."
    )

    if kb_path and os.path.exists(kb_path):
        try:
            with open(kb_path, "r", encoding="utf-8") as f:
                conteudo_kb = f.read().strip()
                if conteudo_kb:
                    system_prompt += (
                        "\n\n--- BASE DE CONHECIMENTO ---\n"
                        "Utilize as informações abaixo como sua base de conhecimento para achar a resposta correta:\n"
                        f"{conteudo_kb}\n"
                        "----------------------------"
                    )
                    print(f"[INFO] Base de conhecimento carregada na memória ({len(conteudo_kb)} chars).")
        except Exception as e:
            print(f"[Aviso] Não foi possível ler a base de conhecimento: {e}")
    elif kb_path:
        print(f"[Aviso] O arquivo '{kb_path}' não foi encontrado.")

    # 2. Configuração da IA baseada na escolha do usuário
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
        # O Gemini suporta injeção de instruções de sistema diretamente no modelo
        model_gemini = genai.GenerativeModel(
            'gemini-3.8-flash',
            system_instruction=system_prompt
        )
        print("[INFO] Usando provedor: Google Gemini")


    reader = None
    if not use_vision:
        print("Carregando modelo EasyOCR na memória (aguarde)...")
        import easyocr
        reader = easyocr.Reader(['pt', 'en'], gpu=True)
        print("Modelo EasyOCR carregado com sucesso!")
    else:
        print("Modo Vision ativado (Ignorando EasyOCR). As imagens serão enviadas diretamente para a IA.")


    def acao_capturar():
        print("\n--- Sinal recebido! Processando tela... ---")
        try:
            img = tirar_screenshot_com_corte_api()
            
            if not use_vision:
                img_np = np.array(img)

                print("Extraindo texto com EasyOCR...")
                resultados = reader.readtext(img_np, detail=0)
                texto_extraido = "\n".join(resultados)

                if not texto_extraido.strip():
                    print("Nenhum texto encontrado na imagem capturada.")
                    return

                print(f"Texto extraído ({len(texto_extraido)} chars): {texto_extraido[:60]}...")
                print(f"Enviando para a API da {provider.capitalize()}...")

                prompt_usuario = (
                    f"Analise e responda a seguinte questão extraída da tela:\n\n{texto_extraido}"
                )

                if provider == "openai":
                    response = client_openai.chat.completions.create(
                        model="gpt-5.6-luna",
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": prompt_usuario}
                        ]
                    )
                    resposta_ia = response.choices[0].message.content.strip()

                elif provider == "gemini":
                    response = model_gemini.generate_content(prompt_usuario)
                    resposta_ia = response.text.strip()
                    
            else:
                import base64
                print("Enviando Imagem diretamente para a API (Vision)...")
                prompt_usuario_vision = "Analise e responda a questão presente nesta imagem."
                
                if provider == "openai":
                    buffered = io.BytesIO()
                    img.save(buffered, format="PNG")
                    img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")
                    
                    response = client_openai.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": [
                                {"type": "text", "text": prompt_usuario_vision},
                                {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{img_str}"}}
                            ]}
                        ]
                    )
                    resposta_ia = response.choices[0].message.content.strip()
                    
                elif provider == "gemini":
                    response = model_gemini.generate_content([prompt_usuario_vision, img])
                    resposta_ia = response.text.strip()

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
    parser = argparse.ArgumentParser(description="Assistente de IA com OCR e Base de Conhecimento.")
    
    parser.add_argument("--trigger", action="store_true", help="Executa o cliente para enviar o sinal.")
    parser.add_argument("--provider", choices=["openai", "gemini"], default="openai", help="Provedor (padrão: openai)")
    parser.add_argument("--vision", action="store_true", help="Usa a API de visão dos LLMs e não usa OCR.")
    parser.add_argument("--kb", type=str, default="knowledge_base.txt", help="Caminho para um arquivo txt base de conhecimento.")
    
    args = parser.parse_args()

    if args.trigger:
        run_client()
    else:
        run_server(provider=args.provider, kb_path=args.kb, use_vision=args.vision)
