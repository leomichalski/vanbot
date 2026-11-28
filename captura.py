# # # captura.py
# # import os
# # import pyautogui

# # def tirar_screenshot_com_corte(region = (320, 320, 2560, 1284)):
# #     # Captura diretamente a região desejada
# #     imagem_cortada = pyautogui.screenshot(region=region)
# #     return imagem_cortada
# import subprocess
# import os
# from PIL import Image

# def tirar_screenshot_com_corte(region=(320, 320, 2560, 1284)):
#     # O gnome-screenshot aceita o formato da região como: X,Y,LARGURA,ALTURA
#     x, y, largura, altura = region
#     region_str = f"{x},{y},{largura},{altura}"
    
#     # Define um arquivo temporário para salvar o print
#     temp_filename = "temp_screenshot.png"
#     command = ["gnome-screenshot", 
#                 "-f", temp_filename, 
#                 f"--area={region_str}"]
#     # print(" ".join(command))
#     try:
#         # Executa o comando gnome-screenshot no terminal
#         subprocess.run(command, check=True, env=os.environ)
        
#         # Abre a imagem com o Pillow para manter o retorno compatível
#         # .copy() garante que possamos deletar o arquivo temporário sem travar o arquivo
#         with Image.open(temp_filename) as img:
#             imagem_cortada = img.copy()
            
#     finally:
#         # Remove o arquivo temporário se ele foi criado
#         if os.path.exists(temp_filename):
#             os.remove(temp_filename)
            
#     return imagem_cortada

# # Bloco de teste independente
# if __name__ == "__main__":
#     print("Executando teste do módulo captura.py com PyAutoGUI...")
#     try:
#         imagem_cortada = tirar_screenshot_com_corte()
#         caminho_teste = "teste_captura_cortada.png"
#         imagem_cortada.save(caminho_teste)
#         print(f"Sucesso! Imagem cortada salva para teste em: {os.path.abspath(caminho_teste)}")
#     except Exception as e:
#         print(f"Erro no teste de captura: {e}")
#         print("Dica: Se a imagem continuar preta, certifique-se de que o Ubuntu está rodando em Xorg e não Wayland.")
import subprocess
import os

def tirar_screenshot_com_corte(region=(320, 320, 2560, 1284)):
    x, y, largura, altura = region
    region_str = f"{x},{y},{largura},{altura}"
    temp_filename = "temp_screenshot.png"
    command = ["gnome-screenshot", "-f", temp_filename, f"--area={region_str}"]
    try:
        subprocess.run(command, check=True, env=os.environ)
        # Read the raw binary data of the PNG file natively
        with open(temp_filename, "rb") as f:
            imagem_bytes = f.read()
    finally:
        if os.path.exists(temp_filename):
            os.remove(temp_filename)
    return imagem_bytes # Returns raw bytes instead of a PIL Image
