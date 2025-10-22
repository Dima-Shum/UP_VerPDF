from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QFormLayout, QLineEdit,
                             QDialogButtonBox, QMessageBox)
from PyQt5 import QtWidgets


class CoursesGUI:
    def __init__(self, main_window, api_client):
        self.main_window = main_window
        self.ui = main_window.ui
        self.api_client = api_client

    def load_curs_statistics(self):
        try:
            stats = self.api_client.get_curs_statistics()

            # Общее количество курсов
            self.ui.TotalCursStat.setText(f"Всего курсов: {stats['total_curs']}")

            # Самый популярный курс
            most_popular = stats['most_popular_curs']
            if most_popular and most_popular['curs_name']:
                self.ui.MostBigCursStat.setText(
                    f"Самый популярный:\n{most_popular['curs_name']}\n"
                    f"Студентов: {most_popular['student_count'] or 0}"
                )
            else:
                self.ui.MostBigCursStat.setText("Самый популярный:\nНет данных")

            # Самый непопулярный курс
            least_popular = stats['least_popular_curs']
            if least_popular and least_popular['curs_name']:
                self.ui.MostLowCursStat.setText(
                    f"Самый непопулярный:\n{least_popular['curs_name']}\n"
                    f"Студентов: {least_popular['student_count'] or 0}"
                )
            else:
                self.ui.MostLowCursStat.setText("Самый непопулярный:\nНет данных")

        except Exception as e:
            print(f"Ошибка загрузки статистики курсов: {e}")

    def load_curses_table(self):
        try:
            curses = self.api_client.get_curses()
            self.ui.CursTable.setRowCount(0)
            self.ui.CursTable.setRowCount(len(curses))

            for row_idx, curs in enumerate(curses):
                self.ui.CursTable.setItem(row_idx, 0, QtWidgets.QTableWidgetItem(str(curs.get('id', ''))))
                self.ui.CursTable.setItem(row_idx, 1, QtWidgets.QTableWidgetItem(curs.get('curs_name', '')))

        except Exception as e:
            QMessageBox.critical(self.main_window, "Ошибка", f"Не удалось загрузить курсы: {str(e)}")

    def show_add_curs_dialog(self):
        dialog = QDialog(self.main_window)
        dialog.setWindowTitle("Добавить курс")
        dialog.setFixedSize(300, 150)

        layout = QVBoxLayout()
        form_layout = QFormLayout()

        curs_edit = QLineEdit()
        form_layout.addRow("Название курса:", curs_edit)

        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(lambda: self.add_curs(dialog, curs_edit.text()))
        button_box.rejected.connect(dialog.reject)

        layout.addLayout(form_layout)
        layout.addWidget(button_box)
        dialog.setLayout(layout)
        dialog.exec_()

    def add_curs(self, dialog, curs_name):
        if not curs_name:
            QMessageBox.warning(dialog, "Ошибка", "Введите название курса.")
            return

        try:
            curs_data = {"curs_name": curs_name}
            result = self.api_client.create_curs(curs_data)
            QMessageBox.information(dialog, "Успех", "Курс успешно добавлен")
            dialog.accept()
            self.load_curses_table()
        except Exception as e:
            QMessageBox.critical(dialog, "Ошибка", f"Не удалось добавить курс: {str(e)}")

    def delete_curs(self):
        selected_row = self.ui.CursTable.currentRow()
        if selected_row == -1:
            QMessageBox.warning(self.main_window, "Ошибка", "Выберите курс для удаления")
            return

        curs_id = int(self.ui.CursTable.item(selected_row, 0).text())
        curs_name = self.ui.CursTable.item(selected_row, 1).text()

        reply = QMessageBox.question(
            self.main_window, 'Подтверждение',
            f'Вы уверены, что хотите удалить курс "{curs_name}"?',
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            try:
                self.api_client.delete_curs(curs_id)
                self.load_curses_table()
                QMessageBox.information(self.main_window, "Успех", "Курс успешно удален")
            except Exception as e:
                QMessageBox.critical(self.main_window, "Ошибка", f"Не удалось удалить курс: {str(e)}")

    def search_curs(self):
        search_text = self.ui.FindCursLine.text().strip()

        if not search_text:
            self.load_curses_table()
            return

        try:
            curses = self.api_client.get_curses()
            filtered_curses = [c for c in curses if search_text.lower() in c.get('curs_name', '').lower()]

            self.ui.CursTable.setRowCount(0)
            self.ui.CursTable.setRowCount(len(filtered_curses))

            for row_idx, curs in enumerate(filtered_curses):
                self.ui.CursTable.setItem(row_idx, 0, QtWidgets.QTableWidgetItem(str(curs.get('id', ''))))
                self.ui.CursTable.setItem(row_idx, 1, QtWidgets.QTableWidgetItem(curs.get('curs_name', '')))

        except Exception as e:
            QMessageBox.critical(self.main_window, "Ошибка", f"Ошибка при поиске курсов: {str(e)}")