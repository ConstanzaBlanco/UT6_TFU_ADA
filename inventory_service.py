import sqlite3
import json
from event import RabbitMQEvents

event = RabbitMQEvents()

def reserve_stock(order_id, product,payment_success):
    conn = sqlite3.connect("inventory.db")
    cursor = conn.cursor()

    cursor.execute("SELECT quantity FROM inventory WHERE product = ?", (product,))
    row = cursor.fetchone()

    if row is None or row[0] <= 0:
        conn.close()
        print("[INVENTORY] No hay stock disponible")

        event.publish("stock_failed", {
            "order_id": order_id,
            "product": product,
            "payment_success": payment_success
        })

        print("[INVENTORY] Evento enviado: stock_failed")
        return

    new_quantity = row[0] - 1

    cursor.execute(
        "UPDATE inventory SET quantity = ? WHERE product = ?",
        (new_quantity, product)
    )

    conn.commit()
    conn.close()

    print(f"[INVENTORY] Stock reservado. Stock actual: {new_quantity}")

    event.publish("stock_reserved", {
        "order_id": order_id,
        "product": product,
        "payment_success": payment_success
    })

    print("[INVENTORY] Evento enviado: stock_reserved")

#Reroll
def restore_stock(order_id, product):
    conn = sqlite3.connect("inventory.db")
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE inventory SET quantity = quantity + 1 WHERE product = ?",
        (product,)
    )

    conn.commit()

    cursor.execute("SELECT quantity FROM inventory WHERE product = ?", (product,))
    quantity = cursor.fetchone()[0]

    conn.close()

    print(f"[INVENTORY] Compensación ejecutada. Stock restaurado: {quantity}")


def listen_events():

    def order_created_callback(ch, method, properties, body):
        data = json.loads(body)
        print("[INVENTORY] Evento recibido: order_created")
        reserve_stock(data["order_id"], data["product"], data["payment_success"])

    def order_cancelled_callback(ch, method, properties, body):
        data = json.loads(body)
        print("[INVENTORY] Evento recibido: order_cancelled")
        restore_stock(data["order_id"], data["product"])

    event.listen(
    event_names=["order_created", "order_cancelled"],
    callbacks={
        "order_created": order_created_callback,
        "order_cancelled": order_cancelled_callback
    },
    waiting_message="[INVENTORY] Esperando eventos..."
    )




if __name__ == "__main__":
    listen_events()