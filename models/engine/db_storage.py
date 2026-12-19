#!/usr/bin/python3
"""This module defines a class to manage database storage for hbnb clone"""
from os import getenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import scoped_session, sessionmaker
from models.base_model import Base
from models.user import User
from models.state import State
from models.city import City
from models.amenity import Amenity
from models.place import Place
from models.review import Review


class DBStorage:
    """This class manages storage of hbnb models in a MySQL database"""
    __engine = None
    __session = None
    classes = [User, State, City, Amenity, Place, Review]

    def __init__(self):
        """Creates the engine linked to the MySQL database"""
        url = URL.create('mysql+mysqldb',
                         username=getenv('HBNB_MYSQL_USER'),
                         password=getenv('HBNB_MYSQL_PWD'),
                         host=getenv('HBNB_MYSQL_HOST'),
                         database=getenv('HBNB_MYSQL_DB'))
        self.__engine = create_engine(url, pool_pre_ping=True)
        if getenv('HBNB_ENV') == 'test':
            Base.metadata.drop_all(self.__engine)

    def all(self, cls=None):
        """Returns a dictionary of all objects of the class cls.

        cls can be a class or a class name; if it is None, the objects of
        every class are returned. Keys are <class-name>.<object-id>.
        """
        if cls is None:
            to_query = DBStorage.classes
        else:
            if isinstance(cls, str):
                cls = {c.__name__: c for c in DBStorage.classes}.get(cls)
            to_query = [cls] if cls in DBStorage.classes else []
        objects = {}
        for klass in to_query:
            for obj in self.__session.query(klass).all():
                objects[type(obj).__name__ + '.' + obj.id] = obj
        return objects

    def new(self, obj):
        """Adds the object to the current database session"""
        if isinstance(obj, Base):
            self.__session.add(obj)

    def save(self):
        """Commits all changes of the current database session"""
        try:
            self.__session.commit()
        except Exception:
            self.__session.rollback()
            raise

    def delete(self, obj=None):
        """Deletes obj from the current database session if not None"""
        if obj is not None and isinstance(obj, Base):
            self.__session.delete(obj)

    def reload(self):
        """Creates all tables and the current database session"""
        Base.metadata.create_all(self.__engine)
        session_factory = sessionmaker(bind=self.__engine,
                                       expire_on_commit=False)
        self.__session = scoped_session(session_factory)

    def close(self):
        """Closes the current database session"""
        self.__session.remove()
