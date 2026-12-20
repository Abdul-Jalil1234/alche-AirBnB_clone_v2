# Add this method to the FileStorage class in models/engine/file_storage.py

    def close(self):
        """Call reload() to deserialize the JSON file to objects."""
        self.reload()
