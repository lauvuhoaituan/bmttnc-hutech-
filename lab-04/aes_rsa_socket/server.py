import socket
import threading
import json
import base64
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP, AES

HOST = "127.0.0.1"
PORT = 5000

# Tao cap khoa RSA cho Server
rsa_key = RSA.generate(2048)
private_key = rsa_key
public_key = rsa_key.publickey().export_key().decode()

clients = {}
clients_lock = threading.Lock()


def send_json(conn, data, lock):
    message = json.dumps(data) + "\n"
    with lock:
        conn.sendall(message.encode("utf-8"))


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


def broadcast(sender, message):
    with clients_lock:
        recipients = list(clients.items())

    for conn, info in recipients:
        try:
            encrypted = encrypt_message(info["key"], message)
            send_json(conn, encrypted, info["lock"])
        except Exception as e:
            print("Loi gui tin nhan:", e)


def handle_client(conn, addr):
    print(f"[+] Client ket noi: {addr}")

    send_lock = threading.Lock()
    reader = conn.makefile("r", encoding="utf-8")

    try:
        # Gui khoa cong khai RSA cho Client
        send_json(conn, {
            "type": "public_key",
            "key": public_key
        }, send_lock)

        # Nhan khoa AES da duoc ma hoa bang RSA
        data = json.loads(reader.readline())

        encrypted_key = base64.b64decode(data["key"])
        cipher_rsa = PKCS1_OAEP.new(private_key)
        aes_key = cipher_rsa.decrypt(encrypted_key)

        with clients_lock:
            clients[conn] = {
                "key": aes_key,
                "lock": send_lock,
                "addr": addr
            }

        print(f"[+] Client {addr} da trao doi khoa AES thanh cong")

        while True:
            line = reader.readline()

            if not line:
                break

            data = json.loads(line)
            message = decrypt_message(aes_key, data)

            print(f"[{addr}] {message}")

            broadcast(conn, f"{addr}: {message}")

    except Exception as e:
        print(f"[!] Client {addr} ngat ket noi: {e}")

    finally:
        with clients_lock:
            clients.pop(conn, None)

        reader.close()
        conn.close()
        print(f"[-] Client {addr} da thoat")


def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()

    print("SERVER DANG CHAY...")
    print(f"Host: {HOST}")
    print(f"Port: {PORT}")
    print("Cho Client ket noi...")

    while True:
        conn, addr = server.accept()
        thread = threading.Thread(
            target=handle_client,
            args=(conn, addr),
            daemon=True
        )
        thread.start()


if __name__ == "__main__":
    start_server()
