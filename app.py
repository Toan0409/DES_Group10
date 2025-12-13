# app.py
from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt
import sys
import random, string
import math

# nhập các hàm cốt lõi của DES
from des.des_core import (
    encrypt_DES, decrypt_DES,
    generate_des_key, key_to_hex, key_to_bin,
    normalize_key_for_use
)

class DESApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DES Python")
        self.setGeometry(350, 100, 780, 700)
        self.initUI()
        self.applyStyles()

    # ==========================
    # Giao diện người dùng
    # ==========================
    def initUI(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 12, 20, 12)

        header = QLabel("🔐 ỨNG DỤNG MÃ HÓA DES")
        header.setAlignment(Qt.AlignCenter)
        header.setStyleSheet("""
            font-size: 26px;
            font-weight: bold;
            background-color: #4A90E2;
            color: white;
            padding: 12px;
            border-radius: 10px;
        """)
        main_layout.addWidget(header)
        main_layout.addSpacing(8)

        box = QVBoxLayout()

        # chế độ
        label_mode = QLabel("Chọn chức năng:")
        label_mode.setStyleSheet("font-weight: bold;")
        box.addWidget(label_mode)

        self.mode = QComboBox()
        self.mode.addItems(["Mã hóa", "Giải mã"])
        box.addWidget(self.mode)

        # hàng Khóa (nhập + nút tạo)
        label_key = QLabel("Khóa (8 ký tự hoặc 16-thập lục phân):")
        label_key.setStyleSheet("font-weight: bold; margin-top: 10px;")
        box.addWidget(label_key)

        key_layout = QHBoxLayout()
        self.key_input = QLineEdit()
        self.key_input.setMaxLength(32)
        key_layout.addWidget(self.key_input)

        # chỉ giữ một nút sinh khóa tự động
        self.btn_gen = QPushButton("🔑 Sinh khóa tự động")
        self.btn_gen.clicked.connect(self.on_gen_des_key)
        key_layout.addWidget(self.btn_gen)

        box.addLayout(key_layout)

        # hiển thị thập lục phân / nhị phân
        self.lbl_key_hex = QLabel("Thập lục phân: -")
        self.lbl_key_bin = QLabel("Nhị phân: -")
        box.addWidget(self.lbl_key_hex)
        box.addWidget(self.lbl_key_bin)

        # (vùng kiểm tra khóa đã bị loại bỏ)

        # vùng nhập văn bản
        label_input = QLabel("Dữ liệu nhập (bản rõ hoặc bản mã thập lục phân khi chọn Giải mã):")
        label_input.setStyleSheet("font-weight: bold; margin-top: 6px;")
        box.addWidget(label_input)

        self.text_input = QTextEdit()
        self.text_input.setMinimumHeight(140)
        box.addWidget(self.text_input)

        # nút - xử lý và kiểm tra vòng lặp
        btn_layout = QHBoxLayout()
        self.btn_process = QPushButton("🚀 Xử lý")
        self.btn_process.clicked.connect(self.process_action)
        self.btn_process.setObjectName("btnPrimary")
        btn_layout.addWidget(self.btn_process)

        self.btn_test_roundtrip = QPushButton("🔁 Kiểm tra Mã hóa→Giải mã")
        self.btn_test_roundtrip.clicked.connect(self.on_test_roundtrip)
        btn_layout.addWidget(self.btn_test_roundtrip)

        box.addLayout(btn_layout)

        # nút tệp
        file_layout = QHBoxLayout()
        self.btn_open = QPushButton("📂 Đọc file")
        self.btn_open.clicked.connect(self.read_file)
        file_layout.addWidget(self.btn_open)

        self.btn_save = QPushButton("💾 Lưu kết quả")
        self.btn_save.clicked.connect(self.save_file)
        file_layout.addWidget(self.btn_save)

        box.addLayout(file_layout)

        # đầu ra/kết quả
        label_result = QLabel("Kết quả:")
        label_result.setStyleSheet("font-weight: bold; margin-top: 10px;")
        box.addWidget(label_result)

        self.result_output = QTextEdit()
        self.result_output.setReadOnly(False)
        self.result_output.setMinimumHeight(160)
        box.addWidget(self.result_output)

        main_layout.addLayout(box)
        self.setLayout(main_layout)

        # kết nối thay đổi nhập khóa để cập nhật hiển thị & kiểm tra
        self.key_input.textChanged.connect(self.on_key_changed)

    # ==========================
    # Bộ xử lý tạo khóa
    # ==========================
    def on_gen_des_key(self):
        kb = generate_des_key(parity=True)
        # show as hex in key_input for clarity
        hexk = key_to_hex(kb)
        self.key_input.setText(hexk)


    def on_key_changed(self):
        txt = self.key_input.text().strip()
        if not txt:
            self.lbl_key_hex.setText("Thập lục phân: -")
            self.lbl_key_bin.setText("Nhị phân: -")
            return
        # Thử chuẩn hóa -> lấy key_bytes
        try:
            key_str, key_bytes = normalize_key_for_use(txt)
        except Exception:
            key_bytes = None
            key_str = None

        if key_bytes:
            self.lbl_key_hex.setText("Thập lục phân: " + key_to_hex(key_bytes))
            self.lbl_key_bin.setText("Nhị phân: " + key_to_bin(key_bytes))
        else:
            self.lbl_key_hex.setText("Thập lục phân: -")
            self.lbl_key_bin.setText("Nhị phân: -")

    # ==========================
    # Xử lý (mã hóa / giải mã)
    # ==========================
    def process_action(self):
        text = self.text_input.toPlainText()
        key_input = self.key_input.text().strip()

        if not key_input:
            QMessageBox.warning(self, "Lỗi", "Chưa có khóa!")
            return

        mode = self.mode.currentText()
        try:
            if mode == "Mã hóa":
                # encrypt plain text -> show hex
                cipher_hex = encrypt_DES(text, key_input)
                self.result_output.setPlainText(cipher_hex)
            else:
                # giải mã: vùng văn bản dự kiến chứa chuỗi thập lục phân
                cipher_hex = text.strip()
                try:
                    plain = decrypt_DES(cipher_hex, key_input)
                except Exception as e:
                    QMessageBox.warning(self, "Lỗi", f"Giải mã thất bại: {e}")
                    return
                self.result_output.setPlainText(plain)

        except Exception as e:
            QMessageBox.warning(self, "Lỗi", f"Xử lý thất bại!\n{str(e)}")

    # ==========================
    # Kiểm tra vòng lặp (mã hóa->giải mã + làm nổi bật sự khác biệt)
    # ==========================
    def on_test_roundtrip(self):
        text = self.text_input.toPlainText()
        key_input = self.key_input.text().strip()
        if not key_input:
            QMessageBox.warning(self, "Lỗi", "Chưa có khóa để kiểm tra.")
            return
        try:
            cipher_hex = encrypt_DES(text, key_input)
            decoded = decrypt_DES(cipher_hex, key_input)
        except Exception as e:
            QMessageBox.warning(self, "Lỗi", f"Mã hóa/Giải mã thất bại: {e}")
            return

        # show cipher and decoded
        self.result_output.setHtml(
            f"<b>Bản mã (hex):</b><br><pre>{cipher_hex}</pre><br><b>Bản rõ (tô khác biệt):</b><br>"
            + self._html_highlight_diff(text, decoded)
        )
        QMessageBox.information(self, "Hoàn tất", "Mã hóa -> Giải mã hoàn tất. Kiểm tra kết quả trong ô Kết quả.")

    def _html_highlight_diff(self, orig, decoded):
        maxlen = max(len(orig), len(decoded))
        out_html = "<pre style='font-family:monospace; font-size:13px;'>"
        for i in range(maxlen):
            a = orig[i] if i < len(orig) else ""
            b = decoded[i] if i < len(decoded) else ""
            if a == b:
                # escape HTML
                out_html += self._escape_html(a)
            else:
                out_html += f"<span style='background:#ffcccc; color:#000; font-weight:bold;'>[{self._escape_html(b)}]</span>"
        out_html += "</pre>"
        return out_html

    def _escape_html(self, s):
        return (s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
                .replace("\"","&quot;").replace("'","&#39;"))

    # ==========================
    # File helpers
    # ==========================
    def read_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Chọn file")
        if file_path:
            with open(file_path, "r", encoding="utf-8") as f:
                self.text_input.setText(f.read())

    def save_file(self):
        result = self.result_output.toPlainText()
        if not result:
            QMessageBox.warning(self, "Lỗi", "Không có dữ liệu để lưu!")
            return
        file_path, _ = QFileDialog.getSaveFileName(self, "Lưu file", "", "Text (*.txt)")
        if file_path:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(result)
            QMessageBox.information(self, "Thành công", "Đã lưu file!")

    # ==========================
    # Stylesheet
    # ==========================
    def applyStyles(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #f7f9fc;
                font-size: 14px;
                font-family: Segoe UI;
            }

            QLineEdit, QTextEdit, QComboBox {
                padding: 8px;
                border: 2px solid #c3cfe2;
                border-radius: 8px;
                background: white;
            }

            QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
                border: 2px solid #4A90E2;
            }

            QPushButton {
                padding: 8px;
                border-radius: 8px;
                background-color: #dfe6ee;
                font-weight: bold;
            }

            QPushButton#btnPrimary {
                background-color: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4A90E2, stop:1 #357ABD
                );
                color: white;
            }

            QTextEdit {
                border-radius: 8px;
            }
        """)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = DESApp()
    win.show()
    sys.exit(app.exec_())
