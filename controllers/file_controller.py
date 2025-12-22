import os
import shutil
import uuid
import mimetypes
from pathlib import Path
from models.file_model import FileModel

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'uploads')
# Normalize path
UPLOAD_DIR = os.path.abspath(UPLOAD_DIR)

# Ensure upload dir exists
Path(UPLOAD_DIR).mkdir(parents=True, exist_ok=True)

class FileController:
    def __init__(self):
        pass

    @staticmethod
    def _generate_stored_name(original_name):
        ext = os.path.splitext(original_name)[1]
        return f"{uuid.uuid4().hex}{ext}"

    @staticmethod
    def upload_file(source_path, uploaded_by=None, max_size=10 * 1024 * 1024, allowed_mimes=None):
        # Basic validation
        if not os.path.exists(source_path):
            return False, "Source file does not exist"

        size = os.path.getsize(source_path)
        if size > max_size:
            return False, f"File exceeds maximum allowed size of {max_size} bytes"

        mime_type, _ = mimetypes.guess_type(source_path)
        if allowed_mimes and mime_type not in allowed_mimes:
            return False, "File type not allowed"

        stored_name = FileController._generate_stored_name(os.path.basename(source_path))
        dest_path = os.path.join(UPLOAD_DIR, stored_name)

        try:
            shutil.copy2(source_path, dest_path)
        except Exception as e:
            return False, f"Failed to store file: {e}"

        # TODO: Integrate virus scanning here (clamav, etc.)

        file_rec = FileModel(
            filename=os.path.basename(source_path),
            stored_name=stored_name,
            filepath=dest_path,
            content_type=mimetypes.guess_type(source_path)[0] or 'application/octet-stream',
            size=size,
            uploaded_by=uploaded_by
        )

        if file_rec.save():
            return True, file_rec
        else:
            # cleanup
            try:
                os.remove(dest_path)
            except Exception:
                pass
            return False, "Failed to save file metadata"

    @staticmethod
    def list_files(all_files=True, user_id=None):
        if all_files:
            return FileModel.get_all()
        elif user_id:
            return FileModel.get_by_user(user_id)
        return []

    @staticmethod
    def get_file(file_id):
        return FileModel.get_by_id(file_id)

    @staticmethod
    def delete_file(file_id, requesting_user=None):
        f = FileModel.get_by_id(file_id)
        if not f:
            return False, "File not found"
        # Simple permission: allow if admin or owner
        if requesting_user and requesting_user.role != 'Admin' and requesting_user.id != f.uploaded_by:
            return False, "Permission denied"
        if f.delete():
            return True, "Deleted"
        return False, "Failed to delete"
