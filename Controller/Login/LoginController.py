from View.LoginGUI.Login import LoginView, LoginErrorPopup, LoginSuccessPopup
from Model.Authentication.LoginModel import LoginModel


class LoginController:
    """
    Controller for Login. Handles getting user input and directing users after
    successful login.
    """

    def __init__(self, model: LoginModel, view: LoginView):
        self.model = model
        self.view = view
        self.view.loginButton.clicked.connect(self.handle_login)

        self.popup = None
        self.current_user = None
        self.dashboard_controller = None

    def handle_login(self):
        username = self.view.usernameInput.text().strip()
        password = self.view.passwordInput.text().strip()

        # Check for empty fields
        if not username or not password:
            self.popup = LoginErrorPopup("empty", self.view)
            self.popup.show()
            self.popup.closeButton.clicked.connect(self.clear_fields)
            return

        # Validate user
        user = self.model.validateUser(username, password)

        if not user:
            self.popup = LoginErrorPopup("invalid", self.view)
            self.popup.show()
            self.popup.closeButton.clicked.connect(self.clear_fields)
            return

        # Successful login
        self.popup = LoginSuccessPopup(user['first_name'], user['role'], self.view)
        self.popup.show()
        self.popup.continueButton.clicked.connect(self.continue_after_login)

        # Store user info
        self.current_user = user

    def clear_fields(self):
        """Closes popup and clears login input fields"""
        if self.popup:
            self.popup.close()
        self.view.usernameInput.setText("")
        self.view.passwordInput.setText("")
        self.view.usernameInput.setFocus()

    def continue_after_login(self):
        """Closes login and opens appropriate dashboard based on role"""
        if self.popup:
            self.popup.close()
        self.view.close()

        role = self.current_user['role']

        if role == "cashier":
            self.open_cashier_dashboard()
        elif role == "admin":
            self.open_admin_dashboard()

    # ======================================================
    # REDIRECTION METHODS: Directs to the GUI for each role
    # ======================================================

    def open_cashier_dashboard(self):
        from Controller.Cashier.CashierDashboardController import CashierDashboardController
        self.dashboard_controller = CashierDashboardController(self.current_user)
        self.dashboard_controller.open_dashboard()

    def open_admin_dashboard(self):
        # To be implemented
        # from Controller.Admin.AdminDashboardController import AdminDashboardController
        # self.dashboard_controller = AdminDashboardController(self.current_user)
        # self.dashboard_controller.open_dashboard()
        pass