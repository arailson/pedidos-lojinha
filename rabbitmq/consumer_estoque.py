import time

from rabbitmq.infra import consumir


def processar(pedido):
    print(f"Estoque: baixando {pedido['quantidade']}x {pedido['produto']} "
          f"(pedido {pedido['id']})...")
    time.sleep(5)  # simula um trabalho lento: dá tempo de derrubar o consumer no meio
    print(f"Estoque: pedido {pedido['id']} concluído")


consumir("pedidos.estoque", processar)
