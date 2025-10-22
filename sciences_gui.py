from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QFormLayout, QLineEdit,
                             QDialogButtonBox, QMessageBox)
from PyQt5 import QtWidgets


class SciencesGUI:
    def __init__(self, main_window, api_client):
        self.main_window = main_window
        self.ui = main_window.ui
        self.api_client = api_client

    def load_science_statistics(self):
        try:
            stats = self.api_client.get_science_statistics()

            # Общее количество направлений
            self.ui.TotalScienceStat.setText(f"Всего направлений: {stats['total_science']}")

            # Самое популярное направление
            most_popular = stats['most_popular_science']
            if most_popular and most_popular['science_name']:
                self.ui.MostBigScienceStat.setText(
                    f"Самое популярное:\n{most_popular['science_name']}\n"
                    f"Студентов: {most_popular['student_count'] or 0}"
                )
            else:
                self.ui.MostBigScienceStat.setText("Самое популярное:\nНет данных")

            # Самое непопулярное направление
            least_popular = stats['least_popular_science']
            if least_popular and least_popular['science_name']:
                self.ui.MostLowScienceStat.setText(
                    f"Самое непопулярное:\n{least_popular['science_name']}\n"
                    f"Студентов: {least_popular['student_count'] or 0}"
                )
            else:
                self.ui.MostLowScienceStat.setText("Самое непопулярное:\nНет данных")

        except Exception as e:
            print(f"Ошибка загрузки статистики направлений: {e}")

    def load_sciences_table(self):
        try:
            sciences = self.api_client.get_sciences()
            self.ui.ScienceTable.setRowCount(0)
            self.ui.ScienceTable.setRowCount(len(sciences))

            for row_idx, science in enumerate(sciences):
                self.ui.ScienceTable.setItem(row_idx, 0, QtWidgets.QTableWidgetItem(str(science.get('id', ''))))
                self.ui.ScienceTable.setItem(row_idx, 1, QtWidgets.QTableWidgetItem(science.get('science_name', '')))

        except Exception as e:
            QMessageBox.critical(self.main_window, "Ошибка", f"Не удалось загрузить научные направления: {str(e)}")

    def show_add_science_dialog(self):
        dialog = QDialog(self.main_window)
        dialog.setWindowTitle("Добавить научное направление")
        dialog.setFixedSize(300, 150)

        layout = QVBoxLayout()
        form_layout = QFormLayout()

        science_edit = QLineEdit()
        form_layout.addRow("Название направления:", science_edit)

        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(lambda: self.add_science(dialog, science_edit.text()))
        button_box.rejected.connect(dialog.reject)

        layout.addLayout(form_layout)
        layout.addWidget(button_box)
        dialog.setLayout(layout)
        dialog.exec_()

    def add_science(self, dialog, science_name):
        if not science_name:
            QMessageBox.warning(dialog, "Ошибка", "Введите название направления.")
            return

        try:
            science_data = {"science_name": science_name}
            result = self.api_client.create_science(science_data)
            QMessageBox.information(dialog, "Успех", "Научное направление успешно добавлено")
            dialog.accept()
            self.load_sciences_table()
            # Обновляем комбобокс в StudentsGUI
            self.main_window.students_gui.load_sciences_into_combo(self.ui.FiltrByScience)
        except Exception as e:
            QMessageBox.critical(dialog, "Ошибка", f"Не удалось добавить направление: {str(e)}")

    def show_edit_science_dialog(self):
        selected_row = self.ui.ScienceTable.currentRow()
        if selected_row == -1:
            QMessageBox.warning(self.main_window, "Ошибка", "Выберите направление для редактирования")
            return

        science_id = int(self.ui.ScienceTable.item(selected_row, 0).text())
        science_name = self.ui.ScienceTable.item(selected_row, 1).text()

        dialog = QDialog(self.main_window)
        dialog.setWindowTitle("Редактировать научное направление")
        dialog.setFixedSize(300, 150)

        layout = QVBoxLayout()
        form_layout = QFormLayout()

        science_edit = QLineEdit()
        science_edit.setText(science_name)
        form_layout.addRow("Название направления:", science_edit)

        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(lambda: self.update_science(dialog, science_id, science_edit.text()))
        button_box.rejected.connect(dialog.reject)

        layout.addLayout(form_layout)
        layout.addWidget(button_box)
        dialog.setLayout(layout)
        dialog.exec_()

    def update_science(self, dialog, science_id, science_name):
        if not science_name:
            QMessageBox.warning(dialog, "Ошибка", "Введите название направления.")
            return

        try:
            science_data = {"science_name": science_name}
            result = self.api_client.update_science(science_id, science_data)
            QMessageBox.information(dialog, "Успех", "Научное направление успешно обновлено")
            dialog.accept()
            self.load_sciences_table()
            self.main_window.students_gui.load_sciences_into_combo(self.ui.FiltrByScience)
        except Exception as e:
            QMessageBox.critical(dialog, "Ошибка", f"Не удалось обновить направление: {str(e)}")

    def delete_science(self):
        selected_row = self.ui.ScienceTable.currentRow()
        if selected_row == -1:
            QMessageBox.warning(self.main_window, "Ошибка", "Выберите направление для удаления")
            return

        science_id = int(self.ui.ScienceTable.item(selected_row, 0).text())
        science_name = self.ui.ScienceTable.item(selected_row, 1).text()

        reply = QMessageBox.question(
            self.main_window, 'Подтверждение',
            f'Вы уверены, что хотите удалить направление "{science_name}"?',
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            try:
                self.api_client.delete_science(science_id)
                self.load_sciences_table()
                self.main_window.students_gui.load_sciences_into_combo(self.ui.FiltrByScience)
                QMessageBox.information(self.main_window, "Успех", "Направление успешно удалено")
            except Exception as e:
                QMessageBox.critical(self.main_window, "Ошибка", f"Не удалось удалить направление: {str(e)}")

    def search_science(self):
        search_text = self.ui.FindScienceLine.text().strip()

        if not search_text:
            self.load_sciences_table()
            return

        try:
            sciences = self.api_client.get_sciences()
            filtered_sciences = [s for s in sciences if search_text.lower() in s.get('science_name', '').lower()]

            self.ui.ScienceTable.setRowCount(0)
            self.ui.ScienceTable.setRowCount(len(filtered_sciences))

            for row_idx, science in enumerate(filtered_sciences):
                self.ui.ScienceTable.setItem(row_idx, 0, QtWidgets.QTableWidgetItem(str(science.get('id', ''))))
                self.ui.ScienceTable.setItem(row_idx, 1, QtWidgets.QTableWidgetItem(science.get('science_name', '')))

        except Exception as e:
            QMessageBox.critical(self.main_window, "Ошибка", f"Ошибка при поиске направлений: {str(e)}")