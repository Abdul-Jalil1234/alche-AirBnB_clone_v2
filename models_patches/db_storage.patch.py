# Add this method to the DBStorage class in models/engine/db_storage.py
# (the session must be created with scoped_session(sessionmaker(...)) in reload())

    def close(self):
        """Call remove() on the private session attribute to end the session."""
        self.__session.remove()
