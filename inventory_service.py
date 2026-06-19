import json
from event import RabbitMQEvents
from repositories import InventoryRepository

event = RabbitMQEvents()
inventory_repository = InventoryRepository()

def reserve_stock(order_id, product,payment_success):
    new_quantity = inventory_repository.reserve_stock(product)

    if new_quantity is None:
        print("[INVENTORY] No hay stock disponible")

        event.publish("stock_failed", {
            "order_id": order_id,
            "product": product,
            "payment_success": payment_success
        })

        print("[INVENTORY] Evento enviado: stock_failed")
        return

    print(f"[INVENTORY] Stock reservado. Stock actual: {new_quantity}")

    event.publish("stock_reserved", {
        "order_id": order_id,
        "product": product,
        "payment_success": payment_success
    })

    print("[INVENTORY] Evento enviado: stock_reserved")

#Reroll
def restore_stock(order_id, product):
    quantity = inventory_repository.restore_stock(product)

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