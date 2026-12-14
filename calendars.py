import sys
import os
import datetime
import pandas as pd
from PyQt6.QtWidgets import (QApplication, QWidget, QLineEdit, QPushButton,
                            QListWidget, QLabel, QGridLayout, QButtonGroup)

QSS = """
QWidget { background: #800020; color: #ffffff; font-size: 13px; }
QLabel { font-weight: bold; color: #ffffff; }

QLineEdit { background: #5c0017; border: 1px solid #c9245b; border-radius: 6px; padding: 6px 8px; }
QLineEdit:focus { border: 2px solid #ff4785; }

QPushButton { background: #9e1946; border: 1px solid #c9245b; border-radius: 6px; padding: 6px 10px; color: #ffffff; font-weight: bold; }
QPushButton:hover { background: #bf1f55; border-color: #ff4785; }

QPushButton:checked { background: #e61e62; border: 2px solid #ffffff; color: #ffffff; }

QPushButton:disabled { background: #38010e; border: 1px solid #4f0215; color: #8c4657; font-weight: normal; }

QPushButton#primary { background: #9e1946; border: 1px solid #ff4785; color: #ffffff; font-weight: 600; }
QPushButton#primary:hover { background: #e61e62; }

QListWidget { background: #5c0017; border: 1px solid #c9245b; border-radius: 6px; padding: 4px; }
"""

class Calendar():
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.root = QWidget()
        self.grid = QGridLayout()
        self.listWidget = QListWidget()
        self.lineEdit = QLineEdit()
        self.pushButton = QPushButton('Добавить задачу')
        self.leftButton = QPushButton('<')
        self.rightButton = QPushButton('>')
        self.labelMonthAndYear = QLabel()

        self.todayMonth = datetime.date.today().month
        self.todayYear = datetime.date.today().year

        self.monthDict = {0: 31, 1: 31, 2: 28, 3: 31, 4: 30, 5: 31, 6: 30, 7: 31, 8: 31, 9: 30, 10: 31, 11: 30, 12: 31}
        self.listMonths = ['Декабрь', 'Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь', 'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь']
        self.labelList = ['ПН', 'ВТ', 'СР', 'ЧТ', 'ПТ', 'СБ', 'ВС']
        self.listButtons = []

        self.leftButton.clicked.connect(lambda: self.changeMonths(-1))
        self.rightButton.clicked.connect(lambda: self.changeMonths(1))

    def changeMonths(self, i):
        self.todayMonth += i

        if self.todayMonth > 12:
            self.todayMonth = 1
            self.todayYear += 1

        if self.todayMonth < 1:
            self.todayMonth = 12
            self.todayYear -= 1

        self.updateCalendar()

    def updateCalendar(self):
        self.labelMonthAndYear.setText(f'{self.listMonths[self.todayMonth]}, {self.todayYear}')

        #Эта строка честно стырена с ии
        self.monthDict[2] = 29 if self.todayYear % 4 == 0 else 28

        first = datetime.date(self.todayYear, self.todayMonth, 1).weekday()
        last_mon = self.monthDict[self.todayMonth - 1] 
        mon = self.monthDict[self.todayMonth]      

        self.listWidget.clear()

        for i in range(42):
            plitochki = self.listButtons[i]
            if i < first:
                day = last_mon - first + i + 1
                plitochki.setText(str(day))
                plitochki.setEnabled(False)
            elif i < first + mon:
                day = i - first + 1
                plitochki.setText(str(day))
                plitochki.setEnabled(True)
            else:
                day = i - first - mon + 1
                plitochki.setText(str(day))
                plitochki.setEnabled(False)

    def saveText(self):
        dateButton = self.buttonGroup.checkedButton()
        if not dateButton:
            return

        text = self.lineEdit.text()
        full_date = f"{dateButton.text()}.{self.todayMonth}.{self.todayYear}"

        df = pd.DataFrame({'Date': [full_date], 'Text': [text]})
        df.to_csv('dateText.csv', index=False, mode="a", sep=",", header=not os.path.isfile("dateText.csv"))

        self.lineEdit.clear()
        self.getInformation() 

    def getInformation(self):
        dateButton = self.buttonGroup.checkedButton()
        if not dateButton:
            return

        self.listWidget.clear()
        try:
            df = pd.read_csv('dateText.csv', index_col='Date')
            full_date = f"{dateButton.text()}.{self.todayMonth}.{self.todayYear}"

            allText = df.loc[full_date]['Text']

            if type(allText) == str:
                self.listWidget.addItem(allText)
            else:
                for item in allText:
                    self.listWidget.addItem(item)
        except Exception:
            pass


    def it(self):
        self.buttonGroup = QButtonGroup(self.root)

        self.grid.addWidget(self.leftButton, 0, 0)
        self.grid.addWidget(self.labelMonthAndYear, 0, 3)
        self.grid.addWidget(self.rightButton, 0, 6)

        for k in range(7):
            labelDate = QLabel(self.labelList[k])
            self.grid.addWidget(labelDate, 1, k)

        for i in range(42):
            dateButton = QPushButton()
            dateButton.setCheckable(True)
            dateButton.clicked.connect(self.getInformation)
            self.buttonGroup.addButton(dateButton)
            self.listButtons.append(dateButton)
            self.grid.addWidget(dateButton, i // 7 + 2, i % 7)

        self.updateCalendar()

        self.pushButton.clicked.connect(self.saveText)
        self.grid.addWidget(self.listWidget, 8, 0, 3, 7)
        self.grid.addWidget(self.lineEdit, 11, 0, 1, 5)
        self.grid.addWidget(self.pushButton, 11, 5, 1, 2)

        self.root.resize(400, 400)
        self.root.setLayout(self.grid)
        self.root.show()
        self.root.setStyleSheet(QSS)
        sys.exit(self.app.exec())

k = Calendar()
k.it()
