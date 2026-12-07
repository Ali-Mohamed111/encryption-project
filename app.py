import base64
import io
from flask import Flask, render_template, request
from cryptography.fernet import Fernet
from PIL import Image

app = Flask(__name__)

SANTA_IMAGE_URL = "https://upload.wikimedia.org/wikipedia/commons/thumb/4/49/A_black_no_image.svg/240px-A_black_no_image.svg.png"


def process_image(file_storage) -> bytes:
    img = Image.open(file_storage.stream).convert("RGB")
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=85)
    return buffer.getvalue()


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None

    if request.method == "POST":
        message = request.form.get("message", "").strip()
        cipher_type = request.form.get("cipher_type", "AES")
        image_file = request.files.get("image")

        if not message and (not image_file or image_file.filename == ""):
            error = "يرجى إدخال رسالة أو اختيار صورة لتشفيرها."
        else:
            try:
                encrypted_parts = []
                code_display = ""

                if cipher_type == "AES":
                    key = Fernet.generate_key()
                    cipher = Fernet(key)
                    code_display = f"AES Key: {key.decode('utf-8')}"

                    if message:
                        enc_msg = cipher.encrypt(message.encode("utf-8")).decode("utf-8")
                        encrypted_parts.append(enc_msg)

                    if image_file and image_file.filename != "":
                        img_bytes = process_image(image_file)
                        enc_img = cipher.encrypt(img_bytes).decode("utf-8")
                        encrypted_parts.append(f"[IMAGE: {image_file.filename}]\n{enc_img}")

                elif cipher_type == "Base64":
                    code_display = "Base64 Encoding (بدون مفتاح سري)"

                    if message:
                        enc_msg = base64.b64encode(message.encode("utf-8")).decode("utf-8")
                        encrypted_parts.append(enc_msg)

                    if image_file and image_file.filename != "":
                        img_bytes = process_image(image_file)
                        enc_img = base64.b64encode(img_bytes).decode("utf-8")
                        encrypted_parts.append(f"[IMAGE: {image_file.filename}]\n{enc_img}")

                result = {
                    "message": message if message else "صورة فقط بدون نص",
                    "code": code_display,
                    "encrypted": "\n".join(encrypted_parts),
                    "santa_url": SANTA_IMAGE_URL,
                }
            except Exception as e:
                error = f"حدث خطأ أثناء التشفير: {str(e)}"

    return render_template("index.html", result=result, error=error)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)