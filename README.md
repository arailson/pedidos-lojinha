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
```
Painel do RabbitMQ: http://localhost:15672 (usuário `guest`, senha `guest`).

## Como rodar (RabbitMQ, etapa 2)
Execute sempre a partir da raiz do projeto, com `python -m` (assim o código compartilhado em `comum/` é encontrado).

```powershell
python -m rabbitmq.consumer_email   # terminal 1: fica aguardando pedidos
python -m rabbitmq.producer         # terminal 2: envia 1 pedido por execução
```
Experimento: rode o producer algumas vezes **sem** o consumer ligado e veja a coluna *Ready* da fila `pedidos` no painel (aba *Queues*). Depois ligue o consumer: ele recebe tudo o que ficou esperando.

## Etapas
1. Ambiente com RabbitMQ no Docker e conexão via Python
2. RabbitMQ: producer → fila `pedidos` → 1 consumer (e-mail)
