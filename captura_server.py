import json
import base64
import io
from http.server import BaseHTTPRequestHandler, HTTPServer
import captura  # Your provided module

class ScreenshotAPIHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        # 1. Read the request body
        content_length = int(self.headers.get('Content-Length', 0))
        region = (320, 320, 2560, 1284)  # Default region
        
        if content_length > 0:
            body = self.rfile.read(content_length)
            data = json.loads(body)
            if 'region' in data:
                # JSON converts tuples to lists, which is fine for our unpacking
                region = tuple(data['region']) 
        
        try:
            # 2. Block until the screenshot is taken via captura.py
            print(f"Taking screenshot for region {region}...")
            img = captura.tirar_screenshot_com_corte(region=region)
            img = base64.b64encode(img).decode('utf-8')

            # buffered = io.BytesIO()
            # img.save(buffered, format="PNG")
            # img_base64 = base64.b64encode(buffered.getvalue()).decode('utf-8')
            
            # 4. Prepare the success response
            response_data = {
                'status': 'success',
                'image_base64': img
            }
            self.send_response(200)
            
        except Exception as e:
            # Handle errors (e.g., gnome-screenshot failed)
            response_data = {
                'status': 'error',
                'message': str(e)
            }
            self.send_response(500)

        # 5. Send JSON response
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(response_data).encode('utf-8'))


def run_server(port=8080):
    server_address = ('', port)
    httpd = HTTPServer(server_address, ScreenshotAPIHandler)
    print(f"Screenshot API Server running on port {port}...")
    httpd.serve_forever()

if __name__ == '__main__':
    run_server()