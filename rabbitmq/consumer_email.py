from comum.pedido import de_bytes
from rabbitmq.infra import consumir


def ao_receber(canal, metodo, propriedades, corpo):
    pedido = de_bytes(corpo)
    print(f"Enviando e-mail para {pedido['cliente']}: pedido {pedido['id']} "
          f"({pedido['quantidade']}x {pedido['produto']}) recebido!")


consumir("pedidos.email", ao_receber)
