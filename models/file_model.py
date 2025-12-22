import os
import mimetypes
from datetime import datetime
from config.database import db

class FileModel:
    def __init__(self, id=None, filename=None, stored_name=None, filepath=None, content_type=None, size=None, uploaded_at=None, uploaded_by=None, **kwargs):
        self.id = id
        self.filename = filename
        self.stored_name = stored_name
        self.filepath = filepath
        self.content_type = content_type
        self.size = size
        self.uploaded_at = uploaded_at
        self.uploaded_by = uploaded_by

    def save(self):
        try:
            conn = db.get_connection()
            cursor = conn.cursor()
            if self.id:
                query = """
                    UPDATE files SET filename=%s, stored_name=%s, filepath=%s, content_type=%s, size=%s, uploaded_by=%s WHERE id=%s
                """
                cursor.execute(query, (self.filename, self.stored_name, self.filepath, self.content_type, self.size, self.uploaded_by, self.id))
            else:
                query = "INSERT INTO files (filename, stored_name, filepath, content_type, size, uploaded_at, uploaded_by) VALUES (%s, %s, %s, %s, %s, %s, %s)"
                cursor.execute(query, (self.filename, self.stored_name, self.filepath, self.content_type, self.size, datetime.now(), self.uploaded_by))
                self.id = cursor.lastrowid
            conn.commit()
            cursor.close()
            return True
        except Exception as e:
            print(f"Error saving file record: {e}")
            return False

    @staticmethod
    def get_by_id(file_id):
        try:
            conn = db.get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM files WHERE id = %s", (file_id,))
            row = cursor.fetchone()
            cursor.close()
            if row:
                return FileModel(**row)
            return None
        except Exception as e:
            print(f"Error fetching file: {e}")
            return None

    @staticmethod
    def get_all():
        try:
            conn = db.get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM files ORDER BY uploaded_at DESC")
            rows = cursor.fetchall()
            cursor.close()
            return [FileModel(**r) for r in rows]
        except Exception as e:
            print(f"Error fetching files: {e}")
            return []

    @staticmethod
    def get_by_user(user_id):
        try:
            conn = db.get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM files WHERE uploaded_by = %s ORDER BY uploaded_at DESC", (user_id,))
            rows = cursor.fetchall()
            cursor.close()
            return [FileModel(**r) for r in rows]
        except Exception as e:
            print(f"Error fetching files for user: {e}")
            return []

    def delete(self):
        try:
            # remove file from disk if exists
            if self.filepath and os.path.exists(self.filepath):
                try:
                    os.remove(self.filepath)
                except Exception as e:
                    print(f"Warning: failed to remove file from disk: {e}")

            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM files WHERE id = %s", (self.id,))
            conn.commit()
            cursor.close()
            return True
        except Exception as e:
            print(f"Error deleting file: {e}")
            return False
