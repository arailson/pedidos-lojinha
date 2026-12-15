from comum.regras import enviar_email
from rabbitmq.infra import consumir

consumir("pedidos.email", enviar_email)
