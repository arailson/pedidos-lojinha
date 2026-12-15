import sys

from confluent_kafka import Producer

from comum.pedido import criar_pedido, para_bytes
from kafka.infra import SERVIDOR, TOPICO, criar_topico


def ao_confirmar(erro, mensagem):
    """Chamada quando o Kafka confirma (ou recusa) a gravação."""
    if erro:
        print(f"Falha ao enviar: {erro}")
    else:
        print(f"Gravado: cliente {mensagem.key().decode()} -> partição {mensagem.partition()}, "
              f"offset {mensagem.offset()}")


quantidade = int(sys.argv[1]) if len(sys.argv) > 1 else 1

criar_topico()
producer = Producer({"bootstrap.servers": SERVIDOR})

for _ in range(quantidade):
    pedido = criar_pedido()
    # A chave decide a partição: pedidos do mesmo cliente caem sempre na mesma (e em ordem).
    producer.produce(TOPICO, key=pedido["cliente"], value=para_bytes(pedido), on_delivery=ao_confirmar)

producer.flush()  # envio é assíncrono: espera todas as confirmações antes de sair
