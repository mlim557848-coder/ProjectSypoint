from Utilities.DatabaseConnection import getConnection
import datetime

class TransactionModel:
    """
    Handles all database operations related to transactions.
    """

    @staticmethod
    def get_product_by_reference(reference_number: str) -> dict:
        """Retrieve product details by reference number."""
        try:
            conn = getConnection()
            cursor = conn.cursor(dictionary=True)
            query = """
                SELECT product_id, reference_number, product_name, unit_price
                FROM products
                WHERE reference_number = %s AND is_active = TRUE
            """
            cursor.execute(query, (reference_number,))
            product = cursor.fetchone()
            return product or {}
        except Exception as e:
            print(f"[TransactionModel] Error fetching product: {e}")
            return {}
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def create_transaction(cashier_id: int, subtotal: float, tax_amount: float, total_amount: float) -> int:
        """Create a new transaction record and return its ID."""
        try:
            conn = getConnection()
            cursor = conn.cursor()

            # Generate transaction number: TXN-YYYYMMDD-XXXX
            today = datetime.date.today().strftime('%Y%m%d')
            transaction_number = f"TXN-{today}-{datetime.datetime.now().strftime('%H%M%S')}"

            query = """
                INSERT INTO transactions 
                (transaction_number, cashier_id, subtotal, tax_amount, total_amount, status, transaction_date)
                VALUES (%s, %s, %s, %s, %s, 'completed', NOW())
            """
            cursor.execute(query, (transaction_number, cashier_id, subtotal, tax_amount, total_amount))
            transaction_id = cursor.lastrowid

            conn.commit()
            return transaction_id
        except Exception as e:
            print(f"[TransactionModel] Error creating transaction: {e}")
            if conn:
                conn.rollback()
            return 0
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def add_transaction_items(transaction_id: int, items: list) -> bool:
        """Insert all cart items into transaction_items table."""
        if not items:
            return True

        try:
            conn = getConnection()
            cursor = conn.cursor()

            query = """
                INSERT INTO transaction_items 
                (transaction_id, product_id, product_name, quantity, unit_price, line_total)
                VALUES (%s, %s, %s, %s, %s, %s)
            """

            data = [
                (
                    transaction_id,
                    item['product_id'],
                    item['product_name'],
                    item['qty'],
                    item['price'],
                    item['subtotal']
                )
                for item in items
            ]

            cursor.executemany(query, data)
            conn.commit()
            return True
        except Exception as e:
            print(f"[TransactionModel] Error adding transaction items: {e}")
            if conn:
                conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def add_payment(transaction_id: int, method: str, tendered: float, change: float, reference: str = None) -> bool:
        """Record payment details."""
        try:
            conn = getConnection()
            cursor = conn.cursor()

            query = """
                INSERT INTO transaction_payments 
                (transaction_id, payment_method, amount_tendered, change_amount, payment_reference)
                VALUES (%s, %s, %s, %s, %s)
            """
            cursor.execute(query, (transaction_id, method, tendered, change, reference))
            conn.commit()
            return True
        except Exception as e:
            print(f"[TransactionModel] Error adding payment: {e}")
            if conn:
                conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()