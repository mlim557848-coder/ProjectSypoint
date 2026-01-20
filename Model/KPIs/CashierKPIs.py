# Model/CashierKPIs.py
from Utilities.DatabaseConnection import getConnection
import datetime

class CashierKPIs:
    """
    KPI and table data retrieval for Cashier Dashboard.
    All methods filter by the current cashier_id.
    """

    @staticmethod
    def get_todays_sales(cashier_id: int) -> float:
        """Total sales (total_amount) for today by this cashier."""
        try:
            conn = getConnection()
            cursor = conn.cursor()
            today = datetime.date.today()
            query = """
                SELECT COALESCE(SUM(total_amount), 0)
                FROM transactions
                WHERE cashier_id = %s
                  AND status = 'completed'
                  AND DATE(transaction_date) = %s
            """
            cursor.execute(query, (cashier_id, today))
            total = cursor.fetchone()[0]
            cursor.close()
            conn.close()
            return float(total)
        except Exception as e:
            print(f"Error in get_todays_sales: {e}")
            return 0.0

    @staticmethod
    def get_todays_items_sold(cashier_id: int) -> int:
        """Total items sold (quantity) today by this cashier."""
        try:
            conn = getConnection()
            cursor = conn.cursor()
            today = datetime.date.today()
            query = """
                SELECT COALESCE(SUM(ti.quantity), 0)
                FROM transaction_items ti
                JOIN transactions t ON ti.transaction_id = t.transaction_id
                WHERE t.cashier_id = %s
                  AND t.status = 'completed'
                  AND DATE(t.transaction_date) = %s
            """
            cursor.execute(query, (cashier_id, today))
            total = cursor.fetchone()[0]
            cursor.close()
            conn.close()
            return int(total)
        except Exception as e:
            print(f"Error in get_todays_items_sold: {e}")
            return 0