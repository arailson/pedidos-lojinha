from comum.pedido import de_bytes
from rabbitmq.infra import consumir


def ao_receber(canal, metodo, propriedades, corpo):
    pedido = de_bytes(corpo)
    print(f"Estoque: baixando {pedido['quantidade']}x {pedido['produto']} "
          f"(pedido {pedido['id']})")


consumir("pedidos.estoque", ao_receber)
