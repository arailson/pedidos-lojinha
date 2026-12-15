import pika

from comum.pedido import criar_pedido, para_bytes

FILA = "pedidos"

with pika.Connection(pika.ConnectionParameters("localhost")) as conexao:
    canal = conexao.channel()
    canal.queue_declare(queue=FILA, durable=True)

    pedido = criar_pedido()
    canal.basic_publish(exchange="", routing_key=FILA, body=para_bytes(pedido))
    print(f"Pedido enviado: {pedido}")
