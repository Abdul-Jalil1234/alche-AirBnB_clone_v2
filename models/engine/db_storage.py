#!/usr/bin/python3
"""This module defines the class DBStorage: the MySQL storage of the hbnb
clone, based on SQLAlchemy"""
from os import getenv
from sqlalchemy import create_engine
from sqlalchemy.orm import scoped_session, sessionmaker
from models.base_model import Base
from models.user import User
from models.state import State
from models.city import City
from models.amenity import Amenity
from models.place import Place
from models.review import Review


class DBStorage:
    """Manages the storage of the hbnb models in a MySQL database"""
    __engine = None
    __session = None
    classes = {'User': User, 'State': State, 'City': City,
               'Amenity': Amenity, 'Place': Place, 'Review': Review}

    def __init__(self):
        """Creates the engine linked to the MySQL database, using the
        environment variables HBNB_MYSQL_USER, HBNB_MYSQL_PWD,
        HBNB_MYSQL_HOST and HBNB_MYSQL_DB. All the tables are dropped when
        HBNB_ENV is equal to 'test'"""
        user = getenv('HBNB_MYSQL_USER')
        pwd = getenv('HBNB_MYSQL_PWD')
        host = getenv('HBNB_MYSQL_HOST', 'localhost')
        database = getenv('HBNB_MYSQL_DB')
        self.__engine = create_engine(
            'mysql+mysqldb://{}:{}@{}/{}'.format(user, pwd, host, database),
            pool_pre_ping=True)
        if getenv('HBNB_ENV') == 'test':
            Base.metadata.drop_all(self.__engine)

    def all(self, cls=None):
        """Queries the current database session

        Args:
            cls (class or str): optional, only the objects of this class (or
                of the class with this name) are returned. All the types of
                objects are returned when it is None.

        Returns:
            dict: <class name>.<object id> => object
        """
        if cls is None:
            to_query = list(DBStorage.classes.values())
        else:
            name = cls if isinstance(cls, str) else cls.__name__
            if name not in DBStorage.classes:
                return {}
            to_query = [DBStorage.classes[name]]
        objects = {}
        for model in to_query:
            for obj in self.__session.query(model).all():
                objects['{}.{}'.format(type(obj).__name__, obj.id)] = obj
        return objects

    def new(self, obj):
        """Adds the object to the current database session"""
        self.__session.add(obj)

    def save(self):
        """Commits all the changes of the current database session. The
        session is rolled back (and the error raised again) on failure"""
        try:
            self.__session.commit()
        except Exception:
            self.__session.rollback()
            raise

    def delete(self, obj=None):
        """Deletes obj from the current database session if it is not None"""
        if obj is None:
            return
        if obj in self.__session.new:
            self.__session.expunge(obj)
        else:
            self.__session.delete(obj)

    def reload(self):
        """Creates all the tables of the database and the current database
        session (thread-safe)"""
        Base.metadata.create_all(self.__engine)
        session_factory = sessionmaker(bind=self.__engine,
                                       expire_on_commit=False)
        self.__session = scoped_session(session_factory)

    def close(self):
        """Closes the current database session"""
        self.__session.remove()
    def close(self):
        """Call remove() on the private session attribute to end the session."""
        self.__session.remove()
