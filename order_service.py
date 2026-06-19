import sqlite3
import json
from event import RabbitMQEvents

event= RabbitMQEvents()


def create_order(order_id, producto, payment_success):
    # Guarda el pedido en la base local del servicio Order
    conn = sqlite3.connect("orders.db")

    conn.execute(
        "INSERT OR REPLACE INTO orders(id, product, status) VALUES (?, ?, ?)",
        (order_id, producto, "PENDING")
    )

    conn.commit()
    conn.close()

    print("[ORDER] Pedido creado con estado PENDING")

    # Publica evento para que Inventory Service lo procese
    event.publish("order_created", {
        "order_id": order_id,
        "product": producto,
        "payment_success": payment_success
    })

    print("[ORDER] Evento enviado: order_created")


def listen_payment_events():
    # Escucha eventos del Payment Service

    def payment_approved_callback(ch, method, properties, body):
        data = json.loads(body)

        conn = sqlite3.connect("orders.db")
        conn.execute(
            "UPDATE orders SET status = ? WHERE id = ?",
            ("CONFIRMED", data["order_id"])
        )
        conn.commit()
        conn.close()

        print("[ORDER] Pago aprobado. Pedido CONFIRMED")

    def payment_failed_callback(ch, method, properties, body):
        data = json.loads(body)

        conn = sqlite3.connect("orders.db")
        conn.execute(
            "UPDATE orders SET status = ? WHERE id = ?",
            ("CANCELLED", data["order_id"])
        )
        conn.commit()
        conn.close()

        print("[ORDER] Pago fallido. Pedido CANCELLED")

        # Compensación: avisa que el pedido fue cancelado
        event.publish("order_cancelled", {
            "order_id": data["order_id"],
            "product": data["product"]
        })

        print("[ORDER] Evento enviado: order_cancelled")

    def stock_failed_callback(ch, method, properties, body):
        data = json.loads(body)

        conn = sqlite3.connect("orders.db")
        conn.execute(
            "UPDATE orders SET status = ? WHERE id = ?",
            ("CANCELLED", data["order_id"])
        )
        conn.commit()
        conn.close()

        print("[ORDER] Stock no disponible. Pedido CANCELLED")

    event.listen(
        event_names=["payment_approved", "payment_failed", "stock_failed"],
        callbacks={
            "payment_approved": payment_approved_callback,
            "payment_failed": payment_failed_callback,
            "stock_failed": stock_failed_callback
        },
        waiting_message="[ORDER] Esperando eventos de pago..."
    )


if __name__ == "__main__":
    listen_payment_events()
