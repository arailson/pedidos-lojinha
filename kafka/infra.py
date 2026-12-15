from confluent_kafka import Consumer, KafkaError, KafkaException
from confluent_kafka.admin import AdminClient, NewTopic

from comum.pedido import de_bytes

SERVIDOR = "localhost:9092"
TOPICO = "pedidos"
PARTICOES = 3


def criar_topico():
    """Cria o tópico `pedidos` com 3 partições (se ele ainda não existir)."""
    admin = AdminClient({"bootstrap.servers": SERVIDOR})
    futuros = admin.create_topics([NewTopic(TOPICO, num_partitions=PARTICOES, replication_factor=1)])
    try:
        futuros[TOPICO].result()
    except KafkaException as erro:
        if erro.args[0].code() != KafkaError.TOPIC_ALREADY_EXISTS:
            raise


def consumir(grupo, processar):
    """Lê o tópico como membro do consumer group `grupo`, um pedido por vez."""
    criar_topico()
    consumer = Consumer({
        "bootstrap.servers": SERVIDOR,
        "group.id": grupo,                # cada grupo guarda o seu próprio offset
        "auto.offset.reset": "earliest",  # grupo novo começa do início do tópico
        "enable.auto.commit": False,      # o offset só avança quando NÓS confirmarmos
    })
    consumer.subscribe([TOPICO])

    print(f"[{grupo}] aguardando pedidos. Ctrl+C para sair.")
    try:
        while True:
            mensagem = consumer.poll(1.0)  # espera até 1s por uma mensagem
            if mensagem is None:
                continue
            if mensagem.error():
                print(f"[{grupo}] erro do Kafka: {mensagem.error()}")
                continue

            try:
                processar(de_bytes(mensagem.value()))
            except Exception as erro:
                # No Kafka não há "rejeitar": o consumer decide o que fazer.
                # Aqui só registramos e seguimos (uma DLQ seria outro tópico).
                print(f"[{grupo}] REJEITADO: {erro}")
            # Commit DEPOIS de processar: se cair antes, a mensagem é lida de novo.
            consumer.commit(message=mensagem, asynchronous=False)
    except KeyboardInterrupt:
        pass
    finally:
        consumer.close()  # avisa o Kafka que saiu, para ele redistribuir as partições
