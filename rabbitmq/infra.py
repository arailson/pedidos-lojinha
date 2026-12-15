import time

import pika

from comum.pedido import de_bytes

EXCHANGE = "pedidos"
EXCHANGE_DLQ = "pedidos.dlx"  # dead letter exchange: recebe as mensagens rejeitadas

# Mensagem gravada em disco pelo broker: sobrevive a um reinício do RabbitMQ.
PERSISTENTE = pika.BasicProperties(delivery_mode=pika.DeliveryMode.Persistent)


def abrir_conexao():
    return pika.Connection(pika.ConnectionParameters("localhost"))


def declarar_exchange(canal):
    canal.exchange_declare(exchange=EXCHANGE, exchange_type="fanout", durable=True)


def declarar_fila(canal, fila):
    """Cria a fila, a fila de mensagens com erro (DLQ) dela e as ligações."""
    dlq = f"{fila}.dlq"
    canal.exchange_declare(exchange=EXCHANGE_DLQ, exchange_type="direct", durable=True)
    canal.queue_declare(queue=dlq, durable=True)
    canal.queue_bind(queue=dlq, exchange=EXCHANGE_DLQ, routing_key=fila)

    # Mensagem rejeitada nesta fila vai para a DLX, com a chave = nome da fila,
    # e a DLX a entrega na DLQ certa.
    canal.queue_declare(queue=fila, durable=True, arguments={
        "x-dead-letter-exchange": EXCHANGE_DLQ,
        "x-dead-letter-routing-key": fila,
    })
    canal.queue_bind(queue=fila, exchange=EXCHANGE)


def consumir(fila, processar):
    """Liga o consumer na sua fila e processa um pedido por vez."""

    def ao_receber(canal, metodo, propriedades, corpo):
        try:
            processar(de_bytes(corpo))
        except Exception as erro:
            print(f"[{fila}] REJEITADO: {erro}")
            # requeue=False: não devolve à fila (senão o mesmo erro se repetiria
            # para sempre). O RabbitMQ manda a mensagem para a DLQ.
            canal.basic_reject(delivery_tag=metodo.delivery_tag, requeue=False)
        else:
            # O ack só vem DEPOIS de processar: se o consumer cair antes disso,
            # o RabbitMQ devolve a mensagem para a fila e ela é entregue de novo.
            canal.basic_ack(delivery_tag=metodo.delivery_tag)

    with abrir_conexao() as conexao:
        canal = conexao.channel()
        declarar_exchange(canal)
        declarar_fila(canal, fila)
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
