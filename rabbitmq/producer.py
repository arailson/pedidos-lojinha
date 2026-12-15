from comum.pedido import criar_pedido, para_bytes
from rabbitmq.infra import EXCHANGE, abrir_conexao, declarar_exchange

with abrir_conexao() as conexao:
    canal = conexao.channel()
    declarar_exchange(canal)

    pedido = criar_pedido()
    canal.basic_publish(exchange=EXCHANGE, routing_key="", body=para_bytes(pedido))
    print(f"Pedido enviado: {pedido}")
