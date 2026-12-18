import tornado.ioloop
import tornado.websocket


class WebSocketClient:
    def __init__(self, io_loop):
        self.io_loop = io_loop
        self.connection = None

    def start(self):
        self.connect_and_read()

    def stop(self):
        self.io_loop.stop()

    async def connect_and_read(self):
        print("Connecting to server...")

        try:
            self.connection = await tornado.websocket.websocket_connect(
                "ws://localhost:8888/websocket/",
                ping_interval=30,
                ping_timeout=60
            )

            print("Connected to WebSocket Server!")

            self.connection.read_message(
                callback=self.on_message
            )

        except Exception as error:
            print("Could not connect:", error)
            print("Retrying in 3 seconds...")
            self.io_loop.call_later(3, self.connect_and_read)

    def on_message(self, message):
        if message is None:
            print("Disconnected from server!")
            print("Reconnecting...")
            self.io_loop.call_later(3, self.connect_and_read)
            return

        print("Received from server:", message)

        self.connection.read_message(
            callback=self.on_message
        )


def main():
    io_loop = tornado.ioloop.IOLoop.current()

    client = WebSocketClient(io_loop)

    io_loop.add_callback(client.start)

    print("WEBSOCKET CLIENT STARTED...")
    io_loop.start()


if __name__ == "__main__":
    main()
