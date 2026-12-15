from comum.regras import enviar_email
from kafka.infra import consumir

consumir("pedidos.email", enviar_email)
