# src/gui.py
import sys
import threading
import time
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QColor, QBrush
from PyQt6.QtWidgets import (
    QApplication, QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMessageBox,
    QPushButton, QSpinBox, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget
)

from scanner import parse_port_range, scan_ports_stream


class ScannerThread(QThread):
    result_signal = pyqtSignal(int, str, float)   # port, status, latency
    finished_signal = pyqtSignal(float)           # elapsed seconds
    started_signal = pyqtSignal()

    def __init__(self, host: str, ports: list, workers: int, timeout: float = 1.0):
        super().__init__()
        self.host = host
        self.ports = ports
        self.workers = workers
        self.timeout = timeout
        self._stop_event = threading.Event()

    def run(self):
        self.started_signal.emit()
        start = time.time()
        for port, status, latency in scan_ports_stream(self.host, self.ports,
                                                      workers=self.workers,
                                                      timeout=self.timeout,
                                                      stop_event=self._stop_event):
            self.result_signal.emit(port, status, latency)
            if self._stop_event.is_set():
                break
        elapsed = time.time() - start
        self.finished_signal.emit(elapsed)

    def stop(self):
        self._stop_event.set()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Port Scanner — GUI")
        self.resize(800, 450)

        # Controls
        host_label = QLabel("Host/IP:")
        self.host_input = QLineEdit("127.0.0.1")

        ports_label = QLabel("Ports:")
        self.ports_input = QLineEdit("1-500")  # default

        workers_label = QLabel("Workers:")
        self.workers_input = QSpinBox()
        self.workers_input.setRange(1, 1000)
        self.workers_input.setValue(200)

        timeout_label = QLabel("Timeout (s):")
        self.timeout_input = QLineEdit("1.0")

        self.start_btn = QPushButton("Start Scan")
        self.stop_btn = QPushButton("Stop")
        self.stop_btn.setEnabled(False)

        self.status_label = QLabel("Idle")
        self.progress_label = QLabel("0 results")

        # Table
        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Port", "State", "Latency (s)"])
        self.table.setEditTriggers(self.table.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setStretchLastSection(True)

        # Layout
        top_layout = QHBoxLayout()
        top_layout.addWidget(host_label); top_layout.addWidget(self.host_input)
        top_layout.addWidget(ports_label); top_layout.addWidget(self.ports_input)
        top_layout.addWidget(workers_label); top_layout.addWidget(self.workers_input)
        top_layout.addWidget(timeout_label); top_layout.addWidget(self.timeout_input)
        top_layout.addWidget(self.start_btn); top_layout.addWidget(self.stop_btn)

        bottom_layout = QHBoxLayout()
        bottom_layout.addWidget(self.status_label)
        bottom_layout.addStretch()
        bottom_layout.addWidget(self.progress_label)

        main_layout = QVBoxLayout()
        main_layout.addLayout(top_layout)
        main_layout.addWidget(self.table)
        main_layout.addLayout(bottom_layout)

        central = QWidget()
        central.setLayout(main_layout)
        self.setCentralWidget(central)

        # Connections
        self.start_btn.clicked.connect(self.start_scan)
        self.stop_btn.clicked.connect(self.stop_scan)

        self.scanner_thread = None
        self.results_count = 0

    def start_scan(self):
        host = self.host_input.text().strip()
        ports_str = self.ports_input.text().strip()
        try:
            timeout = float(self.timeout_input.text().strip())
        except ValueError:
            QMessageBox.warning(self, "Input error", "Timeout must be a number (e.g., 1.0)")
            return
        try:
            ports = parse_port_range(ports_str)
        except Exception as e:
            QMessageBox.warning(self, "Input error", f"Invalid ports: {e}")
            return
        workers = int(self.workers_input.value())
        if not host or not ports:
            QMessageBox.warning(self, "Input error", "Please enter a host and at least one port.")
            return

        # reset table
        self.table.setRowCount(0)
        self.results_count = 0
        self.progress_label.setText("0 results")
        self.status_label.setText("Scanning...")

        # disable start, enable stop
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)

        # start thread
        self.scanner_thread = ScannerThread(host, ports, workers, timeout)
        self.scanner_thread.result_signal.connect(self.handle_result)
        self.scanner_thread.finished_signal.connect(self.scan_finished)
        self.scanner_thread.started_signal.connect(lambda: None)
        self.scanner_thread.start()

    def stop_scan(self):
        if self.scanner_thread and self.scanner_thread.isRunning():
            self.scanner_thread.stop()
            self.status_label.setText("Stopping...")

    def handle_result(self, port, status, latency):
        # add row
        r = self.table.rowCount()
        self.table.insertRow(r)
        self.table.setItem(r, 0, QTableWidgetItem(str(port)))
        self.table.setItem(r, 1, QTableWidgetItem(status))
        self.table.setItem(r, 2, QTableWidgetItem(f"{latency:.3f}" if latency >= 0 else "-"))
        self.results_count += 1
        self.progress_label.setText(f"{self.results_count} results")

        # optional: color open ports (use QBrush+QColor to be safe)
        if status == "open":
            try:
                color = QColor(Qt.GlobalColor.green).lighter(160)
                brush = QBrush(color)
                for c in range(3):
                    item = self.table.item(r, c)
                    if item is not None:
                        item.setBackground(brush)
            except Exception:
                pass

    def scan_finished(self, elapsed):
        self.status_label.setText(f"Finished in {elapsed:.2f}s")
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.scanner_thread = None


def main():
    app = QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
