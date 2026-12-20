#!/usr/bin/python3
""" State Module for HBNB project """
from os import getenv
from sqlalchemy import Column, String
from sqlalchemy.orm import relationship
from models.base_model import BaseModel, Base


class State(BaseModel, Base):
    """ State class """
    if getenv('HBNB_TYPE_STORAGE') == 'db':
        __tablename__ = 'states'
        name = Column(String(128), nullable=False)
        cities = relationship('City', backref='state',
                              cascade='all, delete')
    else:
        __abstract__ = True
        name = ""

        @property
        def cities(self):
            """Getter of the FileStorage relationship State - City

            Returns:
                list: the City instances with state_id equal to State.id
            """
            from models import storage
            from models.city import City
            return [city for city in storage.all().values()
                    if isinstance(city, City) and city.state_id == self.id]
