import pika

with pika.Connection(pika.ConnectionParameters("localhost")):
    print("Conectado ao RabbitMQ!")
