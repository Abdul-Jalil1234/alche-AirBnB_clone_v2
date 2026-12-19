#!/usr/bin/python3
"""This module defines a base class for all models in our hbnb clone"""
import uuid
from datetime import datetime
from sqlalchemy import Column, DateTime, String
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class BaseModel:
    """A base class for all hbnb models

    Attributes:
        id (sqlalchemy.String): the unique id of the instance (primary key)
        created_at (sqlalchemy.DateTime): creation date of the instance
        updated_at (sqlalchemy.DateTime): date of the last update
    """
    id = Column(String(60), nullable=False, primary_key=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    def __init__(self, *args, **kwargs):
        """Instantiates a new model

        Args:
            args: unused
            kwargs (dict): attributes of the new instance. When it contains
                'id', 'created_at' or 'updated_at' they replace the generated
                values (dates may be given as ISO formatted strings).
        """
        self.created_at = datetime.utcnow()
        self.id = str(uuid.uuid4())
        self.updated_at = datetime.utcnow()
        for key, value in kwargs.items():
            if key == '__class__':
                continue
            if key in ('created_at', 'updated_at') and isinstance(value, str):
                value = datetime.fromisoformat(value)
            setattr(self, key, value)

    def _attributes(self):
        """Returns a copy of the attributes of the instance, without the
        internal state of SQLAlchemy (_sa_instance_state) nor the loaded
        relationships (they are objects, not data of the instance)"""
        attrs = self.__dict__.copy()
        attrs.pop('_sa_instance_state', None)
        mapper = getattr(self, '__mapper__', None)
        if mapper is not None:
            for name in mapper.relationships.keys():
                attrs.pop(name, None)
        return attrs

    def __str__(self):
        """Returns a string representation of the instance"""
        return '[{}] ({}) {}'.format(type(self).__name__, self.id,
                                     self._attributes())

    def save(self):
        """Updates updated_at with the current time and saves the instance
        in the storage"""
        from models import storage
        self.updated_at = datetime.utcnow()
        storage.new(self)
        storage.save()

    def to_dict(self):
        """Converts the instance into a dictionary (JSON friendly)

        Returns:
            dict: all the attributes of the instance, the name of its class
            under the key '__class__' and the dates in ISO format
        """
        dictionary = self._attributes()
        dictionary['__class__'] = type(self).__name__
        dictionary['created_at'] = self.created_at.isoformat()
        dictionary['updated_at'] = self.updated_at.isoformat()
        return dictionary

    def delete(self):
        """Deletes the current instance from the storage"""
        from models import storage
        storage.delete(self)
