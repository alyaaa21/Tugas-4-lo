import sys
import sqlite3
from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
from PySide6.QtGui import QAction


class DatabaseManager:
    def __init__(self):
        self.conn = sqlite3.connect("film.db")
        self.create_table()

    def create_table(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS film (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                judul TEXT NOT NULL,
                sutradara TEXT NOT NULL,
                tahun INTEGER,
                durasi INTEGER,
                rating REAL,
                genre TEXT
            )
        """)

    def tambah(self, data):
        self.conn.execute("""
            INSERT INTO film (judul, sutradara, tahun, durasi, rating, genre)
            VALUES (?, ?, ?, ?, ?, ?)
        """, data)
        self.conn.commit()

    def ambil(self):
        return self.conn.execute("SELECT * FROM film").fetchall()

    def hapus(self, id):
        self.conn.execute("DELETE FROM film WHERE id=?", (id,))
        self.conn.commit()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("CRUD NIM Genap")
        self.setGeometry(100, 100, 750, 520)

        self.db = DatabaseManager()
        self.selected_id = None

        self.init_ui()
        self.load_data()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout()

        form = QFormLayout()

        self.judul = QLineEdit()
        self.sutradara = QLineEdit()

        self.tahun = QSpinBox()
        self.tahun.setRange(1900, 2100)

        self.durasi = QLineEdit()

        self.rating = QDoubleSpinBox()
        self.rating.setRange(1.0, 10.0)
        self.rating.setSingleStep(0.1)

        self.genre = QComboBox()
        self.genre.addItems(["Aksi", "Animasi", "Drama"])

        form.addRow("Judul Film", self.judul)
        form.addRow("Sutradara", self.sutradara)
        form.addRow("Tahun Rilis", self.tahun)
        form.addRow("Durasi (menit)", self.durasi)
        form.addRow("Rating", self.rating)
        form.addRow("Genre", self.genre)

        layout.addLayout(form)

        btn_layout = QHBoxLayout()

        self.btn_simpan = QPushButton("Simpan")
        self.btn_simpan.clicked.connect(self.simpan)

        self.btn_hapus = QPushButton("Hapus")
        self.btn_hapus.clicked.connect(self.hapus)

        self.btn_clear = QPushButton("Bersihkan")
        self.btn_clear.clicked.connect(self.clear_form)

        btn_layout.addWidget(self.btn_simpan)
        btn_layout.addWidget(self.btn_hapus)
        btn_layout.addWidget(self.btn_clear)

        layout.addLayout(btn_layout)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(
            ["ID", "Judul", "Sutradara", "Tahun", "Durasi", "Rating", "Genre"]
        )
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.clicked.connect(self.fill_form)

        layout.addWidget(self.table)
        central.setLayout(layout)

        self.statusBar().showMessage("Alya Dwi Pangesti - F1D02310104")

        menubar = self.menuBar()

        file_menu = menubar.addMenu("File")
        exit_action = QAction("Keluar", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        help_menu = menubar.addMenu("Bantuan")

        about = QAction("Tentang", self)
        about.triggered.connect(self.show_about)

        version = QAction("Versi", self)
        version.triggered.connect(lambda: QMessageBox.information(self, "Versi", "v1.0"))

        help_menu.addAction(about)
        help_menu.addAction(version)

        self.setStyleSheet("""
            QWidget {
                background-color: #ffe6f0;
                font-family: Arial;
                font-size: 14px;
            }

            QLabel {
                color: #cc0066;
                font-weight: bold;
            }

            QPushButton {
                background-color: #ff99cc;
                border-radius: 10px;
                padding: 6px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #ff66b2;
            }

            QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {
                background-color: white;
                border: 2px solid #ff99cc;
                border-radius: 8px;
                padding: 4px;
            }

            QTableWidget {
                background-color: white;
                border: 2px solid #ff99cc;
            }
        """)

    def simpan(self):
        judul = self.judul.text().strip()
        sutradara = self.sutradara.text().strip()
        durasi = self.durasi.text().strip()

        if not judul or not sutradara or not durasi:
            QMessageBox.warning(self, "Error", "Semua field wajib diisi!")
            return

        if not durasi.isdigit():
            QMessageBox.warning(self, "Error", "Durasi harus berupa angka!")
            return

        data = (
            judul,
            sutradara,
            self.tahun.value(),
            int(durasi),
            self.rating.value(),
            self.genre.currentText()
        )

        self.db.tambah(data)
        self.load_data()
        self.clear_form()

    def load_data(self):
        data = self.db.ambil()
        self.table.setRowCount(0)

        for row_data in data:
            row = self.table.rowCount()
            self.table.insertRow(row)
            for col, val in enumerate(row_data):
                self.table.setItem(row, col, QTableWidgetItem(str(val)))

    def hapus(self):
        if not self.selected_id:
            QMessageBox.warning(self, "Error", "Pilih data dulu!")
            return

        self.db.hapus(self.selected_id)
        self.load_data()
        self.clear_form()

    def fill_form(self):
        row = self.table.currentRow()
        self.selected_id = int(self.table.item(row, 0).text())

        self.judul.setText(self.table.item(row, 1).text())
        self.sutradara.setText(self.table.item(row, 2).text())
        self.tahun.setValue(int(self.table.item(row, 3).text()))
        self.durasi.setText(self.table.item(row, 4).text())
        self.rating.setValue(float(self.table.item(row, 5).text()))

    def clear_form(self):
        self.judul.clear()
        self.sutradara.clear()
        self.durasi.clear()
        self.rating.setValue(1.0)
        self.genre.setCurrentIndex(0)
        self.selected_id = None

    def show_about(self):
        QMessageBox.information(
            self,
            "Tentang",
            "Aplikasi CRUD NIM Genap\n\nNama: Alya Dwi Pangesti\nNIM: F1D02310104"
        )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())