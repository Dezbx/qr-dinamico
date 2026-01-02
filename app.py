from flask import Flask, redirect, render_template_string, request, send_from_directory
import json
from pathlib import Path
import os
import sys

# Agregar src al path
sys.path.insert(0, str(Path(__file__).parent / 'src'))
from qr_generator import generar_qr

app = Flask(__name__, static_folder='static')

# Obtener el dominio desde variable de entorno
DOMAIN = os.environ.get('DOMAIN', 'http://localhost:5000')

# Base de datos simple (archivo JSON)
DB_FILE = Path(__file__).parent / "redirects.json"

def cargar_redirects():
    if DB_FILE.exists():
        try:
            with open(DB_FILE, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}

def guardar_redirects(redirects):
    with open(DB_FILE, 'w') as f:
        json.dump(redirects, f, indent=2)

@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory('static', filename)

@app.route('/')
def index():
    redirects = cargar_redirects()
    
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Generador de QR Dinámicos</title>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body { 
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }
            .container {
                max-width: 900px;
                margin: 0 auto;
                background: white;
                border-radius: 20px;
                padding: 40px;
                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            }
            h1 { 
                color: #333; 
                margin-bottom: 10px;
                font-size: 2.5em;
            }
            .subtitle {
                color: #666;
                margin-bottom: 30px;
                font-size: 1.1em;
            }
            .form-section {
                background: #f8f9fa;
                padding: 25px;
                border-radius: 15px;
                margin-bottom: 40px;
            }
            .form-section h2 {
                color: #667eea;
                margin-bottom: 20px;
                font-size: 1.5em;
            }
            .form-group { 
                margin-bottom: 20px;
            }
            label { 
                display: block; 
                margin-bottom: 8px; 
                font-weight: 600;
                color: #333;
            }
            input[type="text"] { 
                width: 100%; 
                padding: 12px 15px;
                border: 2px solid #e0e0e0;
                border-radius: 8px;
                font-size: 16px;
                transition: all 0.3s;
            }
            input[type="text"]:focus {
                outline: none;
                border-color: #667eea;
                box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
            }
            button { 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white; 
                padding: 12px 30px;
                border: none; 
                cursor: pointer; 
                border-radius: 8px;
                font-size: 16px;
                font-weight: 600;
                transition: all 0.3s;
                box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
            }
            button:hover { 
                transform: translateY(-2px);
                box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
            }
            .qr-list { 
                margin-top: 40px;
            }
            .qr-list h2 {
                color: #333;
                margin-bottom: 25px;
                font-size: 1.8em;
            }
            .qr-item { 
                border: 2px solid #e0e0e0;
                padding: 25px;
                margin-bottom: 20px;
                border-radius: 15px;
                background: #ffffff;
                transition: all 0.3s;
            }
            .qr-item:hover {
                box-shadow: 0 8px 25px rgba(0,0,0,0.1);
                border-color: #667eea;
            }
            .qr-item h3 {
                color: #667eea;
                margin-bottom: 15px;
                font-size: 1.3em;
            }
            .qr-item p {
                margin-bottom: 10px;
                line-height: 1.6;
            }
            .qr-item img { 
                max-width: 250px;
                border: 3px solid #667eea;
                border-radius: 10px;
                margin: 20px 0;
                box-shadow: 0 4px 15px rgba(0,0,0,0.1);
            }
            .qr-url {
                background: #f0f0f0;
                padding: 10px 15px;
                border-radius: 5px;
                font-family: 'Courier New', monospace;
                word-break: break-all;
                margin: 10px 0;
            }
            .button-group {
                display: flex;
                gap: 10px;
                flex-wrap: wrap;
                margin-top: 15px;
            }
            .btn-download {
                background: #28a745;
            }
            .btn-download:hover {
                background: #218838;
            }
            .update-form {
                display: flex;
                gap: 10px;
                margin-top: 15px;
                flex-wrap: wrap;
            }
            .update-form input {
                flex: 1;
                min-width: 250px;
            }
            .empty-state {
                text-align: center;
                padding: 60px 20px;
                color: #999;
            }
            .empty-state svg {
                width: 100px;
                height: 100px;
                margin-bottom: 20px;
                opacity: 0.5;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🔗 Generador de QR Dinámicos</h1>
            <p class="subtitle">Crea códigos QR que puedes actualizar sin regenerarlos</p>
            
            <div class="form-section">
                <h2>✨ Crear nuevo QR</h2>
                <form method="POST" action="/crear">
                    <div class="form-group">
                        <label>🆔 ID del QR (único, sin espacios):</label>
                        <input type="text" name="qr_id" required placeholder="Ejemplo: promo2024, menu-restaurante">
                    </div>
                    <div class="form-group">
                        <label>🌐 URL de destino:</label>
                        <input type="text" name="url" placeholder="https://ejemplo.com" required>
                    </div>
                    <button type="submit">🎨 Generar QR</button>
                </form>
            </div>
            
            <div class="qr-list">
                <h2>📱 Mis QR Códigos</h2>
                {% if redirects %}
                    {% for qr_id, url in redirects.items() %}
                    <div class="qr-item">
                        <h3>{{ qr_id }}</h3>
                        <p><strong>🎯 Destino actual:</strong> <a href="{{ url }}" target="_blank">{{ url }}</a></p>
                        <p><strong>📲 URL del QR (escaneable):</strong></p>
                        <div class="qr-url">{{ domain }}/r/{{ qr_id }}</div>
                        
                        <img src="/static/{{ qr_id }}.png" alt="QR Code {{ qr_id }}" onerror="this.src='data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%22200%22 height=%22200%22%3E%3Crect fill=%22%23ddd%22 width=%22200%22 height=%22200%22/%3E%3Ctext x=%2250%25%22 y=%2250%25%22 text-anchor=%22middle%22 dy=%22.3em%22%3EError%3C/text%3E%3C/svg%3E'">
                        
                        <div class="button-group">
                            <a href="/static/{{ qr_id }}.png" download="{{ qr_id }}.png">
                                <button type="button" class="btn-download">⬇️ Descargar QR</button>
                            </a>
                        </div>
                        
                        <form method="POST" action="/actualizar" class="update-form">
                            <input type="hidden" name="qr_id" value="{{ qr_id }}">
                            <input type="text" name="url" value="{{ url }}" placeholder="Nueva URL">
                            <button type="submit">🔄 Actualizar Destino</button>
                        </form>
                    </div>
                    {% endfor %}
                {% else %}
                    <div class="empty-state">
                        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
                        </svg>
                        <p>No hay QR códigos creados aún.</p>
                        <p>¡Crea tu primer QR arriba! 👆</p>
                    </div>
                {% endif %}
            </div>
        </div>
    </body>
    </html>
    """
    return render_template_string(html, redirects=redirects, domain=DOMAIN)

@app.route('/crear', methods=['POST'])
def crear_qr():
    qr_id = request.form['qr_id'].strip().replace(' ', '-')
    url = request.form['url'].strip()
    
    redirects = cargar_redirects()
    redirects[qr_id] = url
    guardar_redirects(redirects)
    
    url_redirect = f"{DOMAIN}/r/{qr_id}"
    generar_qr(url_redirect, qr_id)
    
    return redirect('/')

@app.route('/actualizar', methods=['POST'])
def actualizar_url():
    qr_id = request.form['qr_id']
    nueva_url = request.form['url'].strip()
    
    redirects = cargar_redirects()
    redirects[qr_id] = nueva_url
    guardar_redirects(redirects)
    
    return redirect('/')

@app.route('/r/<qr_id>')
def redirigir(qr_id):
    redirects = cargar_redirects()
    url = redirects.get(qr_id)
    
    if url:
        return redirect(url)
    else:
        return f"❌ QR no encontrado: {qr_id}", 404

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"🚀 Servidor iniciado en {DOMAIN}")
    app.run(debug=False, host='0.0.0.0', port=port)
