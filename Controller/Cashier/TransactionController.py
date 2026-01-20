import datetime
import os
from Model.TransactionModel.TransactionModel import TransactionModel
from View.CashierGUI.TransactionWindow import TransactionView, PaymentPopup, TransactionSuccessPopup
from PyQt6.QtWidgets import QMessageBox
from PyQt6.QtCore import QTimer


class TransactionController:
    """ Controller for the Transaction window. Handles all business logic between TransactionView and TransactionModel. """

    def __init__(self, current_user: dict):
        self.dashboard_controller = None
        self.payment_popup = None
        self.current_user = current_user
        self.cashier_id = current_user.get('user_id')
        self.role = current_user.get('role', 'cashier')
        self.view = None

        # Safe storage for receipt data
        self.last_transaction_id = None
        self.last_payment_data = None
        self.last_cart_items = None
        self.last_cashier_name = None

    def open_transaction(self):
        """Open the transaction window and connect all signals."""
        self.view = TransactionView()

        self.view.searchButton.clicked.connect(self.search_product)
        self.view.addToCartButton.clicked.connect(self.add_to_cart)
        self.view.voidTransactionButton.clicked.connect(self.void_transaction)
        self.view.checkoutButton.clicked.connect(self.proceed_to_payment)
        self.view.dashboardButton.clicked.connect(self.navigate_to_dashboard)

        self.view.show()

    def search_product(self):
        ref = self.view.productSearchInput.text().strip()
        if not ref:
            return

        product = TransactionModel.get_product_by_reference(ref)
        if product:
            self.view.productSearchInput.setText(product['product_name'])
        else:
            QMessageBox.warning(self.view, "Not Found", "Product with this reference number not found.")

    def add_to_cart(self):
        ref = self.view.productSearchInput.text().strip()
        qty = self.view.quantityInput.value()

        if not ref:
            QMessageBox.warning(self.view, "Input Required", "Please enter a reference number.")
            return

        product = TransactionModel.get_product_by_reference(ref)
        if not product:
            QMessageBox.warning(self.view, "Not Found", "Product not found.")
            return

        item = {
            'product_id': product['product_id'],
            'reference_number': product['reference_number'],
            'product_name': product['product_name'],
            'price': float(product['unit_price']),
            'qty': qty,
            'subtotal': float(product['unit_price']) * qty
        }

        self.view.add_item_to_cart(item)

        self.view.productSearchInput.clear()
        self.view.productSearchInput.setFocus()
        self.view.quantityInput.setValue(1)

    def void_transaction(self):
        if self.role.lower() != 'admin':
            QMessageBox.warning(self.view, "Access Denied", "This action requires admin permission.")
            return

        reply = QMessageBox.question(
            self.view,
            "Void Transaction",
            "Are you sure you want to void this transaction?\nThis will clear the cart permanently.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.view.clear_cart()

    def proceed_to_payment(self):
        if not self.view.get_cart_items():
            QMessageBox.warning(self.view, "Empty Cart", "Please add items to the cart before proceeding to payment.")
            return

        base_total = self.view.get_current_total()
        self.payment_popup = PaymentPopup(base_total, self.view)
        self.payment_popup.confirmButton.clicked.connect(lambda: self.confirm_payment(self.payment_popup))
        self.payment_popup.show()

    def confirm_payment(self, popup: PaymentPopup):
        payment_data = popup.get_payment_data()

        if payment_data['tendered'] < payment_data['total']:
            QMessageBox.warning(popup, "Insufficient Payment", "Amount received is less than the total.")
            return

        cart_items = self.view.get_cart_items()

        transaction_id = TransactionModel.create_transaction(
            cashier_id=self.cashier_id,
            subtotal=payment_data['subtotal'],
            tax_amount=payment_data['tax'],
            total_amount=payment_data['total']
        )

        if not transaction_id:
            QMessageBox.critical(self.view, "Error", "Failed to create transaction. Please try again.")
            return

        if not TransactionModel.add_transaction_items(transaction_id, cart_items):
            QMessageBox.critical(self.view, "Error", "Failed to save transaction items.")
            return

        if not TransactionModel.add_payment(
                transaction_id=transaction_id,
                method=payment_data['method'],
                tendered=payment_data['tendered'],
                change=payment_data['change']
        ):
            QMessageBox.critical(self.view, "Error", "Failed to record payment.")
            return

        popup.close()

        cashier_name = f"{self.current_user.get('first_name', '')} {self.current_user.get('last_name', '')}".strip().upper() or "CASHIER"

        # Store receipt data BEFORE showing success popup
        self.last_transaction_id = transaction_id
        self.last_payment_data = payment_data.copy()
        self.last_cart_items = cart_items[:]
        self.last_cashier_name = cashier_name

        success_popup = TransactionSuccessPopup(
            transaction_number=f"TXN-{transaction_id:06d}",
            total_amount=payment_data['total'],
            payment_method=payment_data['method'],
            change_amount=payment_data['change'],
            parent=self.view
        )
        success, result = self._generate_receipt(
            transaction_id=transaction_id,
            payment_data=payment_data,
            cart_items=cart_items,
            cashier_name=cashier_name
        )

        if success:
            QMessageBox.information(
                self.view,
                "Transaction Complete",
                f"Payment successful!\nReceipt saved:\n{result}"
            )
        else:
            QMessageBox.warning(
                self.view,
                "Receipt Warning",
                f"Transaction saved, but receipt failed to save:\n{result}"
            )

        # CRITICAL FIX: Close popup immediately, then schedule receipt generation
        # This breaks the modal nesting and prevents stack corruption
        def handle_print_receipt():
            success_popup.close()  # Close FIRST
            # Use QTimer to defer receipt generation until after popup closes completely
            QTimer.singleShot(100, self.print_last_receipt)

        def handle_close():
            success_popup.close()
            self.view.clear_cart()

        success_popup.printReceiptButton.clicked.connect(handle_print_receipt)
        success_popup.closeButton.clicked.connect(handle_close)

        success_popup.show()

    def print_last_receipt(self):
        """Generate receipt using stored transaction data."""
        if not self.last_transaction_id:
            return

        self._generate_receipt(
            transaction_id=self.last_transaction_id,
            payment_data=self.last_payment_data,
            cart_items=self.last_cart_items,
            cashier_name=self.last_cashier_name
        )

        # Clear cart after successful receipt generation
        if self.view:
            self.view.clear_cart()



    def _generate_receipt(self, transaction_id: int, payment_data: dict, cart_items: list,
                          cashier_name: str = "CASHIER"):
        """
        Creates clean, thermal-printer friendly TXT receipt
        Best for 80mm printers (~42 characters wide)
        """
        now = datetime.now()
        WIDTH = 42

        def center(t):
            return f"{t:^ {WIDTH}}"

        def lr(left, right):
            gap = WIDTH - len(str(left)) - len(str(right))
            return str(left) + " " * max(0, gap) + str(right)

        def line(c='-'):
            return c * WIDTH

        def price(v):
            return f"₱{float(v):,.2f}"

        receipt_lines = [
            center("** SyPoint POS **"),
            center("Your Friendly Store - Butuan"),
            center("Contact: 0917-XXX-XXXX"),
            line(),
            lr("Transaction #:", f"TXN-{transaction_id:06d}"),
            lr("Date:", now.strftime("%b %d, %Y")),
            lr("Time:", now.strftime("%I:%M %p")),
            lr("Cashier:", cashier_name.upper()),
            line(),
            "ITEM                  QTY     AMOUNT",
            line("-"),
        ]

        for item in cart_items:
            name = item['product_name'][:22].ljust(22)
            qty = f"{item['qty']:>3}"
            amt = price(item['subtotal'])
            receipt_lines.append(f"{name} {qty}   {amt:>9}")

        receipt_lines.extend([
            line(),
            lr("Subtotal:", price(payment_data['subtotal'])),
            lr("Tax (12%):", price(payment_data['tax'])),
        ])

        if payment_data.get('discount', 0) > 0:
            disc_type = payment_data.get('discount_type', 'Discount')
            receipt_lines.append(lr(f"{disc_type}:", f"-{price(payment_data['discount'])}"))

        receipt_lines.extend([
            line("="),
            lr("TOTAL:", price(payment_data['total'])),
            "",
            lr("Payment Method:", payment_data['method'].upper()),
            lr("Amount Tendered:", price(payment_data['tendered'])),
            lr("Change:", price(payment_data['change'])),
            line(),
            center("Thank You for Shopping!"),
            center("Come Again Soon ♥"),
            "",
            "\f"  # Form feed / paper cut command for most thermal printers
        ])

        # Save file
        folder = "receipts"
        os.makedirs(folder, exist_ok=True)

        filename = f"receipt_TXN-{transaction_id:06d}_{now.strftime('%Y%m%d_%H%M')}.txt"
        filepath = os.path.join(folder, filename)

        try:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write("\n".join(receipt_lines))

            return True, filepath
        except Exception as e:
            print("Receipt save failed:", str(e))
            return False, str(e)
    def navigate_to_dashboard(self):
        self.view.close()
        from Controller.Cashier.CashierDashboardController import CashierDashboardController
        self.dashboard_controller = CashierDashboardController(self.current_user)
        self.dashboard_controller.open_dashboard()
