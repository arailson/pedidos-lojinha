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

## Confiabilidade (etapa 4)
- **Ack manual:** o consumer só confirma (`basic_ack`) depois de processar. Se cair antes, o RabbitMQ devolve a mensagem à fila.
- **Persistência:** fila `durable` + mensagem `PERSISTENTE` = sobrevivem a um reinício do RabbitMQ.
- **Prefetch 1:** cada consumer recebe só 1 mensagem sem ack por vez.

Experimentos:
- Rode `consumer_estoque` (cada pedido leva 5s de propósito), envie um pedido e derrube o consumer **matando o processo** enquanto ele processa (ícone de lixeira do terminal no VS Code). Um Ctrl+C pode encerrar de forma limpa, esperando o processamento terminar. No painel, aba *Queues*, a mensagem aparece em *Unacked* durante o processamento e volta para *Ready* quando o consumer cai. Ao religar, ela é processada de novo.
- Envie pedidos com os consumers desligados e rode `docker compose restart rabbitmq`: as mensagens continuam nas filas.
- Cuidado: `docker compose down` remove o container e os dados dele. Para parar sem perder nada, use `docker compose stop`.

## Etapas
1. Ambiente com RabbitMQ no Docker e conexão via Python
2. RabbitMQ: producer → fila `pedidos` → 1 consumer (e-mail)
3. Exchange *fanout*: e-mail e estoque recebem todo pedido, cada um com sua fila
4. Confiabilidade: ack manual, mensagens persistentes e prefetch
