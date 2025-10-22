from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QFormLayout, QLineEdit,
                             QDialogButtonBox, QMessageBox)
from PyQt5 import QtWidgets


class GroupsGUI:
    def __init__(self, main_window, api_client):
        self.main_window = main_window
        self.ui = main_window.ui
        self.api_client = api_client

    def load_group_statistics(self):
        try:
            stats = self.api_client.get_group_statistics()

            # Общее количество групп
            self.ui.TotalGroupStat.setText(f"Всего групп: {stats['total_groups']}")

            # Самая популярная группа
            most_popular = stats['most_popular_group']
            if most_popular and most_popular['group_name']:
                self.ui.MostBigGroupStat.setText(
                    f"Самая популярная:\n{most_popular['group_name']}\n"
                    f"Студентов: {most_popular['student_count'] or 0}"
                )
            else:
                self.ui.MostBigGroupStat.setText("Самая популярная:\nНет данных")

            # Самая непопулярная группа
            least_popular = stats['least_popular_group']
            if least_popular and least_popular['group_name']:
                self.ui.MostLowGroupStat.setText(
                    f"Самая непопулярная:\n{least_popular['group_name']}\n"
                    f"Студентов: {least_popular['student_count'] or 0}"
                )
            else:
                self.ui.MostLowGroupStat.setText("Самая непопулярная:\nНет данных")

        except Exception as e:
            print(f"Ошибка загрузки статистики групп: {e}")

    def load_groups_table(self):
        try:
            groups = self.api_client.get_groups()
            self.ui.GroupTable.setRowCount(0)
            self.ui.GroupTable.setRowCount(len(groups))

            for row_idx, group in enumerate(groups):
                self.ui.GroupTable.setItem(row_idx, 0, QtWidgets.QTableWidgetItem(str(group.get('id', ''))))
                self.ui.GroupTable.setItem(row_idx, 1, QtWidgets.QTableWidgetItem(group.get('group_name', '')))

        except Exception as e:
            QMessageBox.critical(self.main_window, "Ошибка", f"Не удалось загрузить группы: {str(e)}")

    def show_add_group_dialog(self):
        dialog = QDialog(self.main_window)
        dialog.setWindowTitle("Добавить группу")
        dialog.setFixedSize(300, 150)

        layout = QVBoxLayout()
        form_layout = QFormLayout()

        group_edit = QLineEdit()
        form_layout.addRow("Название группы:", group_edit)

        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(lambda: self.add_group(dialog, group_edit.text()))
        button_box.rejected.connect(dialog.reject)

        layout.addLayout(form_layout)
        layout.addWidget(button_box)
        dialog.setLayout(layout)
        dialog.exec_()

    def add_group(self, dialog, group_name):
        if not group_name:
            QMessageBox.warning(dialog, "Ошибка", "Введите название группы.")
            return

        try:
            group_data = {"group_name": group_name}
            result = self.api_client.create_group(group_data)
            QMessageBox.information(dialog, "Успех", "Группа успешно добавлена")
            dialog.accept()
            self.load_groups_table()
            self.main_window.students_gui.load_groups_into_combo(self.ui.FiltrByGroup)
        except Exception as e:
            QMessageBox.critical(dialog, "Ошибка", f"Не удалось добавить группу: {str(e)}")

    def show_edit_group_dialog(self):
        selected_row = self.ui.GroupTable.currentRow()
        if selected_row == -1:
            QMessageBox.warning(self.main_window, "Ошибка", "Выберите группу для редактирования")
            return

        group_id = int(self.ui.GroupTable.item(selected_row, 0).text())
        group_name = self.ui.GroupTable.item(selected_row, 1).text()

        dialog = QDialog(self.main_window)
        dialog.setWindowTitle("Редактировать группу")
        dialog.setFixedSize(300, 150)

        layout = QVBoxLayout()
        form_layout = QFormLayout()

        group_edit = QLineEdit()
        group_edit.setText(group_name)
        form_layout.addRow("Название группы:", group_edit)

        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(lambda: self.update_group(dialog, group_id, group_edit.text()))
        button_box.rejected.connect(dialog.reject)

        layout.addLayout(form_layout)
        layout.addWidget(button_box)
        dialog.setLayout(layout)
        dialog.exec_()

    def update_group(self, dialog, group_id, group_name):
        if not group_name:
            QMessageBox.warning(dialog, "Ошибка", "Введите название группы.")
            return

        try:
            group_data = {"group_name": group_name}
            result = self.api_client.update_group(group_id, group_data)
            QMessageBox.information(dialog, "Успех", "Группа успешно обновлена")
            dialog.accept()
            self.load_groups_table()
            self.main_window.students_gui.load_groups_into_combo(self.ui.FiltrByGroup)
        except Exception as e:
            QMessageBox.critical(dialog, "Ошибка", f"Не удалось обновить группу: {str(e)}")

    def delete_group(self):
        selected_row = self.ui.GroupTable.currentRow()
        if selected_row == -1:
            QMessageBox.warning(self.main_window, "Ошибка", "Выберите группу для удаления")
            return

        group_id = int(self.ui.GroupTable.item(selected_row, 0).text())
        group_name = self.ui.GroupTable.item(selected_row, 1).text()

        reply = QMessageBox.question(
            self.main_window, 'Подтверждение',
            f'Вы уверены, что хотите удалить группу "{group_name}"?',
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            try:
                self.api_client.delete_group(group_id)
                self.load_groups_table()
                self.main_window.students_gui.load_groups_into_combo(self.ui.FiltrByGroup)
                QMessageBox.information(self.main_window, "Успех", "Группа успешно удалена")
            except Exception as e:
                QMessageBox.critical(self.main_window, "Ошибка", f"Не удалось удалить группу: {str(e)}")

    def search_group(self):
        search_text = self.ui.FindGroupLine.text().strip()

        if not search_text:
            self.load_groups_table()
            return

        try:
            groups = self.api_client.get_groups()
            filtered_groups = [g for g in groups if search_text.lower() in g.get('group_name', '').lower()]

            self.ui.GroupTable.setRowCount(0)
            self.ui.GroupTable.setRowCount(len(filtered_groups))

            for row_idx, group in enumerate(filtered_groups):
                self.ui.GroupTable.setItem(row_idx, 0, QtWidgets.QTableWidgetItem(str(group.get('id', ''))))
                self.ui.GroupTable.setItem(row_idx, 1, QtWidgets.QTableWidgetItem(group.get('group_name', '')))

        except Exception as e:
            QMessageBox.critical(self.main_window, "Ошибка", f"Ошибка при поиске групп: {str(e)}")