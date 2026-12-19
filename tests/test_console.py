#!/usr/bin/python3
"""Unit tests for the console (command interpreter)"""
import os
import unittest
from io import StringIO
from unittest.mock import patch
from console import HBNBCommand
from models import storage
from models.state import State
from models.place import Place

IS_DB = os.getenv('HBNB_TYPE_STORAGE') == 'db'
FILE_ONLY = unittest.skipIf(IS_DB, 'only relevant for FileStorage')
DB_ONLY = unittest.skipUnless(IS_DB, 'only relevant for DBStorage')


def run(command):
    """Runs a console command and returns what it printed"""
    with patch('sys.stdout', new=StringIO()) as output:
        HBNBCommand().onecmd(command)
    return output.getvalue().strip()


class test_parse_param(unittest.TestCase):
    """Tests how the parameters of the create command are parsed"""

    def test_string(self):
        """A double quoted value is a string"""
        self.assertEqual(HBNBCommand.parse_param('name="California"'),
                         ('name', 'California'))

    def test_string_underscores(self):
        """Underscores of a string are replaced by spaces"""
        self.assertEqual(HBNBCommand.parse_param('name="My_little_house"'),
                         ('name', 'My little house'))

    def test_string_escaped_quotes(self):
        """Escaped double quotes are kept inside the string"""
        self.assertEqual(HBNBCommand.parse_param('name="My_\\"best\\"_one"'),
                         ('name', 'My "best" one'))

    def test_string_unescaped_quote(self):
        """A double quote that is not escaped makes the value invalid"""
        self.assertIsNone(HBNBCommand.parse_param('name="My"house"'))

    def test_string_not_closed(self):
        """A string without a closing double quote is invalid"""
        self.assertIsNone(HBNBCommand.parse_param('name="My_house'))

    def test_string_single_quote_char(self):
        """A lone double quote is invalid"""
        self.assertIsNone(HBNBCommand.parse_param('name="'))

    def test_empty_string(self):
        """Two double quotes are an empty string"""
        self.assertEqual(HBNBCommand.parse_param('name=""'), ('name', ''))

    def test_integer(self):
        """A value without dot is an integer"""
        value = HBNBCommand.parse_param('number_rooms=4')
        self.assertEqual(value, ('number_rooms', 4))
        self.assertIs(type(value[1]), int)

    def test_negative_integer(self):
        """A negative integer is valid"""
        self.assertEqual(HBNBCommand.parse_param('x=-3'), ('x', -3))

    def test_float(self):
        """A value with a dot is a float"""
        value = HBNBCommand.parse_param('latitude=37.773972')
        self.assertEqual(value, ('latitude', 37.773972))
        self.assertIs(type(value[1]), float)

    def test_negative_float(self):
        """A negative float is valid"""
        self.assertEqual(HBNBCommand.parse_param('longitude=-122.431297'),
                         ('longitude', -122.431297))

    def test_invalid_float(self):
        """A value with a dot that is not a number is invalid"""
        self.assertIsNone(HBNBCommand.parse_param('x=1.2.3'))

    def test_invalid_integer(self):
        """A value that is not a number nor a string is invalid"""
        self.assertIsNone(HBNBCommand.parse_param('x=abc'))

    def test_no_equal_sign(self):
        """A parameter without equal sign is invalid"""
        self.assertIsNone(HBNBCommand.parse_param('name'))

    def test_no_value(self):
        """A parameter without value is invalid"""
        self.assertIsNone(HBNBCommand.parse_param('name='))

    def test_no_key(self):
        """A parameter without key is invalid"""
        self.assertIsNone(HBNBCommand.parse_param('="value"'))


class test_create_errors(unittest.TestCase):
    """Tests the error messages of the create command"""

    def test_class_missing(self):
        """create without class name"""
        self.assertEqual(run('create'), "** class name missing **")

    def test_class_doesnt_exist(self):
        """create with an unknown class"""
        self.assertEqual(run('create MyModel'), "** class doesn't exist **")

    def test_class_doesnt_exist_with_params(self):
        """create with an unknown class and parameters"""
        self.assertEqual(run('create MyModel name="a"'),
                         "** class doesn't exist **")


@FILE_ONLY
class test_create_file_storage(unittest.TestCase):
    """Tests the create command with parameters and FileStorage"""

    def setUp(self):
        """Starts every test with an empty storage"""
        storage.all().clear()

    def tearDown(self):
        """Removes the storage file"""
        storage.all().clear()
        try:
            os.remove('file.json')
        except OSError:
            pass

    def test_create_prints_id(self):
        """create prints the id of the new object"""
        new_id = run('create State name="California"')
        self.assertIn('State.' + new_id, storage.all())

    def test_create_without_params(self):
        """create works without any parameter"""
        new_id = run('create State')
        self.assertIn('State.' + new_id, storage.all())

    def test_create_saves_to_file(self):
        """create writes the new object in the storage file"""
        run('create State name="California"')
        self.assertTrue(os.path.exists('file.json'))
        self.assertNotEqual(os.path.getsize('file.json'), 0)

    def test_create_string_param(self):
        """A string parameter becomes an attribute"""
        new_id = run('create State name="California"')
        self.assertEqual(storage.all()['State.' + new_id].name, 'California')

    def test_create_underscores(self):
        """Underscores of a string parameter become spaces"""
        new_id = run('create Place name="My_little_house"')
        self.assertEqual(storage.all()['Place.' + new_id].name,
                         'My little house')

    def test_create_escaped_quotes(self):
        """Escaped double quotes are kept in the attribute"""
        new_id = run('create Place name="The_\\"best\\"_house"')
        self.assertEqual(storage.all()['Place.' + new_id].name,
                         'The "best" house')

    def test_create_all_types(self):
        """Strings, integers and floats are all converted"""
        new_id = run('create Place city_id="0001" user_id="0001" '
                     'name="My_little_house" number_rooms=4 '
                     'number_bathrooms=2 max_guest=10 price_by_night=300 '
                     'latitude=37.773972 longitude=-122.431297')
        place = storage.all()['Place.' + new_id]
        self.assertEqual(place.city_id, '0001')
        self.assertEqual(place.user_id, '0001')
        self.assertEqual(place.name, 'My little house')
        self.assertEqual(place.number_rooms, 4)
        self.assertEqual(place.number_bathrooms, 2)
        self.assertEqual(place.max_guest, 10)
        self.assertEqual(place.price_by_night, 300)
        self.assertEqual(place.latitude, 37.773972)
        self.assertEqual(place.longitude, -122.431297)

    def test_create_skips_invalid_params(self):
        """Parameters that do not fit the syntax are skipped"""
        new_id = run('create State name="Cal"ifornia" other=abc bad '
                     'good="yes" size=1.2.3 amount=5')
        state = storage.all()['State.' + new_id]
        self.assertEqual(state.good, 'yes')
        self.assertEqual(state.amount, 5)
        for attribute in ('other', 'bad', 'size'):
            self.assertFalse(hasattr(state, attribute))
        self.assertEqual(state.name, "")

    def test_create_returns_right_class(self):
        """The created object has the requested class"""
        new_id = run('create Place name="House"')
        self.assertIsInstance(storage.all()['Place.' + new_id], Place)

    def test_create_two_objects(self):
        """Two creates give two different objects"""
        first = run('create State name="California"')
        second = run('create State name="Arizona"')
        self.assertNotEqual(first, second)
        self.assertEqual(len(storage.all(State)), 2)

    def test_all_after_create(self):
        """all prints the objects created with parameters"""
        run('create State name="California"')
        run('create State name="Arizona"')
        output = run('all State')
        self.assertTrue(output.startswith('[[State] ('))
        self.assertIn("'name': 'California'", output)
        self.assertIn("'name': 'Arizona'", output)

    def test_show_after_create(self):
        """show prints an object created with parameters"""
        new_id = run('create State name="California"')
        self.assertIn("'name': 'California'", run('show State ' + new_id))

    def test_destroy_after_create(self):
        """destroy removes an object created with parameters"""
        new_id = run('create State name="California"')
        run('destroy State ' + new_id)
        self.assertNotIn('State.' + new_id, storage.all())
        self.assertEqual(run('show State ' + new_id),
                         "** no instance found **")

    def test_count_after_create(self):
        """count counts the objects of a class"""
        run('create State name="California"')
        run('create State name="Arizona"')
        self.assertEqual(run('count State'), '2')

    def test_update_after_create(self):
        """update changes an attribute of a created object"""
        new_id = run('create State name="California"')
        run('update State {} name "Texas"'.format(new_id))
        self.assertEqual(storage.all()['State.' + new_id].name, 'Texas')


@DB_ONLY
class test_console_db_storage(unittest.TestCase):
    """Tests the console commands with DBStorage, checked with MySQLdb"""

    def setUp(self):
        """Starts every test with empty tables"""
        from tests.test_models.test_engine.test_db_storage import (
            clean_database)
        clean_database()

    def tearDown(self):
        """Leaves the tables empty"""
        from tests.test_models.test_engine.test_db_storage import (
            clean_database)
        clean_database()

    def test_create_adds_a_row(self):
        """create State name="California" adds a record: difference is +1"""
        from tests.test_models.test_engine.test_db_storage import (
            count, query)
        before = count('states')
        new_id = run('create State name="California"')
        self.assertEqual(count('states') - before, 1)
        self.assertEqual(query("SELECT id, name FROM states"),
                         ((new_id, "California"),))

    def test_create_place_all_types(self):
        """create converts strings, integers and floats for the database"""
        from tests.test_models.test_engine.test_db_storage import query
        state_id = run('create State name="California"')
        city_id = run('create City state_id="{}" name="San_Jose"'
                      .format(state_id))
        user_id = run('create User email="gui@hbtn.io" password="pwd"')
        run('create Place city_id="{}" user_id="{}" name="Lovely_place" '
            'number_rooms=3 number_bathrooms=1 max_guest=6 '
            'price_by_night=120 latitude=37.773972 longitude=-122.431297'
            .format(city_id, user_id))
        row = query("SELECT name, number_rooms, number_bathrooms, "
                    "max_guest, price_by_night FROM places")[0]
        self.assertEqual(row, ("Lovely place", 3, 1, 6, 120))

    def test_create_invalid_object_adds_nothing(self):
        """create of an object refused by the database adds no row"""
        from tests.test_models.test_engine.test_db_storage import count
        output = run('create User email="gui@hbtn.io"')
        self.assertIn("could not create", output)
        self.assertEqual(count('users'), 0)

    def test_all_shows_objects(self):
        """all prints the objects stored in the database"""
        run('create State name="California"')
        self.assertIn("'name': 'California'", run('all State'))

    def test_show_destroy(self):
        """show and destroy work on the database"""
        from tests.test_models.test_engine.test_db_storage import count
        new_id = run('create State name="California"')
        self.assertIn("'name': 'California'", run('show State ' + new_id))
        run('destroy State ' + new_id)
        self.assertEqual(count('states'), 0)
        self.assertEqual(run('show State ' + new_id),
                         "** no instance found **")

    def test_count(self):
        """count counts the rows of a class"""
        run('create State name="California"')
        run('create State name="Arizona"')
        self.assertEqual(run('count State'), '2')

    def test_update(self):
        """update changes the row of an object"""
        from tests.test_models.test_engine.test_db_storage import query
        new_id = run('create State name="California"')
        run('update State {} name "Texas"'.format(new_id))
        self.assertEqual(query("SELECT name FROM states"), (("Texas",),))


class test_other_commands(unittest.TestCase):
    """Tests the error messages of the other commands"""

    def test_show_missing_class(self):
        """show without class name"""
        self.assertEqual(run('show'), "** class name missing **")

    def test_show_missing_id(self):
        """show without id"""
        self.assertEqual(run('show State'), "** instance id missing **")

    def test_show_unknown_class(self):
        """show with an unknown class"""
        self.assertEqual(run('show Foo 1'), "** class doesn't exist **")

    def test_show_unknown_instance(self):
        """show with an unknown id"""
        self.assertEqual(run('show State 1234'), "** no instance found **")

    def test_destroy_unknown_instance(self):
        """destroy with an unknown id"""
        self.assertEqual(run('destroy State 1234'),
                         "** no instance found **")

    def test_all_unknown_class(self):
        """all with an unknown class"""
        self.assertEqual(run('all Foo'), "** class doesn't exist **")

    def test_update_missing_class(self):
        """update without class name"""
        self.assertEqual(run('update'), "** class name missing **")

    def test_update_unknown_instance(self):
        """update with an unknown id"""
        self.assertEqual(run('update State 1234 name x'),
                         "** no instance found **")

    def test_state_is_a_model(self):
        """The console knows the State class"""
        self.assertIs(HBNBCommand.classes['State'], State)
