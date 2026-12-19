#!/usr/bin/python3
"""Unit tests for the Place class"""
from tests.test_models.test_base_model import test_basemodel, FILE_ONLY
from models.place import Place
from models.amenity import Amenity
from models.review import Review
from models import storage


class test_Place(test_basemodel):
    """Tests the Place class"""

    def __init__(self, *args, **kwargs):
        """Sets the name and the class under test"""
        super().__init__(*args, **kwargs)
        self.name = "Place"
        self.value = Place

    @FILE_ONLY
    def test_city_id(self):
        """city_id is a string"""
        new = self.value()
        self.assertEqual(type(new.city_id), str)

    @FILE_ONLY
    def test_user_id(self):
        """user_id is a string"""
        new = self.value()
        self.assertEqual(type(new.user_id), str)

    @FILE_ONLY
    def test_name(self):
        """name is a string"""
        new = self.value()
        self.assertEqual(type(new.name), str)

    @FILE_ONLY
    def test_description(self):
        """description is a string"""
        new = self.value()
        self.assertEqual(type(new.description), str)

    @FILE_ONLY
    def test_number_rooms(self):
        """number_rooms is an int"""
        new = self.value()
        self.assertEqual(type(new.number_rooms), int)

    @FILE_ONLY
    def test_number_bathrooms(self):
        """number_bathrooms is an int"""
        new = self.value()
        self.assertEqual(type(new.number_bathrooms), int)

    @FILE_ONLY
    def test_max_guest(self):
        """max_guest is an int"""
        new = self.value()
        self.assertEqual(type(new.max_guest), int)

    @FILE_ONLY
    def test_price_by_night(self):
        """price_by_night is an int"""
        new = self.value()
        self.assertEqual(type(new.price_by_night), int)

    @FILE_ONLY
    def test_latitude(self):
        """latitude is a float"""
        new = self.value()
        self.assertEqual(type(new.latitude), float)

    @FILE_ONLY
    def test_longitude(self):
        """longitude is a float"""
        new = self.value()
        self.assertEqual(type(new.longitude), float)

    @FILE_ONLY
    def test_amenity_ids(self):
        """amenity_ids is a list"""
        new = self.value()
        self.assertEqual(type(new.amenity_ids), list)

    def test_tablename(self):
        """The table name is places"""
        self.assertEqual(Place.__tablename__, 'places')

    @FILE_ONLY
    def test_reviews_getter(self):
        """reviews returns only the reviews linked to the place"""
        place = Place(name="House 1")
        other = Place(name="House 2")
        review = Review(place_id=place.id, text="Nice")
        other_review = Review(place_id=other.id, text="Small")
        for obj in (place, other, review, other_review):
            storage.new(obj)
        self.assertEqual(place.reviews, [review])
        self.assertEqual(other.reviews, [other_review])

    @FILE_ONLY
    def test_amenities_setter_and_getter(self):
        """Setting amenities links an Amenity, the getter lists them"""
        place = Place(name="House 1")
        wifi = Amenity(name="Wifi")
        oven = Amenity(name="Oven")
        for obj in (place, wifi, oven):
            storage.new(obj)
        place.amenities = wifi
        place.amenities = oven
        self.assertEqual(place.amenity_ids, [wifi.id, oven.id])
        self.assertEqual(sorted(a.name for a in place.amenities),
                         ["Oven", "Wifi"])

    @FILE_ONLY
    def test_amenities_setter_ignores_other_types(self):
        """Only Amenity objects can be added to amenities"""
        place = Place(name="House 1")
        place.amenities = "not an amenity"
        place.amenities = Place(name="House 2")
        self.assertEqual(place.amenity_ids, [])

    @FILE_ONLY
    def test_amenities_setter_no_duplicate(self):
        """The same Amenity is linked only once"""
        place = Place(name="House 1")
        wifi = Amenity(name="Wifi")
        place.amenities = wifi
        place.amenities = wifi
        self.assertEqual(place.amenity_ids, [wifi.id])

    @FILE_ONLY
    def test_amenity_ids_not_shared(self):
        """Two places never share their amenity_ids list"""
        first = Place(name="House 1")
        second = Place(name="House 2")
        first.amenities = Amenity(name="Wifi")
        self.assertEqual(second.amenity_ids, [])
