import json
import base64
import io
import subprocess
from http.server import BaseHTTPRequestHandler, HTTPServer
import captura  # Your provided module

class ScreenshotAPIHandler(BaseHTTPRequestHandler):
    def _send_json(self, status_code, payload):
        self.send_response(status_code)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(payload).encode('utf-8'))

    def do_GET(self):
        if self.path == '/clipboard':
            try:
                result = subprocess.run(
                    ['xclip', '-o', '-selection', 'clipboard'],
                    capture_output=True,
                    text=True,
                    check=True
                )
                self._send_json(200, {'status': 'success', 'text': result.stdout})
            except subprocess.CalledProcessError as e:
                self._send_json(500, {'status': 'error', 'message': e.stderr.strip() or str(e)})
            except Exception as e:
                self._send_json(500, {'status': 'error', 'message': str(e)})
            return

        self._send_json(404, {'status': 'error', 'message': 'Not found'})

    def do_POST(self):
        # 1. Read the request body
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length) if content_length > 0 else b''

        if self.path == '/clipboard':
            try:
                data = json.loads(body) if body else {}
                text = data.get('text', '')
                proc = subprocess.Popen(
                    ['xclip', '-selection', 'clipboard'],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
                proc.stdin.write(text.encode('utf-8'))
                proc.stdin.close()
                self._send_json(200, {'status': 'success'})
            except Exception as e:
                self._send_json(500, {'status': 'error', 'message': str(e)})
            return

        region = (320, 320, 2560, 1284)  # Default region
        
        if body:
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
            self._send_json(200, {
                'status': 'success',
                'image_base64': img
            })
            
        except Exception as e:
            # Handle errors (e.g., gnome-screenshot failed)
            self._send_json(500, {
                'status': 'error',
                'message': str(e)
            })


def run_server(port=8080):
    server_address = ('', port)
    httpd = HTTPServer(server_address, ScreenshotAPIHandler)
    print(f"Screenshot API Server running on port {port}...")
    httpd.serve_forever()

if __name__ == '__main__':
    run_server()