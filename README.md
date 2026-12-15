# pedidos-lojinha

Projeto de estudo de mensageria (RabbitMQ e Kafka). Um **producer** cria pedidos de uma lojinha e dois **consumers** (e-mail e estoque) os processam.

## Pré-requisitos
- Docker Desktop
- Python 3.13
- Git

## Como subir o ambiente
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
docker compose up -d
python rabbitmq/teste_conexao.py   # deve imprimir "Conectado ao RabbitMQ!"
```
Painel do RabbitMQ: http://localhost:15672 (usuário `guest`, senha `guest`).

## Etapas
1. Ambiente com RabbitMQ no Docker e conexão via Python
