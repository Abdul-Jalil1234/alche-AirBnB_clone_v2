#!/usr/bin/python3
"""Unit tests for the User class"""
from tests.test_models.test_base_model import test_basemodel, FILE_ONLY
from models.user import User


class test_User(test_basemodel):
    """Tests the User class"""

    def __init__(self, *args, **kwargs):
        """Sets the name and the class under test"""
        super().__init__(*args, **kwargs)
        self.name = "User"
        self.value = User

    @FILE_ONLY
    def test_first_name(self):
        """first_name is a string"""
        new = self.value()
        self.assertEqual(type(new.first_name), str)

    @FILE_ONLY
    def test_last_name(self):
        """last_name is a string"""
        new = self.value()
        self.assertEqual(type(new.last_name), str)

    @FILE_ONLY
    def test_email(self):
        """email is a string"""
        new = self.value()
        self.assertEqual(type(new.email), str)

    @FILE_ONLY
    def test_password(self):
        """password is a string"""
        new = self.value()
        self.assertEqual(type(new.password), str)

    def test_tablename(self):
        """The table name is users"""
        self.assertEqual(User.__tablename__, 'users')

    def test_attributes_from_kwargs(self):
        """The user attributes can be given at creation"""
        new = User(email="a@b.c", password="pwd", first_name="Abdul",
                   last_name="Jalil")
        self.assertEqual((new.email, new.password), ("a@b.c", "pwd"))
        self.assertEqual((new.first_name, new.last_name), ("Abdul", "Jalil"))
