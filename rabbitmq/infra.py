import time

import pika

EXCHANGE = "pedidos"


def abrir_conexao():
    return pika.Connection(pika.ConnectionParameters("localhost"))


def declarar_exchange(canal):
    canal.exchange_declare(exchange=EXCHANGE, exchange_type="fanout", durable=True)


def consumir(fila, ao_receber):
    """Cria a fila própria do consumer, liga na exchange e fica recebendo pedidos."""
    with abrir_conexao() as conexao:
        canal = conexao.channel()
        declarar_exchange(canal)
        canal.queue_declare(queue=fila, durable=True)
        canal.queue_bind(queue=fila, exchange=EXCHANGE)
        canal.basic_consume(queue=fila, on_message_callback=ao_receber, auto_ack=True)

        print(f"[{fila}] aguardando pedidos. Ctrl+C para sair.")
        try:
            # o callback roda em outra thread: mantemos o programa vivo.
            # (Event().wait() não responde ao Ctrl+C no Windows, por isso o sleep.)
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            pass
