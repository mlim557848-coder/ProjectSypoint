from Utilities.DatabaseConnection import getConnection

class CashierTables:
    @staticmethod
    def get_todays_transactions(cashier_id: int) -> list[dict]:
        """
        Simplified: Fetch today's completed transactions for the cashier.
        Returns 6 columns: transaction_number, transaction_date, items_count, total_amount, payment_method, cashier_name
        """
        try:
            conn = getConnection()
            cursor = conn.cursor(dictionary=True)
            query = """
                SELECT 
                    t.transaction_number,
                    t.transaction_date,
                    COUNT(ti.item_id) AS items_count,
                    t.total_amount,
                    COALESCE(tp.payment_method, 'Unknown') AS payment_method,
                    CONCAT(u.first_name, ' ', u.last_name) AS cashier_name
                FROM transactions t
                LEFT JOIN transaction_items ti ON t.transaction_id = ti.transaction_id
                LEFT JOIN transaction_payments tp ON t.transaction_id = tp.transaction_id
                JOIN users u ON t.cashier_id = u.user_id
                WHERE t.cashier_id = %s
                  AND t.status = 'completed'
                  AND DATE(t.transaction_date) = CURDATE()
                GROUP BY t.transaction_id
                ORDER BY t.transaction_date DESC
            """
            cursor.execute(query, (cashier_id,))
            records = cursor.fetchall()
            cursor.close()
            conn.close()
            return records
        except Exception as e:
            print(f"Error in get_todays_transactions: {e}")
            return []