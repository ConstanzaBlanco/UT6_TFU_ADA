import json
import pika

# Acá implementamos facade para publicar los eventos de cada servicio,
# como todos los servicios publican events de la misma manera
# entonces realizo uan fachada para facilitarles a esto la publicación de eventos
class RabbitMQEvents:
    
    def __init__(self, host="localhost"):
        self.host = host

    def _get_channel(self):
        connection = pika.BlockingConnection(pika.ConnectionParameters(self.host))
        channel = connection.channel()
        return connection, channel
    
    #llamarían a esta función para publicarlos
    def publish(self, event_name, data):
        connection, channel = self._get_channel()

        channel.queue_declare(queue=event_name, durable=True)

        channel.basic_publish(
            exchange="",
            routing_key=event_name,
            body=json.dumps(data),
            properties=pika.BasicProperties(delivery_mode=2)
        )

        connection.close()
    
    #Para que los servicios escuchen eventos de colas determinadas de RabbitMQ
    def listen(self, event_names, callbacks, waiting_message):
        connection, channel = self._get_channel()

        for event_name in event_names:
            channel.queue_declare(queue=event_name, durable=True)

            channel.basic_consume(
                queue=event_name,
                on_message_callback=callbacks[event_name],
                auto_ack=True
            )

        print(waiting_message)
        channel.start_consuming()
