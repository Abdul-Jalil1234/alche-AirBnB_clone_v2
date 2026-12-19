#!/usr/bin/python3
"""Unit tests for the BaseModel class (shared by every model test)"""
from models.base_model import BaseModel
from models import storage
import unittest
import datetime
import json
import os

FILE_ONLY = unittest.skipIf(os.getenv('HBNB_TYPE_STORAGE') == 'db',
                            'only relevant for FileStorage')
DB_ONLY = unittest.skipUnless(os.getenv('HBNB_TYPE_STORAGE') == 'db',
                              'only relevant for DBStorage')


class test_basemodel(unittest.TestCase):
    """Tests the BaseModel class and the behaviour inherited from it"""

    def __init__(self, *args, **kwargs):
        """Sets the name and the class under test"""
        super().__init__(*args, **kwargs)
        self.name = 'BaseModel'
        self.value = BaseModel

    def setUp(self):
        """Starts every test without any previous file storage object"""
        if os.getenv('HBNB_TYPE_STORAGE') != 'db':
            storage.all().clear()

    def tearDown(self):
        """Removes the storage file created by a test"""
        try:
            os.remove('file.json')
        except OSError:
            pass

    def test_default(self):
        """An instance can be created without arguments"""
        i = self.value()
        self.assertEqual(type(i), self.value)

    def test_kwargs(self):
        """An instance can be recreated from a dictionary"""
        i = self.value()
        copy = i.to_dict()
        new = self.value(**copy)
        self.assertFalse(new is i)
        self.assertEqual(new.id, i.id)

    def test_kwargs_int(self):
        """A dictionary with a non string key is refused"""
        i = self.value()
        copy = i.to_dict()
        copy.update({1: 2})
        with self.assertRaises(TypeError):
            self.value(**copy)

    @FILE_ONLY
    def test_save(self):
        """Saving writes the instance to the storage file"""
        i = self.value()
        i.save()
        key = self.name + "." + i.id
        with open('file.json', 'r') as f:
            j = json.load(f)
            self.assertEqual(j[key], i.to_dict())

    @FILE_ONLY
    def test_save_adds_to_storage(self):
        """The instance is added to storage by save, not by __init__"""
        i = self.value()
        key = self.name + "." + i.id
        self.assertNotIn(key, storage.all())
        i.save()
        self.assertIn(key, storage.all())

    def test_str(self):
        """The string representation shows class, id and attributes"""
        i = self.value()
        attrs = i.__dict__.copy()
        attrs.pop('_sa_instance_state', None)
        self.assertEqual(str(i), '[{}] ({}) {}'.format(self.name, i.id,
                                                       attrs))

    def test_str_hides_sqlalchemy_state(self):
        """The SQLAlchemy internal state never appears in the string"""
        self.assertNotIn('_sa_instance_state', str(self.value()))

    def test_todict(self):
        """to_dict is stable between two calls"""
        i = self.value()
        n = i.to_dict()
        self.assertEqual(i.to_dict(), n)

    def test_todict_class_and_dates(self):
        """to_dict has the class name and ISO formatted dates"""
        n = self.value().to_dict()
        self.assertEqual(n['__class__'], self.name)
        self.assertEqual(type(n['created_at']), str)
        self.assertEqual(type(n['updated_at']), str)
        datetime.datetime.fromisoformat(n['created_at'])

    def test_todict_without_sqlalchemy_state(self):
        """to_dict never returns the _sa_instance_state key"""
        self.assertNotIn('_sa_instance_state', self.value().to_dict())

    def test_kwargs_none(self):
        """A dictionary with a None key is refused"""
        n = {None: None}
        with self.assertRaises(TypeError):
            self.value(**n)

    def test_kwargs_one(self):
        """Any key of the kwargs becomes an instance attribute"""
        n = {'Name': 'test'}
        new = self.value(**n)
        self.assertEqual(new.Name, 'test')
        self.assertEqual(type(new.id), str)

    def test_kwargs_keep_existing_id(self):
        """An id given in the kwargs is kept"""
        new = self.value(id='my-id')
        self.assertEqual(new.id, 'my-id')

    def test_kwargs_ignore_class_key(self):
        """The __class__ key of a dictionary is not an attribute"""
        new = self.value(**self.value().to_dict())
        self.assertFalse('__class__' in new.__dict__)

    def test_kwargs_dates_are_datetimes(self):
        """ISO strings given in the kwargs are converted to datetimes"""
        new = self.value(**self.value().to_dict())
        self.assertEqual(type(new.created_at), datetime.datetime)
        self.assertEqual(type(new.updated_at), datetime.datetime)

    def test_id(self):
        """The id is a string"""
        new = self.value()
        self.assertEqual(type(new.id), str)

    def test_unique_ids(self):
        """Two instances never share an id"""
        self.assertNotEqual(self.value().id, self.value().id)

    def test_created_at(self):
        """created_at is a datetime"""
        new = self.value()
        self.assertEqual(type(new.created_at), datetime.datetime)

    def test_updated_at(self):
        """updated_at is a datetime and survives a to_dict round trip"""
        new = self.value()
        self.assertEqual(type(new.updated_at), datetime.datetime)
        n = new.to_dict()
        new2 = self.value(**n)
        self.assertEqual(new2.updated_at, new.updated_at)

    def test_save_updates_updated_at(self):
        """save moves updated_at forward"""
        new = self.value()
        before = new.updated_at
        if os.getenv('HBNB_TYPE_STORAGE') == 'db':
            self.skipTest('saving a model needs valid database values')
        new.save()
        self.assertTrue(new.updated_at > before)

    @FILE_ONLY
    def test_delete(self):
        """delete removes the instance from storage"""
        new = self.value()
        new.save()
        key = self.name + "." + new.id
        new.delete()
        self.assertNotIn(key, storage.all())

    def test_has_delete_method(self):
        """Every model has a public delete method"""
        self.assertTrue(callable(getattr(self.value, 'delete', None)))
