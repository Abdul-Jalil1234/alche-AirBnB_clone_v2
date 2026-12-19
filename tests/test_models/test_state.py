#!/usr/bin/python3
"""Unit tests for the State class"""
from tests.test_models.test_base_model import test_basemodel, FILE_ONLY
from models.state import State
from models.city import City
from models import storage


class test_state(test_basemodel):
    """Tests the State class"""

    def __init__(self, *args, **kwargs):
        """Sets the name and the class under test"""
        super().__init__(*args, **kwargs)
        self.name = "State"
        self.value = State

    @FILE_ONLY
    def test_name3(self):
        """name is a string"""
        new = self.value()
        self.assertEqual(type(new.name), str)

    def test_tablename(self):
        """The table name is states"""
        self.assertEqual(State.__tablename__, 'states')

    def test_name_from_kwargs(self):
        """name can be given at creation"""
        self.assertEqual(State(name="California").name, "California")

    @FILE_ONLY
    def test_cities_getter(self):
        """cities returns only the cities linked to the state"""
        state = State(name="California")
        other = State(name="Nevada")
        city = City(state_id=state.id, name="San Francisco")
        other_city = City(state_id=other.id, name="Reno")
        for obj in (state, other, city, other_city):
            storage.new(obj)
        self.assertEqual(state.cities, [city])
        self.assertEqual(other.cities, [other_city])

    @FILE_ONLY
    def test_cities_empty(self):
        """cities is an empty list for a state without city"""
        self.assertEqual(State(name="Utah").cities, [])
