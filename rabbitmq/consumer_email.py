from rabbitmq.infra import consumir


def processar(pedido):
    print(f"Enviando e-mail para {pedido['cliente']}: pedido {pedido['id']} "
          f"({pedido['quantidade']}x {pedido['produto']}) recebido!")


consumir("pedidos.email", processar)
