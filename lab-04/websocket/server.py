import random
import tornado.ioloop
import tornado.web
import tornado.websocket


class WebSocketServer(tornado.websocket.WebSocketHandler):
    clients = set()

    def open(self):
        WebSocketServer.clients.add(self)
        print("Client connected!")
        print("Number of clients:", len(WebSocketServer.clients))

    def on_message(self, message):
        print("Received from client:", message)

    def on_close(self):
        WebSocketServer.clients.discard(self)
        print("Client disconnected!")
        print("Number of clients:", len(WebSocketServer.clients))

    @classmethod
    def send_message(cls, message):
        print("Sending:", message)

        for client in list(cls.clients):
            try:
                client.write_message(message)
            except Exception as error:
                print("Send error:", error)


class RandomWordSelector:
    def __init__(self, word_list):
        self.word_list = word_list

    def sample(self):
        return random.choice(self.word_list)


def main():
    app = tornado.web.Application(
        [
            (r"/websocket/", WebSocketServer)
        ],
        websocket_ping_interval=30,
        websocket_ping_timeout=60
    )

    app.listen(8888)

    print("WEBSOCKET SERVER DANG CHAY...")
    print("Port: 8888")
    print("WebSocket URL: ws://localhost:8888/websocket/")

    word_selector = RandomWordSelector([
        "apple",
        "banana",
        "orange",
        "grape",
        "melon"
    ])

    io_loop = tornado.ioloop.IOLoop.current()

    periodic_callback = tornado.ioloop.PeriodicCallback(
        lambda: WebSocketServer.send_message(word_selector.sample()),
        3000
    )

    periodic_callback.start()
    io_loop.start()


if __name__ == "__main__":
    main()
