from confluent_kafka import KafkaError, KafkaException
from confluent_kafka.admin import AdminClient, NewTopic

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
