import socket
import ssl
import threading

# Thong tin server
server_address = ("localhost", 12345)

# Danh sach client
clients = []

def handle_client(client_socket):
    clients.append(client_socket)

    print("Da ket noi voi:", client_socket.getpeername())

    try:
        while True:
            data = client_socket.recv(1024)

            if not data:
                break

            print("Nhan:", data.decode("utf-8"))

            # Gui du lieu den cac client
            for client in clients:
                if client != client_socket:
                    try:
                        client.send(data)
                    except:
                        pass

    except Exception as e:
        print("Loi:", e)

    finally:
        if client_socket in clients:
            clients.remove(client_socket)

        print("Da ngat ket noi:", client_socket.getpeername())

        client_socket.close()


# Tao socket server
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind(server_address)
server_socket.listen(5)

print("Server dang cho ket noi...")

# Tao SSL context
context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)

context.load_cert_chain(
    certfile="certificates/server-cert.crt",
    keyfile="certificates/server-key.key"
)

# Lang nghe ket noi
while True:
    client_socket, client_address = server_socket.accept()

    try:
        ssl_socket = context.wrap_socket(
            client_socket,
            server_side=True
        )

        client_thread = threading.Thread(
            target=handle_client,
            args=(ssl_socket,)
        )

        client_thread.start()

    except Exception as e:
        print("SSL error:", e)
        client_socket.close()
