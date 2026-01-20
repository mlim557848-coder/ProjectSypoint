from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame, QTableWidget, QTableWidgetItem, QHeaderView)
from PyQt6.QtGui import QFont, QPixmap


class CashierDashboard(QWidget):
    def __init__(self, current_user: dict = None):
        super().__init__()
        self.current_user = current_user or {}
        self.showMaximized()
        self.setWindowTitle("SyPoint POS - Cashier Dashboard")
        self.setStyleSheet("background-color: #f5f0e8;")

        mainLayout = QHBoxLayout(self)
        mainLayout.setContentsMargins(0, 0, 0, 0)
        mainLayout.setSpacing(0)

        # ===== UNIFIED SIDEBAR (170px width, Dashboard-style logo & spacing) =====
        sidebar = QFrame()
        sidebar.setFixedWidth(170)
        sidebar.setStyleSheet("background-color: #0d3b2b;")
        sidebarLayout = QVBoxLayout(sidebar)
        sidebarLayout.setContentsMargins(15, 25, 15, 25)
        sidebarLayout.setSpacing(20)
        sidebarLayout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Logo in white rounded container (Dashboard style)
        logoContainer = QFrame()
        logoContainer.setFixedSize(140, 100)
        logoContainer.setStyleSheet("background-color: white; border-radius: 15px;")
        logoLayout = QVBoxLayout(logoContainer)
        logoLayout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        logoLabel = QLabel()
        pixmap = QPixmap("../ImageResources/SyPointLogo.png")  # Adjust path as needed
        if not pixmap.isNull():
            scaled = pixmap.scaled(110, 70, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            logoLabel.setPixmap(scaled)
        else:
            logoLabel.setText("SyPoint")
            logoLabel.setFont(QFont("Arial", 14, QFont.Weight.Bold))
            logoLabel.setStyleSheet("color: #f4d03f;")
        logoLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logoLayout.addWidget(logoLabel)

        sidebarLayout.addWidget(logoContainer, alignment=Qt.AlignmentFlag.AlignCenter)
        sidebarLayout.addSpacing(30)

        # User Info
        userIcon = QLabel("👤")
        userIcon.setFont(QFont("Arial", 28))
        userIcon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        userIcon.setStyleSheet("color: white;")
        sidebarLayout.addWidget(userIcon)

        full_name = f"{self.current_user.get('first_name', 'CASHIER')} {self.current_user.get('last_name', '')}".strip().upper()
        if not full_name.strip():
            full_name = "CASHIER"
        userLabel = QLabel(full_name)
        userLabel.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        userLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        userLabel.setStyleSheet("color: white;")
        sidebarLayout.addWidget(userLabel)

        sidebarLayout.addSpacing(40)

        # Navigation Buttons (clean, spaced, Dashboard-style)
        self.dashboardButton = self.create_sidebar_button("🏠 Dashboard", active=True)
        self.transactionButton = self.create_sidebar_button("💳 Transaction", active=False)
        self.logoutButton = self.create_sidebar_button("🚪 Logout", active=False)

        sidebarLayout.addWidget(self.dashboardButton)
        sidebarLayout.addWidget(self.transactionButton)
        sidebarLayout.addWidget(self.logoutButton)
        sidebarLayout.addStretch()

        # ===== CONTENT AREA =====
        contentArea = QWidget()
        contentLayout = QVBoxLayout(contentArea)
        contentLayout.setContentsMargins(40, 40, 40, 40)
        contentLayout.setSpacing(30)

        # KPI Cards
        kpiLayout = QHBoxLayout()
        kpiLayout.setSpacing(25)
        self.salesCard = self.create_kpi_card("Today's Sales", "PHP 0.00")
        self.itemsCard = self.create_kpi_card("Items Sold Today", "0")
        kpiLayout.addWidget(self.salesCard)
        kpiLayout.addWidget(self.itemsCard)
        contentLayout.addLayout(kpiLayout)

        # Transactions Table
        transactionsLabel = QLabel("Today's Transactions")
        transactionsLabel.setFont(QFont("Arial", 22, QFont.Weight.Bold))
        transactionsLabel.setStyleSheet("color: #1a1a1a;")
        contentLayout.addWidget(transactionsLabel)

        self.transactionsTable = QTableWidget()
        self.transactionsTable.setColumnCount(6)
        self.transactionsTable.setHorizontalHeaderLabels(["Transaction ID", "Time", "Items", "Total", "Payment", "Cashier"])
        self.transactionsTable.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.transactionsTable.verticalHeader().setVisible(False)
        self.transactionsTable.setStyleSheet("""
            QTableWidget { background-color: white; border-radius: 10px; gridline-color: #e0e0e0; }
            QHeaderView::section { background-color: #0d3b2b; color: white; font-weight: bold; padding: 12px; }
        """)
        self.show_empty_state()
        contentLayout.addWidget(self.transactionsTable)

        # Assemble
        mainLayout.addWidget(sidebar)
        mainLayout.addWidget(contentArea)

    def create_sidebar_button(self, text: str, active: bool = False):
        btn = QPushButton(text)
        btn.setFont(QFont("Arial", 11))
        btn.setFixedHeight(45)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        if active:
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #f4d03f; color: #1a1a1a; font-weight: bold;
                    border-radius: 8px; text-align: left; padding-left: 20px;
                }
                QPushButton:hover { background-color: #f5e05d; }
            """)
        else:
            btn.setStyleSheet("""
                QPushButton {
                    background-color: transparent; color: white;
                    border-radius: 8px; text-align: left; padding-left: 20px;
                }
                QPushButton:hover { background-color: #1a5040; }
            """)
        return btn

    def create_kpi_card(self, title: str, value: str):
        card = QFrame()
        card.setFixedHeight(160)
        card.setStyleSheet("background-color: #0d3b2b; border-radius: 15px;")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(25, 20, 25, 20)

        titleLbl = QLabel(title)
        titleLbl.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        titleLbl.setStyleSheet("color: white;")
        layout.addWidget(titleLbl)

        valueLbl = QLabel(value)
        valueLbl.setObjectName("valueLabel")
        valueLbl.setFont(QFont("Arial", 32, QFont.Weight.Bold))
        valueLbl.setStyleSheet("color: #4caf50;")
        valueLbl.setAlignment(Qt.AlignmentFlag.AlignRight)
        layout.addWidget(valueLbl)
        layout.addStretch()
        return card

    def show_empty_state(self):
        self.transactionsTable.setRowCount(1)
        item = QTableWidgetItem("No transactions today")
        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        item.setFlags(Qt.ItemFlag.ItemIsEnabled)
        self.transactionsTable.setItem(0, 0, item)
        self.transactionsTable.setSpan(0, 0, 1, 6)

    # Public update methods
    def update_kpi_sales(self, value: str):
        lbl = self.salesCard.findChild(QLabel, "valueLabel")
        if lbl: lbl.setText(value)

    def update_kpi_items(self, value: str):
        lbl = self.itemsCard.findChild(QLabel, "valueLabel")
        if lbl: lbl.setText(value)

    def update_transactions_table(self, data: list):
        if not data:
            self.show_empty_state()
            return
        self.transactionsTable.clearSpans()
        self.transactionsTable.setRowCount(len(data))
        for r, row in enumerate(data):
            for c, val in enumerate(row):
                item = QTableWidgetItem(str(val))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.transactionsTable.setItem(r, c, item)
