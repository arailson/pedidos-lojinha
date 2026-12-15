import threading

import pika

from comum.pedido import de_bytes

FILA = "pedidos"


def ao_receber(canal, metodo, propriedades, corpo):
    pedido = de_bytes(corpo)
    print(f"Enviando e-mail para {pedido['cliente']}: pedido {pedido['id']} "
          f"({pedido['quantidade']}x {pedido['produto']}) recebido!")


with pika.Connection(pika.ConnectionParameters("localhost")) as conexao:
    canal = conexao.channel()
    canal.queue_declare(queue=FILA, durable=True)
    canal.basic_consume(queue=FILA, on_message_callback=ao_receber, auto_ack=True)

    print("Aguardando pedidos. Ctrl+C para sair.")
    try:
        threading.Event().wait()  # o callback roda em outra thread: mantemos o programa vivo
    except KeyboardInterrupt:
        pass
