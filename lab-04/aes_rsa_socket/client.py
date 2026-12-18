import socket
import threading
import json
import base64
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP, AES

HOST = "127.0.0.1"
PORT = 5000

send_lock = threading.Lock()


def send_json(sock, data):
    message = json.dumps(data) + "\n"

    with send_lock:
        sock.sendall(message.encode("utf-8"))


def encrypt_message(key, message):
    cipher = AES.new(key, AES.MODE_EAX)
    ciphertext, tag = cipher.encrypt_and_digest(message.encode("utf-8"))

    return {
        "nonce": base64.b64encode(cipher.nonce).decode(),
        "ciphertext": base64.b64encode(ciphertext).decode(),
        "tag": base64.b64encode(tag).decode()
    }


def decrypt_message(key, data):
    nonce = base64.b64decode(data["nonce"])
    ciphertext = base64.b64decode(data["ciphertext"])
    tag = base64.b64decode(data["tag"])

    cipher = AES.new(key, AES.MODE_EAX, nonce=nonce)
    plaintext = cipher.decrypt_and_verify(ciphertext, tag)

    return plaintext.decode("utf-8")


def receive_messages(reader, aes_key):
    while True:
        try:
            line = reader.readline()

            if not line:
                print("\nServer da ngat ket noi!")
                break

            data = json.loads(line)
            message = decrypt_message(aes_key, data)

            print(f"\n{message}")
            print("Nhap tin nhan: ", end="", flush=True)

        except Exception as e:
            print("\nLoi nhan tin:", e)
            break


def start_client():
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        client.connect((HOST, PORT))
        reader = client.makefile("r", encoding="utf-8")

        print("Da ket noi Server!")

        # Nhan khoa cong khai RSA tu Server
        data = json.loads(reader.readline())
        server_public_key = RSA.import_key(data["key"])

        # Tao khoa AES ngau nhien
        aes_key = AES.get_random_bytes(16)

        # Ma hoa khoa AES bang RSA
        cipher_rsa = PKCS1_OAEP.new(server_public_key)
        encrypted_key = cipher_rsa.encrypt(aes_key)

        send_json(client, {
            "key": base64.b64encode(encrypted_key).decode()
        })

        print("Da trao doi khoa AES thanh cong!")
        print("Bat dau chat. Nhap exit de thoat.")

        # Tao luong nhan tin nhan
        thread = threading.Thread(
            target=receive_messages,
            args=(reader, aes_key),
            daemon=True
        )
        thread.start()

        while True:
            message = input("Nhap tin nhan: ")

            if message.lower() == "exit":
                break

            if message.strip():
                encrypted = encrypt_message(aes_key, message)
                send_json(client, encrypted)

    except Exception as e:
        print("Loi Client:", e)

    finally:
        client.close()
        print("Da dong Client!")


if __name__ == "__main__":
    start_client()
