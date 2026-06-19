import sqlite3

#Guarda en SQLite
class OrderRepository:
    def __init__(self, database_path="orders.db"):
        self.database_path = database_path

    def create(self, order_id, product):
        with sqlite3.connect(self.database_path) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO orders(id, product, status) VALUES (?, ?, ?)",
                (order_id, product, "PENDING")
            )

    def confirm(self, order_id):
        self.update_status(order_id, "CONFIRMED")

    def cancel(self, order_id):
        self.update_status(order_id, "CANCELLED")

    def update_status(self, order_id, status):
        with sqlite3.connect(self.database_path) as conn:
            conn.execute(
                "UPDATE orders SET status = ? WHERE id = ?",
                (status, order_id)
            )


class InventoryRepository:
    def __init__(self, database_path="inventory.db"):
        self.database_path = database_path

    def reserve_stock(self, product):
        with sqlite3.connect(self.database_path) as conn:
            cursor = conn.cursor()

            cursor.execute(
                "SELECT quantity FROM inventory WHERE product = ?",
                (product,)
            )

            row = cursor.fetchone()

            if row is None or row[0] <= 0:
                return None

            new_quantity = row[0] - 1

            cursor.execute(
                "UPDATE inventory SET quantity = ? WHERE product = ?",
                (new_quantity, product)
            )

            return new_quantity

    def restore_stock(self, product):
        with sqlite3.connect(self.database_path) as conn:
            cursor = conn.cursor()

            cursor.execute(
                "UPDATE inventory SET quantity = quantity + 1 WHERE product = ?",
                (product,)
            )

            cursor.execute(
                "SELECT quantity FROM inventory WHERE product = ?",
                (product,)
            )

            return cursor.fetchone()[0]

class PaymentRepository:
    def __init__(self, database_path="payments.db"):
        self.database_path = database_path

    def save(self, order_id, status):
        with sqlite3.connect(self.database_path) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO payments(id, order_id, status) VALUES (?, ?, ?)",
                (order_id, order_id, status)
            )