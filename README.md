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

## Erros e dead letter queue (etapa 5)
Se o consumer falha ao processar (ex.: **Borracha está esgotada** no estoque), ele **rejeita** a mensagem sem devolvê-la à fila (`requeue=False`). O RabbitMQ a manda para a *dead letter exchange* `pedidos.dlx`, que a entrega na fila de erros do consumer: `pedidos.estoque.dlq` ou `pedidos.email.dlq`.

Experimento:
1. Ligue os dois consumers e rode `python -m rabbitmq.producer` várias vezes. Cada produto sai ao acaso, então cedo ou tarde sai uma Borracha.
2. O terminal do estoque imprime `REJEITADO: ... sem estoque de Borracha` e o e-mail segue normal.
3. No painel, aba *Queues*, a fila `pedidos.estoque.dlq` passa a ter mensagens. Clique nela, abra *Get messages* e veja o pedido que falhou (o modo padrão *Nack message requeue true* só espia, não remove).

Se você vinha da etapa 4: a fila precisou ser recriada para ganhar o apontamento para a DLX, porque o RabbitMQ não deixa alterar esses argumentos numa fila já existente. Apague `pedidos.email` e `pedidos.estoque` no painel (botão *Delete* dentro da fila) antes de subir os consumers.

## Kafka: tópico e producer (etapa 6)
O Kafka sobe junto com o RabbitMQ (`docker compose up -d`) e escuta em `localhost:9092`.

```powershell
python -m kafka.producer 6   # envia 6 pedidos (sem número, envia 1)
```
O producer cria o tópico `pedidos` (3 partições) se ele não existir e usa o **cliente como chave**: pedidos do mesmo cliente caem sempre na mesma partição, em ordem.

Para ver o tópico por dentro:
```powershell
docker compose exec kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --describe --topic pedidos
docker compose exec kafka /opt/kafka/bin/kafka-console-consumer.sh --bootstrap-server localhost:9092 --topic pedidos --from-beginning --timeout-ms 8000 --property print.partition=true --property print.key=true --property print.offset=true
```
O consumer de teste encerra sozinho depois de 8s sem mensagens novas; o erro de timeout no fim é esperado.

## Kafka: consumers e consumer groups (etapa 7)
```powershell
python -m kafka.consumer_email     # terminal 1 (grupo pedidos.email)
python -m kafka.consumer_estoque   # terminal 2 (grupo pedidos.estoque)
python -m kafka.producer 3         # terminal 3
```
Cada **grupo** guarda o seu próprio offset, então e-mail e estoque leem o tópico inteiro, cada um no seu ritmo. Um grupo novo começa do início (`auto.offset.reset=earliest`), por isso, na primeira vez, os consumers processam todo o histórico do tópico. O offset só avança depois de processar (`commit` manual): se o consumer cair no meio, a mensagem é lida de novo.

Experimentos:
- **Ver o progresso dos grupos** (coluna `LAG` = mensagens que ainda faltam ler):
  `docker compose exec kafka /opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server localhost:9092 --describe --all-groups`
- **Replay:** pare os consumers com **Ctrl+C** (assim eles avisam o Kafka que saíram) e rode
  `docker compose exec kafka /opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server localhost:9092 --group pedidos.email --topic pedidos --reset-offsets --to-earliest --execute`
  Ao religar `kafka.consumer_email`, ele reprocessa todo o histórico. O reset só funciona com o grupo **inativo**; se você matar o processo em vez de usar Ctrl+C, o Kafka espera uns 45s (session timeout) para considerar o grupo parado.
- **Dividir o trabalho:** ligue **duas** instâncias do mesmo consumer (mesmo grupo). O Kafka divide as 3 partições entre elas (ex.: 2 + 1). Mais instâncias que partições deixam as sobrantes ociosas.

Diferença para o RabbitMQ: não existe "rejeitar" nem DLQ pronta. O consumer decide o que fazer com um erro; aqui ele só registra e segue.

## Comparação: RabbitMQ × Kafka (etapa 8)
O mesmo cenário (pedido → e-mail + estoque) foi feito nos dois. A diferença está no modelo de cada um.

- **RabbitMQ é um carteiro.** O broker recebe a mensagem, decide para quais filas ela vai (exchange + bindings), entrega, espera o ack e **apaga**. Ele controla quem já recebeu o quê.
- **Kafka é um diário.** O broker só **anota** as mensagens, em ordem, num log que **continua lá** depois de lidas. Cada consumer group guarda até onde leu (offset) e escolhe de onde ler.

### Os mesmos conceitos, nos dois mundos
| Ideia | RabbitMQ | Kafka |
|---|---|---|
| Onde o producer publica | exchange `pedidos` (fanout) | tópico `pedidos` |
| Quem guarda as mensagens | uma **fila por consumer** (`pedidos.email`, `pedidos.estoque`) | **um log só**, com 3 partições |
| Cada consumer ler tudo | uma fila para cada um | um **consumer group** para cada um |
| Confirmar que processou | `basic_ack` (a mensagem some da fila) | `commit` do offset (a mensagem continua no log) |
| Se o consumer cair no meio | a mensagem volta para a fila (*unacked* → *ready*) | o offset não avançou, então ela é lida de novo |
| Dividir trabalho entre instâncias | várias instâncias na **mesma fila** | várias instâncias no **mesmo grupo** (dividem as partições) |
| Ordem | dentro da fila | dentro da partição (a **chave** decide qual) |
| Mensagem com erro | `reject` → **DLQ** pronta | não existe; o consumer decide (ex.: outro tópico) |
| Reler o passado | não dá, a mensagem foi apagada | dá: `--reset-offsets --to-earliest` |
| Sobrevive a reinício | fila `durable` + mensagem persistente | sim, o log fica em disco |
| Como o consumer recebe | o broker chama o seu callback | o consumer pergunta (`poll`) |

### Quando escolher cada um
- **RabbitMQ**: tarefas e fluxos de trabalho ("envie este e-mail", "processe este pedido"), roteamento flexível, e cada mensagem tratada uma vez, com retentativa e DLQ prontas.
- **Kafka**: fluxo contínuo de eventos, muito volume, vários sistemas lendo o mesmo histórico, e necessidade de **reprocessar** o passado.
- Para esta lojinha, qualquer um serviria. O RabbitMQ encaixa melhor no "processar cada pedido uma vez, com tratamento de erro"; o Kafka brilha se quisermos, por exemplo, relatórios que releiam todos os pedidos.

## Estrutura do projeto
```
pedidos-lojinha/
├── docker-compose.yml        # RabbitMQ e Kafka
├── requirements.txt          # pika, confluent-kafka
├── comum/
│   ├── pedido.py             # gera o pedido e converte JSON <-> bytes
│   └── regras.py             # o que cada consumer faz (e-mail, estoque)
├── rabbitmq/                 # infra.py (conexão, filas, ack, DLQ), producer, consumers
└── kafka/                    # infra.py (tópico, consumer group, commit), producer, consumers
```
A parte que muda entre os brokers fica em `infra.py`; as regras de negócio são as mesmas nos dois (`comum/`).

## Etapas
1. Ambiente com RabbitMQ no Docker e conexão via Python
2. RabbitMQ: producer → fila `pedidos` → 1 consumer (e-mail)
3. Exchange *fanout*: e-mail e estoque recebem todo pedido, cada um com sua fila
4. Confiabilidade: ack manual, mensagens persistentes e prefetch
5. Erros: rejeição e dead letter queue
6. Kafka no Docker + producer (tópico com partições)
7. Kafka: consumers de e-mail e estoque com consumer groups, offset e replay
8. Comparação final RabbitMQ × Kafka
