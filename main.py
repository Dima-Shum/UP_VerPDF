import sys
import os
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
from PyQt5 import QtWidgets

from API_client import APIClient
from App import Ui_MonitoringSystem

from students_gui import StudentsGUI
from courses_gui import CoursesGUI
from sciences_gui import SciencesGUI
from groups_gui import GroupsGUI
from export_utils import ExportUtils

os.environ[
    'QT_QPA_PLATFORM_PLUGIN_PATH'] = r'C:\Users\Студент.44-9\AppData\Local\Programs\Python\Python312\Lib\site-packages\PyQt5\Qt5\plugins'


class StudentMonitoringApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MonitoringSystem()
        self.ui.setupUi(self)

        self.api_client = APIClient("http://localhost:8000")

        # Инициализируем модули GUI
        self.students_gui = StudentsGUI(self, self.api_client)
        self.courses_gui = CoursesGUI(self, self.api_client)
        self.sciences_gui = SciencesGUI(self, self.api_client)
        self.groups_gui = GroupsGUI(self, self.api_client)
        self.export_utils = ExportUtils(self, self.api_client)

        # Загрузка всех данных при старте
        self.load_initial_data()

        # Привязка событий
        self.connect_signals()

    def load_initial_data(self):
        """Загрузка всех данных при старте приложения"""
        self.students_gui.load_students()
        self.students_gui.load_statistics()
        self.courses_gui.load_curses_table()
        self.courses_gui.load_curs_statistics()
        self.sciences_gui.load_sciences_table()
        self.sciences_gui.load_science_statistics()
        self.groups_gui.load_groups_table()
        self.groups_gui.load_group_statistics()

        # Загрузка данных в комбобоксы фильтров
        self.students_gui.load_groups_into_combo(self.ui.FiltrByGroup)
        self.students_gui.load_sciences_into_combo(self.ui.FiltrByScience)

    def connect_signals(self):
        """Привязка всех сигналов к слотам"""

        # Студенты
        self.ui.DelStudentBtn.clicked.connect(self.students_gui.delete_student)
        self.ui.AddStudentBtn.clicked.connect(self.students_gui.show_add_student_dialog)
        self.ui.EditStudentBtn.clicked.connect(self.students_gui.show_edit_student_dialog)
        self.ui.FindStudentBtn.clicked.connect(self.students_gui.search_student)
        self.ui.FiltrByGroup.currentIndexChanged.connect(self.students_gui.filter_by_group)
        self.ui.FiltrByScience.currentIndexChanged.connect(self.students_gui.filter_by_science)

        # Курсы
        self.ui.AddCursBtn.clicked.connect(self.courses_gui.show_add_curs_dialog)
        self.ui.DelCursBtn.clicked.connect(self.courses_gui.delete_curs)
        self.ui.FindCursBtn.clicked.connect(self.courses_gui.search_curs)

        # Научные направления
        self.ui.AddScienceBtn.clicked.connect(self.sciences_gui.show_add_science_dialog)
        self.ui.DelScienceBtn.clicked.connect(self.sciences_gui.delete_science)
        self.ui.EditScienceBtn.clicked.connect(self.sciences_gui.show_edit_science_dialog)
        self.ui.FindScienceBtn.clicked.connect(self.sciences_gui.search_science)

        # Группы
        self.ui.AddGroupBtn.clicked.connect(self.groups_gui.show_add_group_dialog)
        self.ui.DelGroupBtn.clicked.connect(self.groups_gui.delete_group)
        self.ui.EditGroupBtn.clicked.connect(self.groups_gui.show_edit_group_dialog)
        self.ui.FindGroupBtn.clicked.connect(self.groups_gui.search_group)

        # Экспорт
        self.ui.StudentExportIntoWord.clicked.connect(self.export_student_to_word)
        self.ui.StudentExportIntoExcel.clicked.connect(self.export_utils.export_students_to_excel)
        self.ui.ScienceExportIntoExcel.clicked.connect(self.export_utils.export_sciences_to_excel)
        self.ui.GroupsExportIntoExcel.clicked.connect(self.export_utils.export_groups_to_excel)
        self.ui.StudentExportIntoPDF.clicked.connect(self.export_student_to_pdf)

    def export_student_to_word(self):
        """Экспорт выбранного студента в Word"""
        selected_row = self.ui.TableStudent.currentRow()
        if selected_row == -1:
            QMessageBox.warning(self, "Ошибка", "Выберите студента для экспорта")
            return

        student_data = {
            'id': int(self.ui.TableStudent.item(selected_row, 0).text()),
            'fio': self.ui.TableStudent.item(selected_row, 1).text(),
            'group_name': self.ui.TableStudent.item(selected_row, 2).text(),
            'curs_name': self.ui.TableStudent.item(selected_row, 3).text(),
            'science_name': self.ui.TableStudent.item(selected_row, 4).text()
        }

        self.export_utils.export_student_to_word(student_data)

    def export_student_to_pdf(self):
        """Экспорт выбранного студента в PDF"""
        selected_row = self.ui.TableStudent.currentRow()
        if selected_row == -1:
            QMessageBox.warning(self, "Ошибка", "Выберите студента для экспорта")
            return

        student_data = {
            'id': int(self.ui.TableStudent.item(selected_row, 0).text()),
            'fio': self.ui.TableStudent.item(selected_row, 1).text(),
            'group_name': self.ui.TableStudent.item(selected_row, 2).text(),
            'curs_name': self.ui.TableStudent.item(selected_row, 3).text(),
            'science_name': self.ui.TableStudent.item(selected_row, 4).text()
        }

        self.export_utils.export_student_to_pdf(student_data)

def run_gui():
    app = QApplication(sys.argv)
    window = StudentMonitoringApp()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    run_gui()