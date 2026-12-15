from comum.regras import baixar_estoque
from rabbitmq.infra import consumir

consumir("pedidos.estoque", baixar_estoque)
