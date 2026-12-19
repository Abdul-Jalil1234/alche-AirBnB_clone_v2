#!/usr/bin/python3
"""This module defines a class to manage file storage for hbnb clone"""
import json


class FileStorage:
    """This class manages storage of hbnb models in JSON format"""
    __file_path = 'file.json'
    __objects = {}

    def all(self, cls=None):
        """Returns a dictionary of models currently in storage.

        If cls (a class or a class name) is given, only the objects of
        that class are returned.
        """
        if cls is None:
            return FileStorage.__objects
        if isinstance(cls, str):
            return {key: obj for key, obj in FileStorage.__objects.items()
                    if type(obj).__name__ == cls}
        return {key: obj for key, obj in FileStorage.__objects.items()
                if type(obj) is cls}

    def new(self, obj):
        """Adds new object to storage dictionary"""
        if obj is not None:
            key = type(obj).__name__ + '.' + obj.id
            FileStorage.__objects[key] = obj

    def save(self):
        """Saves storage dictionary to file"""
        with open(FileStorage.__file_path, 'w') as f:
            temp = {}
            for key, val in FileStorage.__objects.items():
                temp[key] = val.to_dict()
            json.dump(temp, f)

    def delete(self, obj=None):
        """Deletes obj from the storage dictionary if it is inside"""
        if obj is None:
            return
        key = type(obj).__name__ + '.' + obj.id
        if key in FileStorage.__objects:
            del FileStorage.__objects[key]

    def reload(self):
        """Loads storage dictionary from file"""
        from models.base_model import BaseModel
        from models.user import User
        from models.place import Place
        from models.state import State
        from models.city import City
        from models.amenity import Amenity
        from models.review import Review

        classes = {
                    'BaseModel': BaseModel, 'User': User, 'Place': Place,
                    'State': State, 'City': City, 'Amenity': Amenity,
                    'Review': Review
                  }
        try:
            with open(FileStorage.__file_path, 'r') as f:
                temp = json.load(f)
            for key, val in temp.items():
                FileStorage.__objects[key] = classes[val['__class__']](**val)
        except FileNotFoundError:
            pass

    def close(self):
        """Reloads the storage, to mirror DBStorage.close()"""
        self.reload()
