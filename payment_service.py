import sqlite3
import json
from event import RabbitMQEvents


event = RabbitMQEvents()

def process_payment(order_id, product, payment_success):
    conn = sqlite3.connect("payments.db")

    if payment_success:
        status = "APPROVED"
        event_name = "payment_approved"
        print("[PAYMENT] Pago aprobado")
    else:
        status = "FAILED"
        event_name = "payment_failed"
        print("[PAYMENT] Pago fallido intencionalmente")

    conn.execute(
        "INSERT OR REPLACE INTO payments(id, order_id, status) VALUES (?, ?, ?)",
        (order_id, order_id, status)
    )

    conn.commit()
    conn.close()

    event.publish(event_name, {
        "order_id": order_id,
        "product": product,
        "payment_success": payment_success,
    })

    print(f"[PAYMENT] Evento enviado: {event_name}")


def listen_stock_reserved():

    def stock_reserved_callback(ch, method, properties, body):
        data = json.loads(body)
        print("[PAYMENT] Evento recibido: stock_reserved")
        process_payment(data["order_id"], data["product"], data["payment_success"])

    event.listen(
    event_names=["stock_reserved"],
    callbacks={
        "stock_reserved": stock_reserved_callback
    },
    waiting_message="[PAYMENT] Esperando evento stock_reserved..."
)


if __name__ == "__main__":
    listen_stock_reserved()