import json
import os
from filelock import FileLock  # ✅ fixed typo

DATA_PATH = os.path.join("data", "records.json")
LOCK_PATH = f"{DATA_PATH}.lock"

class JSONFileHandler:
    def __init__(self, file_path: str = DATA_PATH):
        self.file_path = file_path
        self.lock = FileLock(LOCK_PATH, timeout=5)

    def read(self):
        """Read JSON file safely"""
        with self.lock:
            if not os.path.exists(self.file_path):
                return []
            with open(self.file_path, "r", encoding="utf-8") as f:
                try:
                    return json.load(f)
                except json.JSONDecodeError:
                    return []

    def write(self, data):
        """Write to JSON file safely"""
        with self.lock:
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4)

    def append(self, record):
        """Add a new record"""
        data = self.read()
        data.append(record)
        self.write(data)

    def update(self, record_id, updated_record):
        """Update existing record"""
        data = self.read()
        for i, item in enumerate(data):
            if item.get("id") == record_id:
                data[i].update(updated_record)
                self.write(data)
                return True
        return False

    def delete(self, record_id):
        """Delete a record"""
        data = self.read()
        new_data = [item for item in data if item.get("id") != record_id]
        if len(new_data) == len(data):
            return False
        self.write(new_data)
        return True
