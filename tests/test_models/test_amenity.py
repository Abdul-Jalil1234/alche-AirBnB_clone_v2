#!/usr/bin/python3
"""Unit tests for the Amenity class"""
from tests.test_models.test_base_model import test_basemodel, FILE_ONLY
from models.amenity import Amenity


class test_Amenity(test_basemodel):
    """Tests the Amenity class"""

    def __init__(self, *args, **kwargs):
        """Sets the name and the class under test"""
        super().__init__(*args, **kwargs)
        self.name = "Amenity"
        self.value = Amenity

    @FILE_ONLY
    def test_name2(self):
        """name is a string"""
        new = self.value()
        self.assertEqual(type(new.name), str)

    def test_tablename(self):
        """The table name is amenities"""
        self.assertEqual(Amenity.__tablename__, 'amenities')

    def test_name_from_kwargs(self):
        """name can be given at creation"""
        self.assertEqual(Amenity(name="Wifi").name, "Wifi")
