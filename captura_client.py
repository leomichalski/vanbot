import urllib.request
import urllib.error
import json
import base64
import io
from PIL import Image

def tirar_screenshot_com_corte_api(region=(320, 320, 2560, 1284), api_url="http://localhost:8080"):
    """
    Emulates the local captura.py function, but fetches the screenshot from the API.
    Blocks until the server finishes taking the screenshot and responds.
    """
    # 1. Prepare JSON payload with the requested region
    payload = json.dumps({'region': region}).encode('utf-8')
    
    # 2. Build the HTTP POST request (using standard library urllib)
    req = urllib.request.Request(
        api_url, 
        data=payload, 
        headers={'Content-Type': 'application/json'},
        method='POST'
    )
    
    try:
        # 3. Block and wait for the API response
        with urllib.request.urlopen(req) as response:
            resp_body = response.read()
            data = json.loads(resp_body)
            
            if data.get('status') == 'success':
                # 4. Decode the Base64 image back into bytes
                image_bytes = base64.b64decode(data['image_base64'])
                
                # 5. Convert bytes back into a PIL Image to match the original function's return type
                img = Image.open(io.BytesIO(image_bytes))
                img.load() # Load image data into memory before returning
                
                return img
            else:
                raise RuntimeError(f"API returned an error: {data.get('message')}")
                
    except urllib.error.URLError as e:
        raise ConnectionError(f"Failed to connect to the Screenshot API: {e}")

def ler_clipboard_api(api_url="http://localhost:8080/clipboard"):
    """Fetches the latest clipboard text from the host API."""
    req = urllib.request.Request(api_url, method='GET')
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read())
            if data.get('status') == 'success':
                return data.get('text', '')
            raise RuntimeError(f"API returned an error: {data.get('message')}")
    except urllib.error.URLError as e:
        raise ConnectionError(f"Failed to connect to the Clipboard API: {e}")

def copiar_clipboard_api(texto, api_url="http://localhost:8080/clipboard"):
    """Writes text persistently to the host clipboard via the host API."""
    payload = json.dumps({'text': texto}).encode('utf-8')
    req = urllib.request.Request(
        api_url,
        data=payload,
        headers={'Content-Type': 'application/json'},
        method='POST'
    )
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read())
            if data.get('status') != 'success':
                raise RuntimeError(f"API returned an error: {data.get('message')}")
    except urllib.error.URLError as e:
        raise ConnectionError(f"Failed to connect to the Clipboard API: {e}")

# Independent Test Block
if __name__ == "__main__":
    print("Executing remote screenshot test via API...")
    try:
        # Call our emulator function
        imagem_cortada = tirar_screenshot_com_corte_api(region=(320, 320, 800, 600))
        
        caminho_teste = "teste_api_captura_cortada.png"
        imagem_cortada.save(caminho_teste)
        import os
        print(f"Success! Remote cropped image saved to: {os.path.abspath(caminho_teste)}")
        
    except Exception as e:
        print(f"Capture test error: {e}")