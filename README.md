```markdown
# UT6_TFU_ADA

Prueba de concepto para la Unidad 6.

Tema: **Colas de mensajes con RabbitMQ**

El proyecto simula un flujo de pedidos usando servicios independientes que se comunican mediante eventos en RabbitMQ.

## Video guía

Para instalar Docker, RabbitMQ y entender el uso básico, se puede usar este video como guía:

https://youtu.be/xnRM_aeznXc

## Servicios

- `order_service.py`: crea pedidos y actualiza su estado.
- `inventory_service.py`: reserva o restaura stock.
- `payment_service.py`: procesa pagos simulados.
- `main.py`: envía pedidos de prueba.

## Tecnologías

- Python
- RabbitMQ
- Docker
- SQLite
- Pika

## Patrones utilizados

- Facade
- Repository/DAO
- Strategy
- Producer/Consumer
- Saga Pattern

## Instalación de dependencias

Instalar la librería `pika`:

```powershell
py -m pip install pika
```

## Levantar RabbitMQ con Docker

Para ejecutar RabbitMQ se utiliza Docker.

Si es la primera vez, ejecutar:

```powershell
docker run -d --hostname rabbitmq-demo --name rabbitmq-demo -p 5672:5672 -p 15672:15672 rabbitmq:4-management
```

Este comando descarga la imagen de RabbitMQ y levanta un contenedor con:

- Puerto `5672`: comunicación AMQP usada por los scripts Python.
- Puerto `15672`: interfaz web de administración.

Si el contenedor ya fue creado antes y está apagado, ejecutar:

```powershell
docker start rabbitmq-demo
```

Verificar que RabbitMQ esté corriendo:

```powershell
docker ps
```

Debe aparecer el contenedor:

```text
rabbitmq-demo
```

## Interfaz web de RabbitMQ

Abrir en el navegador:

```text
http://127.0.0.1:15672
```

Credenciales:

```text
Usuario: guest
Contraseña: guest
```

## Inicializar bases de datos

```powershell
py setup_databases.py
```

Esto crea las bases:

- `orders.db`
- `inventory.db`
- `payments.db`

## Ejecutar el proyecto

Abrir tres terminales distintas.

Terminal 1:

```powershell
py order_service.py
```

Terminal 2:

```powershell
py inventory_service.py
```

Terminal 3:

```powershell
py payment_service.py
```

En una cuarta terminal ejecutar:

```powershell
py main.py
```

## Flujo general

1. Order Service crea un pedido.
2. Publica `order_created`.
3. Inventory Service reserva stock.
4. Publica `stock_reserved`.
5. Payment Service procesa el pago.
6. Publica `payment_approved` o `payment_failed`.
7. Order Service confirma o cancela el pedido.
8. Si el pago falla, Inventory Service restaura el stock.

## Eventos

- `order_created`
- `stock_reserved`
- `stock_failed`
- `payment_approved`
- `payment_failed`
- `order_cancelled`

## Error común

Si aparece:

```text
pika.exceptions.AMQPConnectionError
```

RabbitMQ no está levantado. Ejecutar:

```powershell
docker start rabbitmq-demo
```
```
