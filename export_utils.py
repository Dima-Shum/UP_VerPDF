import os
from datetime import datetime
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from PyQt5.QtWidgets import QFileDialog, QMessageBox
import pandas as pd
import openpyxl
from openpyxl.styles import Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


class ExportUtils:
    def __init__(self, main_window, api_client):
        self.main_window = main_window
        self.api_client = api_client

    def export_student_to_pdf(self, student_data):
        """Экспорт одного студента в PDF с поддержкой кириллицы"""
        try:
            from reportlab.pdfgen import canvas
            from reportlab.lib.pagesizes import A4
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
            import os

            file_path, _ = QFileDialog.getSaveFileName(
                self.main_window,
                "Сохранить карточку студента в PDF",
                f"Карточка_студента_{student_data['fio'].replace(' ', '_')}.pdf",
                "PDF Files (*.pdf)"
            )

            if not file_path:
                return

            # Поиск шрифта с поддержкой кириллицы
            font_paths = [
                # Windows
                'C:/Windows/Fonts/arial.ttf',
                # Linux
                '/usr/share/fonts/truetype/freefont/FreeSans.ttf',
                '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
                # macOS
                '/Library/Fonts/Arial.ttf',
            ]

            font_name = 'Helvetica'  # fallback шрифт
            for font_path in font_paths:
                if os.path.exists(font_path):
                    try:
                        font_name = 'CustomFont'
                        pdfmetrics.registerFont(TTFont(font_name, font_path))
                        break
                    except:
                        continue

            c = canvas.Canvas(file_path, pagesize=A4)
            width, height = A4

            # Заголовок
            c.setFont(font_name, 16)
            title = "ИНФОРМАЦИОННАЯ КАРТОЧКА СТУДЕНТА"
            c.drawCentredString(width / 2, height - 100, title)

            # Основная информация
            c.setFont(font_name, 12)
            y_position = height - 150

            info_lines = [
                f"ФИО студента: {student_data['fio']}",
                f"Учебная группа: {student_data['group_name']}",
                f"Курс обучения: {student_data['curs_name']}",
                f"Научное направление: {student_data['science_name']}",
                f"ID в системе: {student_data['id']}"
            ]

            for line in info_lines:
                # Прямой вывод текста - шрифт уже поддерживает кириллицу
                c.drawString(100, y_position, line)
                y_position -= 30

                # Проверка на выход за границы страницы
                if y_position < 50:
                    c.showPage()
                    c.setFont(font_name, 12)
                    y_position = height - 50

            c.save()

            QMessageBox.information(
                self.main_window,
                "Успешный экспорт",
                f"Информационная карточка студента успешно экспортирована в PDF:\n{file_path}"
            )

        except Exception as e:
            QMessageBox.critical(self.main_window, "Ошибка экспорта",
                                 f"Не удалось создать PDF документ: {str(e)}")

    def set_cell_border(self, cell, border_size=4):
        """Установка границ для ячейки таблицы"""
        tc = cell._tc
        tcPr = tc.get_or_add_tcPr()

        for border_name in ['top', 'left', 'bottom', 'right']:
            border = OxmlElement(f'w:{border_name}')
            border.set(qn('w:val'), 'single')
            border.set(qn('w:sz'), str(border_size))
            border.set(qn('w:space'), '0')
            border.set(qn('w:color'), '000000')
            tcPr.append(border)

    def auto_adjust_columns(self, worksheet):
        """Автоматическая подгонка ширины столбцов под содержимое"""
        for column in worksheet.columns:
            max_length = 0
            column_letter = get_column_letter(column[0].column)

            for cell in column:
                try:
                    if cell.value:
                        cell_length = len(str(cell.value))
                        if cell_length > max_length:
                            max_length = cell_length
                except:
                    pass

            adjusted_width = min(max_length + 2, 50)
            worksheet.column_dimensions[column_letter].width = adjusted_width

    def apply_excel_styling(self, worksheet, title):
        """Применение стилей к Excel таблице"""
        header_font = Font(bold=True, size=12, color="FFFFFF")
        header_fill = openpyxl.styles.PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center")

        data_font = Font(size=11)
        data_alignment = Alignment(horizontal="left", vertical="center")
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

        for cell in worksheet[1]:
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
            cell.border = thin_border

        for row in worksheet.iter_rows(min_row=2):
            for cell in row:
                cell.font = data_font
                cell.alignment = data_alignment
                cell.border = thin_border

        worksheet.insert_rows(1)
        worksheet.merge_cells('A1:E1')
        title_cell = worksheet['A1']
        title_cell.value = title
        title_cell.font = Font(bold=True, size=14, color="366092")
        title_cell.alignment = Alignment(horizontal="center", vertical="center")

        worksheet.insert_rows(2)
        worksheet.merge_cells('A2:E2')
        date_cell = worksheet['A2']
        date_cell.value = f"Дата экспорта: {datetime.now().strftime('%d.%m.%Y %H:%M')}"
        date_cell.font = Font(italic=True, size=10)
        date_cell.alignment = Alignment(horizontal="right", vertical="center")

    def export_student_to_word(self, student_data):
        """Экспорт одного студента в Word в формате официального документа"""
        try:
            file_path, _ = QFileDialog.getSaveFileName(
                self.main_window,
                "Сохранить карточку студента",
                f"Карточка_студента_{student_data['fio'].replace(' ', '_')}.docx",
                "Word Documents (*.docx)"
            )

            if not file_path:
                return

            doc = Document()

            style = doc.styles['Normal']
            style.font.name = 'Times New Roman'
            style.font.size = Pt(12)

            title = doc.add_heading('ИНФОРМАЦИОННАЯ КАРТОЧКА СТУДЕНТА', 0)
            title.alignment = WD_ALIGN_PARAGRAPH.CENTER
            title_run = title.runs[0]
            title_run.font.name = 'Times New Roman'
            title_run.font.size = Pt(14)
            title_run.font.bold = True

            doc.add_paragraph()

            table = doc.add_table(rows=5, cols=2)
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            table.style = 'Table Grid'

            for row in table.rows:
                row.cells[0].width = Inches(2.0)
                row.cells[1].width = Inches(4.0)

            headers = [
                "ФИО студента:",
                "Учебная группа:",
                "Курс обучения:",
                "Научное направление:",
                "ID в системе:"
            ]

            values = [
                student_data['fio'],
                student_data['group_name'],
                student_data['curs_name'],
                student_data['science_name'],
                str(student_data['id'])
            ]

            for i, (header, value) in enumerate(zip(headers, values)):
                cell_left = table.rows[i].cells[0]
                cell_left.text = header
                cell_left.paragraphs[0].runs[0].font.bold = True
                cell_left.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT

                cell_right = table.rows[i].cells[1]
                cell_right.text = value
                cell_right.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT

                self.set_cell_border(cell_left)
                self.set_cell_border(cell_right)

            doc.add_paragraph()

            desc_heading = doc.add_heading('Дополнительная информация', level=2)
            desc_heading.alignment = WD_ALIGN_PARAGRAPH.LEFT

            description = doc.add_paragraph()
            description.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

            desc_text = (
                f"Обучающийся {student_data['fio']} является студентом {student_data['curs_name']} "
                f"и проходит обучение в учебной группе {student_data['group_name']}. "
                f"В рамках учебного процесса студент занимается научно-исследовательской деятельностью "
                f"по направлению \"{student_data['science_name']}\". "
                f"Настоящая карточка содержит актуальную информацию о студенте по состоянию на момент формирования документа."
            )

            description_run = description.add_run(desc_text)
            description_run.font.name = 'Times New Roman'
            description_run.font.size = Pt(12)

            doc.add_paragraph()

            status_heading = doc.add_heading('Статус обучающегося', level=2)
            status_heading.alignment = WD_ALIGN_PARAGRAPH.LEFT

            status_table = doc.add_table(rows=3, cols=1)
            status_table.alignment = WD_TABLE_ALIGNMENT.CENTER

            status_items = [
                "✓ Зачислен в образовательную организацию",
                "✓ Активно проходит обучение",
                "✓ Участвует в научной деятельности"
            ]

            for i, item in enumerate(status_items):
                cell = status_table.rows[i].cells[0]
                cell.text = item
                cell.paragraphs[0].runs[0].font.name = 'Times New Roman'
                cell.paragraphs[0].runs[0].font.size = Pt(11)
                self.set_cell_border(cell, border_size=2)

            doc.add_paragraph()
            doc.add_paragraph()

            date_paragraph = doc.add_paragraph()
            date_paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            date_text = f"Документ сформирован: {datetime.now().strftime('%d.%m.%Y г. в %H:%M')}"
            date_run = date_paragraph.add_run(date_text)
            date_run.font.name = 'Times New Roman'
            date_run.font.size = Pt(10)
            date_run.italic = True

            footer_paragraph = doc.add_paragraph()
            footer_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            footer_text = "Настоящий документ сформирован автоматизированной системой мониторинга научной деятельности студентов"
            footer_run = footer_paragraph.add_run(footer_text)
            footer_run.font.name = 'Times New Roman'
            footer_run.font.size = Pt(9)
            footer_run.italic = True

            doc.save(file_path)
            QMessageBox.information(
                self.main_window,
                "Успешный экспорт",
                f"Информационная карточка студента успешно экспортирована в:\n{file_path}"
            )

        except Exception as e:
            QMessageBox.critical(self.main_window, "Ошибка экспорта", f"Не удалось создать документ: {str(e)}")

    def export_students_to_excel(self):
        """Экспорт всех студентов в Excel с красивым оформлением"""
        try:
            students = self.api_client.get_students()

            data = []
            for student in students:
                data.append({
                    'ID': student['id'],
                    'ФИО': student['fio'],
                    'Группа': student['group_name'],
                    'Курс': student['curs_name'],
                    'Научное направление': student['science_name']
                })

            df = pd.DataFrame(data)

            file_path, _ = QFileDialog.getSaveFileName(
                self.main_window,
                "Экспорт студентов в Excel",
                f"Студенты_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
                "Excel Files (*.xlsx)"
            )

            if not file_path:
                return

            with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='Студенты')

                worksheet = writer.sheets['Студенты']
                self.apply_excel_styling(worksheet, "СПИСОК СТУДЕНТОВ")
                self.auto_adjust_columns(worksheet)

            QMessageBox.information(self.main_window, "Успех", f"Студенты экспортированы в:\n{file_path}")

        except Exception as e:
            QMessageBox.critical(self.main_window, "Ошибка", f"Ошибка экспорта студентов: {str(e)}")

    def export_groups_to_excel(self):
        """Экспорт всех групп в Excel с красивым оформлением"""
        try:
            groups = self.api_client.get_groups()

            data = []
            for group in groups:
                data.append({
                    'ID': group['id'],
                    'Название группы': group['group_name']
                })

            df = pd.DataFrame(data)

            file_path, _ = QFileDialog.getSaveFileName(
                self.main_window,
                "Экспорт групп в Excel",
                f"Группы_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
                "Excel Files (*.xlsx)"
            )

            if not file_path:
                return

            with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='Группы')

                worksheet = writer.sheets['Группы']
                self.apply_excel_styling(worksheet, "СПИСОК ГРУПП")
                self.auto_adjust_columns(worksheet)

            QMessageBox.information(self.main_window, "Успех", f"Группы экспортированы в:\n{file_path}")

        except Exception as e:
            QMessageBox.critical(self.main_window, "Ошибка", f"Ошибка экспорта групп: {str(e)}")

    def export_sciences_to_excel(self):
        """Экспорт всех научных направлений в Excel с красивым оформлением"""
        try:
            sciences = self.api_client.get_sciences()

            data = []
            for science in sciences:
                data.append({
                    'ID': science['id'],
                    'Научное направление': science['science_name']
                })

            df = pd.DataFrame(data)

            file_path, _ = QFileDialog.getSaveFileName(
                self.main_window,
                "Экспорт направлений в Excel",
                f"Научные_направления_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
                "Excel Files (*.xlsx)"
            )

            if not file_path:
                return

            with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='Научные направления')

                worksheet = writer.sheets['Научные направления']
                self.apply_excel_styling(worksheet, "СПИСОК НАУЧНЫХ НАПРАВЛЕНИЙ")
                self.auto_adjust_columns(worksheet)

            QMessageBox.information(self.main_window, "Успех", f"Направления экспортированы в:\n{file_path}")

        except Exception as e:
            QMessageBox.critical(self.main_window, "Ошибка", f"Ошибка экспорта направлений: {str(e)}")