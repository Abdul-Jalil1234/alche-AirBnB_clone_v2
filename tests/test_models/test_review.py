#!/usr/bin/python3
"""Unit tests for the Review class"""
from tests.test_models.test_base_model import test_basemodel, FILE_ONLY
from models.review import Review


class test_review(test_basemodel):
    """Tests the Review class"""

    def __init__(self, *args, **kwargs):
        """Sets the name and the class under test"""
        super().__init__(*args, **kwargs)
        self.name = "Review"
        self.value = Review

    @FILE_ONLY
    def test_place_id(self):
        """place_id is a string"""
        new = self.value()
        self.assertEqual(type(new.place_id), str)

    @FILE_ONLY
    def test_user_id(self):
        """user_id is a string"""
        new = self.value()
        self.assertEqual(type(new.user_id), str)

    @FILE_ONLY
    def test_text(self):
        """text is a string"""
        new = self.value()
        self.assertEqual(type(new.text), str)

    def test_tablename(self):
        """The table name is reviews"""
        self.assertEqual(Review.__tablename__, 'reviews')

    def test_attributes_from_kwargs(self):
        """The review attributes can be given at creation"""
        new = Review(place_id="p", user_id="u", text="Great")
        self.assertEqual((new.place_id, new.user_id, new.text),
                         ("p", "u", "Great"))
