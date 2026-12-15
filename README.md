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

## Como rodar (RabbitMQ, etapa 3)
Execute sempre a partir da raiz do projeto, com `python -m` (assim o código compartilhado em `comum/` é encontrado).

```powershell
python -m rabbitmq.consumer_email     # terminal 1
python -m rabbitmq.consumer_estoque   # terminal 2
python -m rabbitmq.producer           # terminal 3: envia 1 pedido por execução
```
Cada pedido aparece nos **dois** consumers. O producer publica na exchange `pedidos` (tipo *fanout*), que copia a mensagem para cada fila ligada a ela: `pedidos.email` e `pedidos.estoque`.

Experimentos:
- Aba *Exchanges* do painel, exchange `pedidos`: veja os *bindings* para as duas filas.
- Desligue só o consumer de estoque, envie pedidos e veja a fila `pedidos.estoque` acumular (*Ready*) enquanto o e-mail segue normal.
- Ligue **duas** instâncias de `consumer_email`: elas dividem a mesma fila, então cada pedido vai para uma só delas.

## Etapas
1. Ambiente com RabbitMQ no Docker e conexão via Python
2. RabbitMQ: producer → fila `pedidos` → 1 consumer (e-mail)
3. Exchange *fanout*: e-mail e estoque recebem todo pedido, cada um com sua fila
