import glob
from pathlib import Path

from PyQt6 import uic
from PyQt6.QtWidgets import QApplication, QMainWindow, QFileDialog
from PyQt6.QtGui import QStandardItemModel, QStandardItem, QColor, QBrush
from PyQt6.QtCore import QModelIndex, QStringListModel, QThread, pyqtSignal, Qt

from ssteper import StepRunner


import sys
sys.excepthook = sys.__excepthook__

from time import sleep
import queue
from threading import Event

import bcgen

MainWindowUI, _ = uic.loadUiType("mainwindow.ui")

class StepRunnerThread(QThread):
    ev = pyqtSignal(tuple)
    def __init__(self, stepper:StepRunner, isStep=True):
        super().__init__()
        self.isStep = isStep
        self.stepper = stepper
        self.can_step = Event()

    def add_to_queue(self, data):
        self.in_queue.put(data)

    def run(self):
        self.stepper.start()
        while self.stepper.thread.is_alive() or not self.stepper.events.empty():
            for event in self.stepper.poll():
                self.ev.emit(event)
            sleep(0.5)
            self.stepper.step_done.wait()
            if not self.isStep:
                self.stepper.step()
            else:
                print("wait")
                self.can_step.wait()
                self.stepper.step()
                self.can_step.clear()

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = MainWindowUI()
        self.ui.setupUi(self)

        self.cwd = None

        self.trvw_folder_model = None

        self.ui.ac_openfolder.triggered.connect(self.openfolder)
        self.ui.trvw_folder.clicked.connect(self.treeclicked)

        self.srt = None

        self.ui.btn_step.clicked.connect(self.step)

    def step(self):
        if self.srt is not None:
            self.srt.can_step.set()

    def openfolder(self, ):
        filename = QFileDialog.getExistingDirectory()
        if filename:
            self.cwd = filename

        model = QStandardItemModel()
        model.setHorizontalHeaderLabels(["Filename", "Description"])

        for fname in glob.glob("*.rmpy"):
            item = QStandardItem(fname)
            model.appendRow([item])

        self.ui.trvw_folder.setModel(model)
        self.ui.trvw_folder.expandAll()

    def treeclicked(self, index: QModelIndex):
        it = []
        if (Path(self.cwd)/Path(index.data())).exists():
            with open(Path(self.cwd)/Path(index.data()), "r") as f:
                lines = f.readlines()

                for line in lines:
                    it.append(line.rstrip())
        model = QStandardItemModel()
        for text in it:
            model.appendRow(QStandardItem(str(text)))
        self.ui.lsvw_code.setModel(model)
        if self.srt is not None:
            self.srt.ev.disconnect(self.srte)
        del self.srt
        code = "\n".join(it)
        # dynamic function list generator
        rm = {'__builtins__', '__cached__', '__doc__', '__file__', '__loader__', 
            '__name__', '__package__', '__spec__', 'sp', 'su', 'warnings'}
        funcs = set(dir(bcgen))-rm
        exp = {}
        for f in funcs:
            exp[f] = bcgen.__dict__[f]
        # end
        sr = StepRunner(code, exp, ["snd_cmd"])
        self.srt = StepRunnerThread(sr)
        self.srt.ev.connect(self.srte)
        self.srt.start()

    def srte(self, o):
        if o[0] == "hwc":
            self.ui.te_log.insertPlainText("hwc| func:" + str(o[1]) + " return " + str(o[2]) + "\n")
            self.ui.te_log.update()
        if o[0] == "output":
            self.ui.te_log.insertPlainText(o[1])
        if o[0] == "finished":
            model = self.ui.lsvw_code.model()
            item = model.item(model.rowCount()-1)
            item.setBackground(QColor("#50f84d"))
        if o[0] == "line":
            model = self.ui.lsvw_code.model()
            
            # 1. Reset all lines to default background color
            for row in range(model.rowCount()):
                row_item = model.item(row)
                if row_item:
                    row_item.setBackground(QBrush())
            
            # 2. Highlight the current line
            item = model.item(o[1] - 1)
            if item:
                item.setBackground(QColor("#64bcff"))
        
app = QApplication([])
window = MainWindow()
window.show()
app.exec()
