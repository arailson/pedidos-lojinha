import time

import pika

from comum.pedido import de_bytes

EXCHANGE = "pedidos"

# Mensagem gravada em disco pelo broker: sobrevive a um reinício do RabbitMQ.
PERSISTENTE = pika.BasicProperties(delivery_mode=pika.DeliveryMode.Persistent)


def abrir_conexao():
    return pika.Connection(pika.ConnectionParameters("localhost"))


def declarar_exchange(canal):
    canal.exchange_declare(exchange=EXCHANGE, exchange_type="fanout", durable=True)


def consumir(fila, processar):
    """Cria a fila própria do consumer, liga na exchange e processa um pedido por vez."""

    def ao_receber(canal, metodo, propriedades, corpo):
        processar(de_bytes(corpo))
        # O ack só vem DEPOIS de processar: se o consumer cair antes disso,
        # o RabbitMQ devolve a mensagem para a fila e ela é entregue de novo.
        canal.basic_ack(delivery_tag=metodo.delivery_tag)

    with abrir_conexao() as conexao:
        canal = conexao.channel()
        declarar_exchange(canal)
        canal.queue_declare(queue=fila, durable=True)
        canal.queue_bind(queue=fila, exchange=EXCHANGE)
        canal.basic_qos(prefetch_count=1)  # só 1 mensagem sem ack por vez
        canal.basic_consume(queue=fila, on_message_callback=ao_receber)  # auto_ack=False

        print(f"[{fila}] aguardando pedidos. Ctrl+C para sair.")
        try:
            # o callback roda em outra thread: mantemos o programa vivo.
            # (Event().wait() não responde ao Ctrl+C no Windows, por isso o sleep.)
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            pass
