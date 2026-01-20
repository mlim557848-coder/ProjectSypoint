from Model.KPIs.CashierKPIs import CashierKPIs
from Model.Tables.CashierTables import CashierTables
from View.CashierGUI.CashierDashboard import CashierDashboard
from View.LoginGUI.Login import LoginView

class CashierDashboardController:
    """
    Controller for Cashier Dashboard.
    Receives current_user from login, fetches data, and connects navigation.
    """
    def __init__(self, current_user: dict):
        self.transaction_ctrl = None
        self.login_ctrl = None
        self.current_user = current_user
        self.cashier_id = current_user.get('user_id')
        self.role = current_user.get('role', 'Cashier')
        self.view = None
        self._load_data()

    def _load_data(self):
        """Fetch and format data for the dashboard."""
        self.todays_sales = CashierKPIs.get_todays_sales(self.cashier_id)
        self.items_sold_today = CashierKPIs.get_todays_items_sold(self.cashier_id)
        self.transactions_raw = CashierTables.get_todays_transactions(self.cashier_id)
        self.transactions_formatted = self._format_transactions(self.transactions_raw)

    @staticmethod
    def _format_transactions(raw_data: list[dict]) -> list[list]:
        """Format data for the QTableWidget."""
        formattedData = []
        for row in raw_data:
            time_str = row['transaction_date'].strftime("%I:%M %p") if row['transaction_date'] else "N/A"
            # Safe handling: if payment_method is None, use 'Unknown'
            payment = (row['payment_method'] or 'Unknown').capitalize()
            formattedData.append([
                row['transaction_number'],
                time_str,
                str(row['items_count']),
                f"PHP {row['total_amount']:.2f}",
                payment,
                row['cashier_name']
            ])
        return formattedData

    def open_dashboard(self):
        """Launch the Cashier Dashboard with loaded data."""
        self.view = CashierDashboard()
        # Update KPIs and table
        self.view.update_kpi_sales(f"PHP {self.todays_sales:,.2f}")
        self.view.update_kpi_items(str(self.items_sold_today))
        self.view.update_transactions_table(self.transactions_formatted)

        # Connect navigation buttons
        self.view.dashboardButton.clicked.connect(lambda: None)  # Already on dashboard
        self.view.transactionButton.clicked.connect(self.navigate_to_transaction)
        # self.view.logoutButton.clicked.connect(self.logout)

        self.view.show()

    def navigate_to_transaction(self):
         """Close dashboard and open transaction window."""
         if self.view:
             self.view.close()
         from Controller.Cashier.TransactionController import TransactionController
         self.transaction_ctrl = TransactionController(self.current_user)  # Pass user
         self.transaction_ctrl.open_transaction()

    # def logout(self):
    #     """Close dashboard and return to login."""
    #     if self.view:
    #         self.view.close()
    #     from Controller.Login.LoginController import LoginController
    #     login_view = LoginView()
    #     self.login_ctrl = LoginController()
    #     login_view.show()