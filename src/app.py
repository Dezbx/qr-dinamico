from flask import Flask, redirect, render_template_string, request
from qr_generator import generar_qr
import json
from pathlib import Path

app = Flask(__name__)

# Base de datos simple (archivo JSON)
DB_FILE = Path(__file__).parent.parent / "redirects.json"

def cargar_redirects():
    """Carga las redirecciones desde el archivo JSON"""
    if DB_FILE.exists():
        with open(DB_FILE, 'r') as f:
            return json.load(f)
    return {}

def guardar_redirects(redirects):
    """Guarda las redirecciones en el archivo JSON"""
    with open(DB_FILE, 'w') as f:
        json.dump(redirects, f, indent=2)

@app.route('/')
def index():
    """Página principal para gestionar los QR dinámicos"""
    redirects = cargar_redirects()
    
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Generador de QR Dinámicos</title>
        <style>
            body { font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }
            h1 { color: #333; }
            .form-group { margin: 20px 0; }
            label { display: block; margin-bottom: 5px; font-weight: bold; }
            input[type="text"] { width: 100%; padding: 8px; box-sizing: border-box; }
            button { background: #007bff; color: white; padding: 10px 20px; border: none; cursor: pointer; }
            button:hover { background: #0056b3; }
            .qr-list { margin-top: 30px; }
            .qr-item { border: 1px solid #ddd; padding: 15px; margin: 10px 0; border-radius: 5px; }
            .qr-item img { max-width: 200px; }
        </style>
    </head>
    <body>
        <h1>🔗 Generador de QR Dinámicos</h1>
        
        <h2>Crear nuevo QR</h2>
        <form method="POST" action="/crear">
            <div class="form-group">
                <label>ID del QR (ejemplo: promo1):</label>
                <input type="text" name="qr_id" required>
            </div>
            <div class="form-group">
                <label>URL de destino:</label>
                <input type="text" name="url" placeholder="https://ejemplo.com" required>
            </div>
            <button type="submit">Generar QR</button>
        </form>
        
        <div class="qr-list">
            <h2>QR Códigos existentes</h2>
            {% if redirects %}
                {% for qr_id, url in redirects.items() %}
                <div class="qr-item">
                    <h3>ID: {{ qr_id }}</h3>
                    <p><strong>Redirige a:</strong> {{ url }}</p>
                    <p><strong>URL del QR:</strong> http://localhost:5000/r/{{ qr_id }}</p>
                    <img src="/static/{{ qr_id }}.png" alt="QR Code">
                    <form method="POST" action="/actualizar" style="margin-top: 10px;">
                        <input type="hidden" name="qr_id" value="{{ qr_id }}">
                        <input type="text" name="url" value="{{ url }}" style="width: 70%;">
                        <button type="submit">Actualizar URL</button>
                    </form>
                </div>
                {% endfor %}
            {% else %}
                <p>No hay QR códigos creados aún.</p>
            {% endif %}
        </div>
    </body>
    </html>
    """
    return render_template_string(html, redirects=redirects)

@app.route('/crear', methods=['POST'])
def crear_qr():
    """Crea un nuevo QR dinámico"""
    qr_id = request.form['qr_id']
    url = request.form['url']
    
    # Guardar en la base de datos
    redirects = cargar_redirects()
    redirects[qr_id] = url
    guardar_redirects(redirects)
    
    # Generar el QR apuntando a nuestra URL de redirección
    url_redirect = f"http://localhost:5000/r/{qr_id}"
    generar_qr(url_redirect, qr_id)
    
    return redirect('/')

@app.route('/actualizar', methods=['POST'])
def actualizar_url():
    """Actualiza la URL de destino sin cambiar el QR"""
    qr_id = request.form['qr_id']
    nueva_url = request.form['url']
    
    redirects = cargar_redirects()
    redirects[qr_id] = nueva_url
    guardar_redirects(redirects)
    
    return redirect('/')

@app.route('/r/<qr_id>')
def redirigir(qr_id):
    """Redirige al destino final según el ID del QR"""
    redirects = cargar_redirects()
    url = redirects.get(qr_id)
    
    if url:
        return redirect(url)
    else:
        return f"QR no encontrado: {qr_id}", 404

if __name__ == '__main__':
    print("🚀 Servidor iniciado en http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)