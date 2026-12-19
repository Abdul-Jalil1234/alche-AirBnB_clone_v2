#!/usr/bin/python3
"""Unit tests for the FileStorage class"""
import os
import unittest
from models.base_model import BaseModel
from models.state import State
from models.city import City
from models import storage

FILE_ONLY = unittest.skipIf(os.getenv('HBNB_TYPE_STORAGE') == 'db',
                            'only relevant for FileStorage')


@FILE_ONLY
class test_fileStorage(unittest.TestCase):
    """Class to test the file storage method"""

    def setUp(self):
        """Set up test environment"""
        del_list = []
        for key in storage._FileStorage__objects.keys():
            del_list.append(key)
        for key in del_list:
            del storage._FileStorage__objects[key]

    def tearDown(self):
        """Remove storage file at end of tests"""
        try:
            os.remove('file.json')
        except OSError:
            pass

    def test_obj_list_empty(self):
        """__objects is initially empty"""
        self.assertEqual(len(storage.all()), 0)

    def test_new(self):
        """New object is correctly added to __objects"""
        new = BaseModel()
        storage.new(new)
        self.assertTrue(storage.all()['BaseModel.' + new.id] is new)

    def test_new_none(self):
        """Adding None to the storage does nothing"""
        storage.new(None)
        self.assertEqual(len(storage.all()), 0)

    def test_all(self):
        """__objects is properly returned"""
        new = BaseModel()
        storage.new(new)
        temp = storage.all()
        self.assertIsInstance(temp, dict)
        self.assertEqual(len(temp), 1)

    def test_all_without_class_returns_everything(self):
        """all() without cls returns the objects of every class"""
        storage.new(State(name="California"))
        storage.new(City(name="San Jose"))
        self.assertEqual(len(storage.all()), 2)

    def test_all_with_class(self):
        """all(cls) only returns the objects of the class cls"""
        state = State(name="California")
        storage.new(state)
        storage.new(City(name="San Jose"))
        result = storage.all(State)
        self.assertEqual(result, {'State.' + state.id: state})

    def test_all_with_class_name(self):
        """all accepts the class name too"""
        city = City(name="San Jose")
        storage.new(city)
        storage.new(State(name="California"))
        self.assertEqual(storage.all('City'), {'City.' + city.id: city})

    def test_all_with_class_without_object(self):
        """all(cls) is empty when there is no object of that class"""
        storage.new(BaseModel())
        self.assertEqual(storage.all(State), {})

    def test_base_model_instantiation(self):
        """File is not created on BaseModel instantiation"""
        BaseModel()
        self.assertFalse(os.path.exists('file.json'))

    def test_empty(self):
        """Data is saved to file"""
        new = BaseModel()
        thing = new.to_dict()
        new.save()
        BaseModel(**thing)
        self.assertNotEqual(os.path.getsize('file.json'), 0)

    def test_save(self):
        """FileStorage save method"""
        new = BaseModel()
        storage.new(new)
        storage.save()
        self.assertTrue(os.path.exists('file.json'))

    def test_reload(self):
        """Storage file is successfully loaded to __objects"""
        new = BaseModel()
        new.save()
        storage.all().clear()
        storage.reload()
        loaded = storage.all()['BaseModel.' + new.id]
        self.assertEqual(new.to_dict()['id'], loaded.to_dict()['id'])
        self.assertFalse(new is loaded)

    def test_reload_other_classes(self):
        """reload recreates objects with the right class"""
        state = State(name="California")
        state.save()
        storage.all().clear()
        storage.reload()
        loaded = storage.all()['State.' + state.id]
        self.assertIsInstance(loaded, State)
        self.assertEqual(loaded.name, "California")

    def test_reload_empty(self):
        """Load from an empty file"""
        with open('file.json', 'w'):
            pass
        with self.assertRaises(ValueError):
            storage.reload()

    def test_reload_from_nonexistent(self):
        """Nothing happens if file does not exist"""
        self.assertEqual(storage.reload(), None)

    def test_base_model_save(self):
        """BaseModel save method calls storage save"""
        new = BaseModel()
        new.save()
        self.assertTrue(os.path.exists('file.json'))

    def test_delete(self):
        """delete removes the object from __objects"""
        state = State(name="California")
        storage.new(state)
        storage.delete(state)
        self.assertEqual(storage.all(), {})

    def test_delete_only_given_object(self):
        """delete keeps the other objects"""
        first = State(name="California")
        second = State(name="Nevada")
        storage.new(first)
        storage.new(second)
        storage.delete(first)
        self.assertEqual(storage.all(), {'State.' + second.id: second})

    def test_delete_none(self):
        """delete(None) does nothing"""
        storage.new(State(name="California"))
        storage.delete()
        storage.delete(None)
        self.assertEqual(len(storage.all()), 1)

    def test_delete_object_not_in_storage(self):
        """delete of an unknown object does nothing"""
        storage.new(State(name="California"))
        storage.delete(State(name="Nevada"))
        self.assertEqual(len(storage.all()), 1)

    def test_delete_then_save(self):
        """A deleted object is not written to the file"""
        state = State(name="California")
        state.save()
        state.delete()
        storage.save()
        storage.all().clear()
        storage.reload()
        self.assertEqual(storage.all(), {})

    def test_type_path(self):
        """Confirm __file_path is string"""
        self.assertEqual(type(storage._FileStorage__file_path), str)

    def test_type_objects(self):
        """Confirm __objects is a dict"""
        self.assertEqual(type(storage.all()), dict)

    def test_key_format(self):
        """Key is properly formatted"""
        new = BaseModel()
        storage.new(new)
        _id = new.to_dict()['id']
        for key in storage.all().keys():
            temp = key
        self.assertEqual(temp, 'BaseModel' + '.' + _id)

    def test_storage_var_created(self):
        """FileStorage object storage created"""
        from models.engine.file_storage import FileStorage
        self.assertEqual(type(storage), FileStorage)
