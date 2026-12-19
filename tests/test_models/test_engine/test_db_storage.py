#!/usr/bin/python3
"""Unit tests for the DBStorage class (MySQL), run with HBNB_TYPE_STORAGE=db

The state of the database is always checked with MySQLdb, never with
SQLAlchemy, so the tests do not depend on the system they are validating.
"""
import os
import unittest
from datetime import datetime
from sqlalchemy.exc import IntegrityError
from models.base_model import BaseModel
from models.user import User
from models.state import State
from models.city import City
from models.amenity import Amenity
from models.place import Place
from models.review import Review
from models import storage

try:
    import MySQLdb
except ImportError:  # only needed when HBNB_TYPE_STORAGE is db
    MySQLdb = None

DB_ONLY = unittest.skipUnless(os.getenv('HBNB_TYPE_STORAGE') == 'db',
                              'only relevant for DBStorage')
TABLES = ['place_amenity', 'reviews', 'places', 'amenities', 'cities',
          'states', 'users']


def connect():
    """Returns a new MySQLdb connection to the database under test"""
    return MySQLdb.connect(host=os.getenv('HBNB_MYSQL_HOST'),
                           user=os.getenv('HBNB_MYSQL_USER'),
                           passwd=os.getenv('HBNB_MYSQL_PWD'),
                           db=os.getenv('HBNB_MYSQL_DB'))


def query(sql, args=()):
    """Runs a SQL query with MySQLdb and returns all the rows"""
    db = connect()
    try:
        cursor = db.cursor()
        cursor.execute(sql, args)
        rows = cursor.fetchall()
        db.commit()
        return rows
    finally:
        db.close()


def count(table):
    """Returns the number of rows of a table"""
    return query("SELECT COUNT(*) FROM {}".format(table))[0][0]


def clean_database():
    """Empties every table and starts with a fresh session"""
    db = connect()
    cursor = db.cursor()
    cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
    for table in TABLES:
        cursor.execute("DELETE FROM {}".format(table))
    cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
    db.commit()
    db.close()
    storage.close()


@DB_ONLY
class test_dbStorage(unittest.TestCase):
    """Tests the DBStorage class"""

    def setUp(self):
        """Starts every test with empty tables"""
        clean_database()

    def tearDown(self):
        """Leaves the tables empty"""
        clean_database()

    def make_place(self):
        """Saves a state, a city, a user and a place and returns them"""
        state = State(name="California")
        state.save()
        city = City(state_id=state.id, name="San Francisco")
        city.save()
        user = User(email="john@snow.com", password="johnpwd")
        user.save()
        place = Place(user_id=user.id, city_id=city.id, name="House 1")
        place.save()
        return state, city, user, place

    def test_storage_type(self):
        """The storage is a DBStorage when HBNB_TYPE_STORAGE is db"""
        from models.engine.db_storage import DBStorage
        self.assertEqual(type(storage), DBStorage)

    def test_all_returns_dict(self):
        """all returns a dictionary"""
        self.assertIsInstance(storage.all(), dict)

    def test_all_empty(self):
        """all is empty on an empty database"""
        self.assertEqual(storage.all(), {})

    def test_all_key_format(self):
        """Keys are <class-name>.<object-id>"""
        state = State(name="California")
        state.save()
        self.assertEqual(list(storage.all()), ['State.' + state.id])

    def test_all_with_class(self):
        """all(cls) only returns the objects of the class cls"""
        state, city, user, place = self.make_place()
        self.assertEqual(list(storage.all(State).values()), [state])
        self.assertEqual(list(storage.all(City).values()), [city])
        self.assertEqual(list(storage.all(User).values()), [user])
        self.assertEqual(list(storage.all(Place).values()), [place])

    def test_all_with_class_name(self):
        """all accepts the class name too"""
        state = State(name="California")
        state.save()
        self.assertEqual(list(storage.all('State').values()), [state])

    def test_all_without_class(self):
        """all() returns the objects of every class"""
        state, city, user, place = self.make_place()
        self.assertEqual(len(storage.all()), 4)
        for obj in (state, city, user, place):
            self.assertIn(type(obj).__name__ + '.' + obj.id, storage.all())

    def test_all_unmapped_class(self):
        """all(BaseModel) is empty since BaseModel has no table"""
        self.make_place()
        self.assertEqual(storage.all(BaseModel), {})

    def test_new_does_not_commit(self):
        """new only adds the object to the session"""
        state = State(name="California")
        storage.new(state)
        self.assertEqual(count('states'), 0)

    def test_save_adds_a_row(self):
        """save commits the new object: +1 row in the table"""
        before = count('states')
        state = State(name="California")
        storage.new(state)
        storage.save()
        self.assertEqual(count('states'), before + 1)
        row = query("SELECT id, name FROM states")[0]
        self.assertEqual(row, (state.id, "California"))

    def test_model_save_adds_a_row(self):
        """BaseModel.save adds the object to the database"""
        State(name="Nevada").save()
        self.assertEqual(count('states'), 1)

    def test_save_stores_dates(self):
        """created_at and updated_at are stored as datetimes"""
        State(name="Nevada").save()
        row = query("SELECT created_at, updated_at FROM states")[0]
        created, updated = row
        self.assertIsInstance(created, datetime)
        self.assertIsInstance(updated, datetime)

    def test_delete(self):
        """delete removes the row once saved"""
        state = State(name="California")
        state.save()
        storage.delete(state)
        storage.save()
        self.assertEqual(count('states'), 0)

    def test_model_delete(self):
        """BaseModel.delete removes the object from the database"""
        state = State(name="California")
        state.save()
        state.delete()
        storage.save()
        self.assertEqual(count('states'), 0)

    def test_delete_none(self):
        """delete(None) does nothing"""
        State(name="California").save()
        storage.delete(None)
        storage.save()
        self.assertEqual(count('states'), 1)

    def test_delete_keeps_other_rows(self):
        """delete only removes the given object"""
        first = State(name="California")
        first.save()
        State(name="Nevada").save()
        first.delete()
        storage.save()
        self.assertEqual(query("SELECT name FROM states"), (("Nevada",),))

    def test_reload_creates_tables(self):
        """reload creates the tables again after they were dropped"""
        db = connect()
        db.cursor().execute("DROP TABLE place_amenity")
        db.close()
        storage.reload()
        self.assertEqual(count('place_amenity'), 0)

    def test_not_null_column(self):
        """A City without name is refused and the session still works"""
        state = State(name="California")
        state.save()
        with self.assertRaises(IntegrityError):
            City(state_id=state.id).save()
        City(state_id=state.id, name="Fresno").save()
        self.assertEqual(count('cities'), 1)

    def test_foreign_key(self):
        """A City needs an existing state"""
        with self.assertRaises(IntegrityError):
            City(state_id="unknown", name="Nowhere").save()

    def test_place_defaults(self):
        """Place number columns default to 0 and others to NULL"""
        self.make_place()
        row = query("SELECT description, number_rooms, number_bathrooms, "
                    "max_guest, price_by_night, latitude, longitude "
                    "FROM places")[0]
        self.assertEqual(row, (None, 0, 0, 0, 0, None, None))

    def test_user_optional_names(self):
        """first_name and last_name can be NULL"""
        User(email="a@b.c", password="pwd").save()
        row = query("SELECT first_name, last_name FROM users")[0]
        self.assertEqual(row, (None, None))

    def test_state_cities_relationship(self):
        """state.cities lists the cities and city.state is the state"""
        state, city, user, place = self.make_place()
        self.assertEqual(state.cities, [city])
        self.assertIs(city.state, state)

    def test_state_delete_cascades(self):
        """Deleting a State deletes its cities and their places"""
        state, city, user, place = self.make_place()
        state.delete()
        storage.save()
        self.assertEqual(count('states'), 0)
        self.assertEqual(count('cities'), 0)
        self.assertEqual(count('places'), 0)
        self.assertEqual(count('users'), 1)

    def test_city_places_relationship(self):
        """city.places lists the places, place.cities is the city"""
        state, city, user, place = self.make_place()
        self.assertEqual(city.places, [place])
        self.assertIs(place.cities, city)

    def test_user_places_relationship(self):
        """user.places lists the places, place.user is the user"""
        state, city, user, place = self.make_place()
        self.assertEqual(user.places, [place])
        self.assertIs(place.user, user)

    def test_user_delete_cascades(self):
        """Deleting a User deletes its places and reviews"""
        state, city, user, place = self.make_place()
        other = User(email="bob@hbtn.io", password="bobpwd")
        other.save()
        Review(place_id=place.id, user_id=other.id, text="Nice").save()
        Review(place_id=place.id, user_id=user.id, text="Mine").save()
        user.delete()
        storage.save()
        self.assertEqual(count('users'), 1)
        self.assertEqual(count('places'), 0)
        self.assertEqual(count('reviews'), 0)

    def test_place_reviews_relationship(self):
        """place.reviews lists the reviews, review.place is the place"""
        state, city, user, place = self.make_place()
        review = Review(place_id=place.id, user_id=user.id, text="Nice")
        review.save()
        self.assertEqual(place.reviews, [review])
        self.assertIs(review.place, place)
        self.assertIs(review.user, user)

    def test_place_delete_cascades_to_reviews(self):
        """Deleting a Place deletes its reviews"""
        state, city, user, place = self.make_place()
        Review(place_id=place.id, user_id=user.id, text="Nice").save()
        place.delete()
        storage.save()
        self.assertEqual(count('places'), 0)
        self.assertEqual(count('reviews'), 0)
        self.assertEqual(count('users'), 1)

    def test_place_amenity_many_to_many(self):
        """Places and amenities are linked through place_amenity"""
        state, city, user, place_1 = self.make_place()
        place_2 = Place(user_id=user.id, city_id=city.id, name="House 2")
        place_2.save()
        wifi = Amenity(name="Wifi")
        wifi.save()
        cable = Amenity(name="Cable")
        cable.save()
        oven = Amenity(name="Oven")
        oven.save()
        place_1.amenities.append(wifi)
        place_1.amenities.append(cable)
        place_2.amenities.append(wifi)
        place_2.amenities.append(cable)
        place_2.amenities.append(oven)
        storage.save()
        self.assertEqual(count('place_amenity'), 5)
        self.assertEqual(count('amenities'), 3)
        self.assertEqual(sorted(a.name for a in place_2.amenities),
                         ["Cable", "Oven", "Wifi"])
        self.assertEqual(sorted(p.name for p in wifi.place_amenities),
                         ["House 1", "House 2"])

    def test_place_delete_keeps_amenities(self):
        """Deleting a Place removes its links but not the amenities"""
        state, city, user, place = self.make_place()
        wifi = Amenity(name="Wifi")
        wifi.save()
        place.amenities.append(wifi)
        storage.save()
        place.delete()
        storage.save()
        self.assertEqual(count('place_amenity'), 0)
        self.assertEqual(count('amenities'), 1)

    def test_column_types(self):
        """The columns have the types and sizes of the specification"""
        sql = ("SELECT COLUMN_TYPE, IS_NULLABLE FROM "
               "information_schema.COLUMNS WHERE TABLE_SCHEMA = %s AND "
               "TABLE_NAME = %s AND COLUMN_NAME = %s")
        expected = [
            ('states', 'id', 'varchar(60)', 'NO'),
            ('states', 'name', 'varchar(128)', 'NO'),
            ('states', 'created_at', 'datetime', 'NO'),
            ('states', 'updated_at', 'datetime', 'NO'),
            ('cities', 'state_id', 'varchar(60)', 'NO'),
            ('users', 'email', 'varchar(128)', 'NO'),
            ('users', 'first_name', 'varchar(128)', 'YES'),
            ('places', 'description', 'varchar(1024)', 'YES'),
            ('places', 'number_rooms', 'int', 'NO'),
            ('places', 'latitude', 'float', 'YES'),
            ('reviews', 'text', 'varchar(1024)', 'NO'),
            ('amenities', 'name', 'varchar(128)', 'NO'),
            ('place_amenity', 'place_id', 'varchar(60)', 'NO'),
            ('place_amenity', 'amenity_id', 'varchar(60)', 'NO'),
        ]
        for table, column, col_type, nullable in expected:
            rows = query(sql, (os.getenv('HBNB_MYSQL_DB'), table, column))
            self.assertEqual(rows, ((col_type, nullable),),
                             "{}.{}".format(table, column))
