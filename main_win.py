from PyQt6.QtWidgets import QMainWindow, QMessageBox, QButtonGroup
from PyQt6.QtGui import QStandardItemModel, QStandardItem
from PyQt6.QtCore import QDate

from db import BookingDAO

from main_window import Ui_MainWindow


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.dao = BookingDAO()

        # --- услуги ---
        self.services = {
            self.ui.radioBreakfast: ("Завтрак", 10),
            self.ui.radioSpa: ("SPA", 30),
            self.ui.radioParking: ("Парковка", 5),
            self.ui.radioTransfer: ("Трансфер", 20),
        }

        # --- группа радио ---
        self.group = QButtonGroup(self)
        self.group.setExclusive(False)
        for rb in self.services:
            rb.setAutoExclusive(False)
            self.group.addButton(rb)

        # --- даты по умолчанию ---
        self.ui.dateCheckIn.setDate(QDate.currentDate())
        self.ui.dateCheckOut.setDate(QDate.currentDate().addDays(1))

        # --- модель таблицы ---
        self.model = QStandardItemModel()
        self.ui.tableViewBookings.setModel(self.model)

        # --- кнопка ---
        self.ui.btnSubmit.clicked.connect(self.create_booking)

        self.load_table()

    # ================= СОЗДАНИЕ ЗАКАЗА =================
    def create_booking(self):
        selected_buttons = [rb for rb in self.services if rb.isChecked()]
        if not selected_buttons:
            QMessageBox.warning(self, "Ошибка", "Выберите хотя бы одну допуслугу")
            return

        chosen_services = [self.services[rb] for rb in selected_buttons]
        service_name = ", ".join(name for name, _ in chosen_services)
        price = sum(cost for _, cost in chosen_services)

        date_in = self.ui.dateCheckIn.date().toPyDate()
        date_out = self.ui.dateCheckOut.date().toPyDate()

        days = (date_out - date_in).days
        if days <= 0:
            QMessageBox.warning(self, "Ошибка", "Неверные даты")
            return

        total = price * days

        data = {
            "last_name": self.ui.editLastName.text(),
            "first_name": self.ui.editFirstName.text(),
            "email": self.ui.editEmail.text(),
            "service": service_name,
            "price": price,
            "check_in": date_in,
            "check_out": date_out,
            "days": days,
            "total": total
        }

        # --- запись в БД ---
        self.dao.add_booking(data)

        # --- вывод ---
        QMessageBox.information(
            self,
            "Заказ оформлен",
            f"""
        ФИО: {data['last_name']} {data['first_name']}
        Услуга: {service_name}
        Дней: {days}
        Сумма: {total}€
        """
        )

        self.load_table()

    # ================= ЗАГРУЗКА ТАБЛИЦЫ =================
    def load_table(self):
        rows = self.dao.get_all()

        headers = [
            "Фамилия", "Имя", "Email",
            "Услуга", "Дни", "Сумма",
            "Заезд", "Выезд", "Создано"
        ]

        self.model.clear()
        self.model.setHorizontalHeaderLabels(headers)

        for row in rows:
            items = [
                QStandardItem(str(row["last_name"])),
                QStandardItem(str(row["first_name"])),
                QStandardItem(str(row["email"])),
                QStandardItem(str(row["service"])),
                QStandardItem(str(row["days"])),
                QStandardItem(str(row["total"])),
                QStandardItem(str(row["check_in"])),
                QStandardItem(str(row["check_out"])),
                QStandardItem(str(row["created_at"]))
            ]
            self.model.appendRow(items)