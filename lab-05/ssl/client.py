import socket
import ssl
import threading

# Thong tin server
server_address = ("localhost", 12345)

def receive_data(ssl_socket):
    try:
        while True:
            data = ssl_socket.recv(1024)

            if not data:
                break

            print("\nNhan:", data.decode("utf-8"))

    except:
        pass

    finally:
        ssl_socket.close()
        print("Ket noi da dong.")


# Tao socket client
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

# Tao SSL context
context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
context.check_hostname = False
context.verify_mode = ssl.CERT_NONE

# Thiet lap ket noi SSL
ssl_socket = context.wrap_socket(
    client_socket,
    server_hostname="localhost"
)

ssl_socket.connect(server_address)

print("Da ket noi den Server qua SSL!")

# Tao luong nhan du lieu
receive_thread = threading.Thread(
    target=receive_data,
    args=(ssl_socket,),
    daemon=True
)

receive_thread.start()

# Gui du lieu den Server
try:
    while True:
        message = input("Nhap tin nhan: ")

        if message.lower() == "exit":
            break

        ssl_socket.send(message.encode("utf-8"))

except KeyboardInterrupt:
    pass

finally:
    ssl_socket.close()
    print("Da dong Client.")
