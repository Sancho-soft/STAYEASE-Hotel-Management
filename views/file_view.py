import sys
import os
from pathlib import Path
# Add project root to path if running directly
if __name__ == "__main__":
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
                             QPushButton, QHeaderView, QMessageBox, QFileDialog)
from PyQt6.QtCore import Qt
from controllers.file_controller import FileController
from models.file_model import FileModel

class FileView(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.controller = FileController()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)

        # Top Bar
        top_layout = QHBoxLayout()
        title = QLabel("File Manager")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        top_layout.addWidget(title)

        top_layout.addStretch()

        upload_btn = QPushButton("Upload File")
        upload_btn.clicked.connect(self.upload_file)
        top_layout.addWidget(upload_btn)

        layout.addLayout(top_layout)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Name", "Size", "Uploaded At", "Uploaded By"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

        # Actions
        action_layout = QHBoxLayout()
        download_btn = QPushButton("Download Selected")
        download_btn.clicked.connect(self.download_selected)
        delete_btn = QPushButton("Delete Selected")
        delete_btn.setObjectName("DangerButton")
        delete_btn.clicked.connect(self.delete_selected)

        action_layout.addWidget(download_btn)
        action_layout.addWidget(delete_btn)
        action_layout.addStretch()
        layout.addLayout(action_layout)

        self.setLayout(layout)
        self.refresh_data()

    def refresh_data(self):
        if self.user.role == 'Admin':
            files = self.controller.list_files(all_files=True)
        else:
            files = self.controller.list_files(all_files=False, user_id=self.user.id)

        self.files = files
        self.table.setRowCount(len(self.files))
        for i, f in enumerate(self.files):
            self.table.setItem(i, 0, QTableWidgetItem(str(f.id)))
            self.table.setItem(i, 1, QTableWidgetItem(f.filename))
            self.table.setItem(i, 2, QTableWidgetItem(str(f.size)))
            self.table.setItem(i, 3, QTableWidgetItem(str(f.uploaded_at)))
            self.table.setItem(i, 4, QTableWidgetItem(str(f.uploaded_by)))

    def upload_file(self):
        options = QFileDialog.Option.ReadOnly
        path, _ = QFileDialog.getOpenFileName(self, "Select File to Upload", "", "All Files (*);;Images (*.png *.jpg);;PDF Files (*.pdf)", options=options)
        if not path:
            return
        # Simple confirmation and upload
        confirm = QMessageBox.question(self, "Confirm Upload", f"Upload file {os.path.basename(path)}?")
        if confirm != QMessageBox.StandardButton.Yes:
            return

        success, result = self.controller.upload_file(path, uploaded_by=self.user.id)
        if success:
            QMessageBox.information(self, "Uploaded", f"File uploaded: {result.filename}")
            self.refresh_data()
        else:
            QMessageBox.critical(self, "Error", f"Upload failed: {result}")

    def download_selected(self):
        selected = self.table.currentRow()
        if selected < 0:
            return
        f = self.files[selected]
        # Choose destination folder
        dest = QFileDialog.getExistingDirectory(self, "Select Download Folder")
        if not dest:
            return
        try:
            src = f.filepath
            dest_path = os.path.join(dest, f.filename)
            Path(dest_path).write_bytes(Path(src).read_bytes())
            QMessageBox.information(self, "Downloaded", f"Saved to {dest_path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to download: {e}")

    def delete_selected(self):
        selected = self.table.currentRow()
        if selected < 0:
            return
        f = self.files[selected]
        confirm = QMessageBox.question(self, "Confirm Delete", f"Delete file {f.filename}?")
        if confirm != QMessageBox.StandardButton.Yes:
            return
        success, msg = self.controller.delete_file(f.id, requesting_user=self.user)
        if success:
            QMessageBox.information(self, "Deleted", "File deleted")
            self.refresh_data()
        else:
            QMessageBox.critical(self, "Error", msg)


if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    class MockUser:
        def __init__(self):
            self.id = 1
            self.username = 'admin'
            self.role = 'Admin'
    app = QApplication(sys.argv)
    view = FileView(MockUser())
    view.show()
    sys.exit(app.exec())