import os
import socket
import qrcode
from flask import Flask, request, render_template

UPLOAD_FOLDER = 'uploads'
PORT = 8000

app = Flask(__name__)
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

## This creates a UDP socket and connects to google's DNS, This gets the LAN IP
def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = '127.0.0.1'
    finally:
        s.close()
    return ip

## Generates a QR code using ACSII
def generate_qr(url):
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(url)
    qr.make(fit=True)
    print("\n" + "="*40)
    print(f"Scan this QR code with your phone:")
    print("="*40)
    qr.print_ascii()
    print("="*40 + "\n")

@app.route('/', methods=['GET'])
def index():
    # Flask automatically looks in the 'templates' folder for this file
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return render_template('index.html', message="❌ No file part")
    
    file = request.files['file']
    
    if file.filename == '':
        return render_template('index.html', message="❌ No selected file")
    
    if file:
        filepath = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(filepath)
        print(f"Received file: {file.filename}")
        return render_template('index.html', message=f"✅ {file.filename} Uploaded!")

if __name__ == '__main__':
    local_ip = get_local_ip()
    url = f"http://{local_ip}:{PORT}"
    
    print(f"Starting server on {url}")
    print(f"Files will be saved to: {os.path.abspath(UPLOAD_FOLDER)}")
    
    generate_qr(url)

    ## This tells flask to listen on all network interfaces
    
    app.run(host='0.0.0.0', port=PORT, debug=False)
