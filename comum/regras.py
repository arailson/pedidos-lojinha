import time

# Quantidade disponível por produto (fixa, só para o exemplo). Borracha está esgotada.
ESTOQUE = {"Caneta": 20, "Caderno": 20, "Mochila": 20, "Borracha": 0}


def enviar_email(pedido):
    print(f"Enviando e-mail para {pedido['cliente']}: pedido {pedido['id']} "
          f"({pedido['quantidade']}x {pedido['produto']}) recebido!")


def baixar_estoque(pedido):
    produto, quantidade = pedido["produto"], pedido["quantidade"]
    if ESTOQUE.get(produto, 0) < quantidade:
        raise ValueError(f"pedido {pedido['id']}: sem estoque de {produto}")

    print(f"Estoque: baixando {quantidade}x {produto} (pedido {pedido['id']})...")
    time.sleep(5)  # simula um trabalho lento: dá tempo de derrubar o consumer no meio
    print(f"Estoque: pedido {pedido['id']} concluído")
