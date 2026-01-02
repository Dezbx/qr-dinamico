import qrcode
from pathlib import Path

def generar_qr(url, nombre_archivo="qr_code"):
    """
    Genera un código QR para la URL proporcionada
    
    Args:
        url (str): La URL a codificar en el QR
        nombre_archivo (str): Nombre del archivo sin extensión
    
    Returns:
        str: Ruta del archivo generado
    """
    # Crear carpeta static si no existe
    static_dir = Path(__file__).parent.parent / "static"
    static_dir.mkdir(exist_ok=True)
    
    # Configurar el QR
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    
    # Agregar datos
    qr.add_data(url)
    qr.make(fit=True)
    
    # Crear la imagen
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Guardar
    ruta_archivo = static_dir / f"{nombre_archivo}.png"
    img.save(ruta_archivo)
    
    print(f"✓ QR generado: {ruta_archivo}")
    return str(ruta_archivo)
