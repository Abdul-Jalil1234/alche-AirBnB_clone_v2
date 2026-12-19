#!/usr/bin/python3
"""Unit tests for the City class"""
from tests.test_models.test_base_model import test_basemodel, FILE_ONLY
from models.city import City


class test_City(test_basemodel):
    """Tests the City class"""

    def __init__(self, *args, **kwargs):
        """Sets the name and the class under test"""
        super().__init__(*args, **kwargs)
        self.name = "City"
        self.value = City

    @FILE_ONLY
    def test_state_id(self):
        """state_id is a string"""
        new = self.value()
        self.assertEqual(type(new.state_id), str)

    @FILE_ONLY
    def test_name(self):
        """name is a string"""
        new = self.value()
        self.assertEqual(type(new.name), str)

    def test_tablename(self):
        """The table name is cities"""
        self.assertEqual(City.__tablename__, 'cities')

    def test_attributes_from_kwargs(self):
        """state_id and name can be given at creation"""
        new = City(state_id="1234", name="San Jose")
        self.assertEqual((new.state_id, new.name), ("1234", "San Jose"))
