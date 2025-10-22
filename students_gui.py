from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QFormLayout, QLineEdit,
                             QSpinBox, QComboBox, QDialogButtonBox, QMessageBox)
from PyQt5 import QtWidgets
from typing import Optional
from App import Ui_MonitoringSystem

class StudentsGUI:
    def __init__(self, main_window, api_client):
        self.main_window = main_window
        self.ui = main_window.ui
        self.api_client = api_client

    def load_students(self, group_id: Optional[int] = None, science_id: Optional[int] = None):
        try:
            students = self.api_client.get_students(group_id, science_id)

            self.ui.TableStudent.setRowCount(0)
            self.ui.TableStudent.setRowCount(len(students))

            for row_idx, student in enumerate(students):
                self.ui.TableStudent.setItem(row_idx, 0, QtWidgets.QTableWidgetItem(str(student.get('id', ''))))
                self.ui.TableStudent.setItem(row_idx, 1, QtWidgets.QTableWidgetItem(student.get('fio', '')))
                self.ui.TableStudent.setItem(row_idx, 2, QtWidgets.QTableWidgetItem(student.get('group_name', '')))
                self.ui.TableStudent.setItem(row_idx, 3, QtWidgets.QTableWidgetItem(
                    str(student.get('curs_name', ''))))
                self.ui.TableStudent.setItem(row_idx, 4, QtWidgets.QTableWidgetItem(student.get('science_name', '')))

        except Exception as e:
            QMessageBox.critical(self.main_window, "Ошибка", f"Не удалось загрузить данные: {str(e)}")

    def load_statistics(self):
        try:
            stats = self.api_client.get_statistics()
            self.ui.TotalStudentStat.setStyleSheet("color: white;")
            self.ui.TotalStudentStat.setText(f"Всего студентов: {stats['total_students']}")
        except Exception as e:
            print(f"Ошибка загрузки статистики: {e}")

    def show_student_dialog(self, student_data=None):
        dialog = QDialog(self.main_window)
        dialog.setStyleSheet("""
            QDialog {
                background-color: white;
            }
            QLabel {
                color: #2d3844;
                font-weight: bold;
            }
            QLineEdit, QComboBox, QSpinBox {
                background-color: white;
                color: #2d3844;
                border: 2px solid #6a5acd;
                border-radius: 5px;
                padding: 8px;
                font-size: 14px;
            }
            QComboBox::drop-down {
                border: none;
                background-color: #6a5acd;
            }
            QComboBox::down-arrow {
                color: white;
            }
            QSpinBox::up-button, QSpinBox::down-button {
                background-color: #6a5acd;
                border: none;
                border-radius: 2px;
            }
            QSpinBox::up-arrow, QSpinBox::down-arrow {
                color: white;
            }
            QPushButton {
                background-color: #6a5acd;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px 15px;
                font-weight: bold;
                font-size: 14px;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #5a4abc;
            }
            QPushButton:pressed {
                background-color: #4a3aac;
            }
            QPushButton:disabled {
                background-color: #cccccc;
                color: #666666;
            }
        """)

        if student_data:
            dialog.setWindowTitle("Редактировать студента")
            is_edit = True
        else:
            dialog.setWindowTitle("Добавить нового студента")
            is_edit = False

        dialog.setFixedSize(400, 300)

        layout = QVBoxLayout()
        form_layout = QFormLayout()

        FIO_edit = QLineEdit()
        Group_edit = QComboBox()
        Curs_edit = QSpinBox()
        Curs_edit.setRange(1, 4)
        Science_edit = QComboBox()

        if is_edit:
            FIO_edit.setText(student_data.get('fio', ''))
            curs_text = student_data.get('curs_name', '1').replace(' курс', '').strip()
            if curs_text.isdigit():
                Curs_edit.setValue(int(curs_text))
            else:
                Curs_edit.setValue(1)

        self.load_groups_into_combo(Group_edit)
        self.load_sciences_into_combo(Science_edit)

        if is_edit:
            self.set_combo_current_text(Group_edit, student_data.get('group_name', ''))
            self.set_combo_current_text(Science_edit, student_data.get('science_name', ''))

        form_layout.addRow("ФИО студента:", FIO_edit)
        form_layout.addRow("Группа:", Group_edit)
        form_layout.addRow("Курс:", Curs_edit)
        form_layout.addRow("Научное направление:", Science_edit)

        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)

        if is_edit:
            button_box.accepted.connect(lambda: self.update_student(
                dialog, student_data['id'], FIO_edit.text(), Group_edit.currentData(),
                Curs_edit.value(), Science_edit.currentData()
            ))
        else:
            button_box.accepted.connect(lambda: self.add_student(
                dialog, FIO_edit.text(), Group_edit.currentData(),
                Curs_edit.value(), Science_edit.currentData()
            ))

        button_box.rejected.connect(dialog.reject)

        layout.addLayout(form_layout)
        layout.addWidget(button_box)
        dialog.setLayout(layout)

        dialog.exec_()

    def show_add_student_dialog(self):
        self.show_student_dialog()

    def show_edit_student_dialog(self):
        selected_row = self.ui.TableStudent.currentRow()
        if selected_row == -1:
            QMessageBox.warning(self.main_window, "Ошибка", "Выберите студента для редактирования")
            return

        student_data = {
            'id': int(self.ui.TableStudent.item(selected_row, 0).text()),
            'fio': self.ui.TableStudent.item(selected_row, 1).text(),
            'group_name': self.ui.TableStudent.item(selected_row, 2).text(),
            'curs_name': self.ui.TableStudent.item(selected_row, 3).text(),
            'science_name': self.ui.TableStudent.item(selected_row, 4).text()
        }

        self.show_student_dialog(student_data)

    def add_student(self, dialog, FIO, group_id, curs_id, science_id):
        if not FIO:
            QMessageBox.warning(dialog, "Ошибка", "Введите ФИО студента.")
            return

        try:
            student_data = {
                "FIO": FIO,
                "Group_id": group_id,
                "Curs_id": curs_id,
                "Science_id": science_id
            }

            result = self.api_client.create_student(student_data)
            QMessageBox.information(dialog, "Успех", "Студент успешно добавлен")
            dialog.accept()
            self.load_students()
            self.load_statistics()

        except Exception as e:
            QMessageBox.critical(dialog, "Ошибка", f"Не удалось добавить студента: {str(e)}")

    def update_student(self, dialog, student_id, FIO, group_id, curs_id, science_id):
        if not FIO:
            QMessageBox.warning(dialog, "Ошибка", "Введите ФИО студента.")
            return

        try:
            student_data = {
                "FIO": FIO,
                "Group_id": group_id,
                "Curs_id": curs_id,
                "Science_id": science_id
            }

            result = self.api_client.update_student(student_id, student_data)
            QMessageBox.information(dialog, "Успех", "Данные студента успешно обновлены")
            dialog.accept()
            self.load_students()
            self.load_statistics()

        except Exception as e:
            QMessageBox.critical(dialog, "Ошибка", f"Не удалось обновить данные студента: {str(e)}")

    def delete_student(self):
        selected_row = self.ui.TableStudent.currentRow()
        if selected_row == -1:
            QMessageBox.warning(self.main_window, "Ошибка", "Выберите профиль для удаления")
            return

        student_id = int(self.ui.TableStudent.item(selected_row, 0).text())

        reply = QMessageBox.question(
            self.main_window, 'Подтверждение',
            'Вы уверены, что хотите удалить профиль этого студента?',
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            try:
                self.api_client.delete_student(student_id)
                self.load_students()
                self.load_statistics()
                QMessageBox.information(self.main_window, "Успех", "Студент успешно удален")
            except Exception as e:
                QMessageBox.critical(self.main_window, "Ошибка", f"Не удалось удалить профиль студента: {str(e)}")

    def load_groups_into_combo(self, combo_box):
        try:
            groups = self.api_client.get_groups()
            combo_box.clear()

            if combo_box == self.ui.FiltrByGroup:
                combo_box.addItem("-- Все группы --", None)

            for group in groups:
                combo_box.addItem(group.get('group_name', ''), group.get('id'))

        except Exception as e:
            print(f"Ошибка загрузки групп: {e}")

    def load_sciences_into_combo(self, combo_box):
        try:
            sciences = self.api_client.get_sciences()
            combo_box.clear()

            if combo_box == self.ui.FiltrByScience:
                combo_box.addItem("-- Все направления --", None)

            for science in sciences:
                combo_box.addItem(science.get('science_name', ''), science.get('id'))

        except Exception as e:
            print(f"Ошибка загрузки направлений: {e}")

    def set_combo_current_text(self, combo_box, text):
        for i in range(combo_box.count()):
            if combo_box.itemText(i) == text:
                combo_box.setCurrentIndex(i)
                break

    def search_student(self):
        search_text = self.ui.FindStudentLine.text().strip()

        if not search_text:
            self.load_students()
            return

        try:
            students = self.api_client.get_students()
            filtered_students = [s for s in students if search_text.lower() in s.get('fio', '').lower()]

            self.ui.TableStudent.setRowCount(0)
            self.ui.TableStudent.setRowCount(len(filtered_students))

            for row_idx, student in enumerate(filtered_students):
                self.ui.TableStudent.setItem(row_idx, 0, QtWidgets.QTableWidgetItem(str(student.get('id', ''))))
                self.ui.TableStudent.setItem(row_idx, 1, QtWidgets.QTableWidgetItem(student.get('fio', '')))
                self.ui.TableStudent.setItem(row_idx, 2, QtWidgets.QTableWidgetItem(student.get('group_name', '')))
                self.ui.TableStudent.setItem(row_idx, 3, QtWidgets.QTableWidgetItem(str(student.get('curs_name', ''))))
                self.ui.TableStudent.setItem(row_idx, 4, QtWidgets.QTableWidgetItem(student.get('science_name', '')))

        except Exception as e:
            QMessageBox.critical(self.main_window, "Ошибка", f"Ошибка при поиске: {str(e)}")

    def filter_by_group(self):
        group_id = self.ui.FiltrByGroup.currentData()
        science_id = self.ui.FiltrByScience.currentData()
        self.load_students(group_id, science_id)

    def filter_by_science(self):
        group_id = self.ui.FiltrByGroup.currentData()
        science_id = self.ui.FiltrByScience.currentData()
        self.load_students(group_id, science_id)