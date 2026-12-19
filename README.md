<center> <h1>HBNB - The Console (v2)</h1> </center>

This repository (`alche-AirBnB_clone_v2`) is the second stage of a student project that builds a clone of the AirBnB website. It started as a fork of [justinmajetich/AirBnB_clone](https://github.com/justinmajetich/AirBnB_clone). The console now manages the data with two interchangeable storage engines: JSON file storage (`FileStorage`) and a MySQL database (`DBStorage`, built with SQLAlchemy). The engine is chosen with an environment variable, so the models and the console never need to know how the data is stored.

---

## Authors

Authors of this version (v2):

* **Abdul-Jalil Fuseini** - <a.fuseini@alustudent.com>
* **Noelle Ingabire** - <m.ingabire3@alustudent.com>

Authors of the initial codebase (see the [AUTHORS](AUTHORS) file):

* **Ezra Nobrega** - <ezra.nobrega@outlook.com>
* **Justin Majetich** - <justinmajetich@gmail.com>

---

## Requirements

* Ubuntu 20.04 LTS, Python 3.8.5
* MySQL 8.0
* SQLAlchemy 1.4.x and the `mysqlclient` driver (`MySQLdb`)
* `pycodestyle` 2.7.* (all the code is PEP8 compliant)

```
$ sudo apt-get install -y python3-pip libmysqlclient-dev mysql-server
$ pip3 install "SQLAlchemy>=1.4,<1.5" mysqlclient "pycodestyle==2.7.*"
```

## What is new in this version

| Task | Files | Description |
| ---- | ----- | ----------- |
| Console improvements | [console.py](console.py) | `create <Class> <key>=<value>...` creates an object with parameters |
| MySQL setup | [setup_mysql_dev.sql](setup_mysql_dev.sql), [setup_mysql_test.sql](setup_mysql_test.sql) | Prepare the development and the test databases and users |
| Delete object | [models/engine/file_storage.py](models/engine/file_storage.py) | `delete(obj=None)` and `all(cls=None)` |
| DBStorage | [models/engine/db_storage.py](models/engine/db_storage.py), [models/\_\_init\_\_.py](models/__init__.py) | New SQLAlchemy engine, selected with `HBNB_TYPE_STORAGE` |
| Mapped models | [models/base_model.py](models/base_model.py), [state](models/state.py), [city](models/city.py), [user](models/user.py), [place](models/place.py), [review](models/review.py), [amenity](models/amenity.py) | Columns, foreign keys, relationships and the many-to-many `place_amenity` table |
| Unit tests | [tests/](tests) | Tests for both storage engines (`skipIf` for the tests that do not apply) |

## Storage engines

The engine is selected by the environment variable `HBNB_TYPE_STORAGE`:

* not set (or anything but `db`): `FileStorage`, objects are saved in `file.json`
* `db`: `DBStorage`, objects are saved in a MySQL database

`DBStorage` reads its connection settings from these environment variables:

| Variable | Description | Development value |
| -------- | ----------- | ----------------- |
| `HBNB_MYSQL_USER` | MySQL user | `hbnb_dev` |
| `HBNB_MYSQL_PWD` | MySQL password | `hbnb_dev_pwd` |
| `HBNB_MYSQL_HOST` | MySQL host | `localhost` |
| `HBNB_MYSQL_DB` | MySQL database | `hbnb_dev_db` |
| `HBNB_ENV` | when equal to `test`, all the tables are dropped at start | not set |

### Prepare the MySQL server

```
$ cat setup_mysql_dev.sql | mysql -hlocalhost -uroot -p
$ cat setup_mysql_test.sql | mysql -hlocalhost -uroot -p
```

Both scripts can be run many times: they do not fail if the database or the user already exists. Each user only has all the privileges on its own database and `SELECT` on `performance_schema`.

### Use the console with each engine

```
$ ./console.py
$ HBNB_MYSQL_USER=hbnb_dev HBNB_MYSQL_PWD=hbnb_dev_pwd HBNB_MYSQL_HOST=localhost HBNB_MYSQL_DB=hbnb_dev_db HBNB_TYPE_STORAGE=db ./console.py
```

### Create an object with parameters

Syntax: `create <Class name> <param 1> <param 2> ...` where each parameter is `<key name>=<value>` and the value is:

* a string between double quotes: `name="My_little_house"` (underscores become spaces, a double quote inside the value is escaped with a backslash `\"`)
* a float when it contains a dot: `latitude=37.773972`
* an integer otherwise: `number_rooms=4`

A parameter that does not fit these rules is skipped.

```
$ cat test_params_create
create State name="California"
create State name="Arizona"
all State
create Place city_id="0001" user_id="0001" name="My_little_house" number_rooms=4 number_bathrooms=2 max_guest=10 price_by_night=300 latitude=37.773972 longitude=-122.431297
all Place
$ cat test_params_create | ./console.py
```

## Tests

```
$ python3 -m unittest discover tests
$ python3 -m unittest tests/test_models/test_base_model.py
$ HBNB_ENV=test HBNB_MYSQL_USER=hbnb_test HBNB_MYSQL_PWD=hbnb_test_pwd HBNB_MYSQL_HOST=localhost HBNB_MYSQL_DB=hbnb_test_db HBNB_TYPE_STORAGE=db python3 -m unittest discover tests
```

All the tests pass with each storage engine. The tests that only make sense for one engine are skipped with `unittest.skipIf` / `unittest.skipUnless`, and the database tests check the state of the database with `MySQLdb` instead of SQLAlchemy.

---

## Original documentation of the console

<center><h3>Repository Contents by Project Task</h3> </center>

| Tasks | Files | Description |
| ----- | ----- | ------ |
| 0: Authors/README File | [AUTHORS](https://github.com/justinmajetich/AirBnB_clone/blob/dev/AUTHORS) | Project authors |
| 1: Pep8 | N/A | All code is pep8 compliant|
| 2: Unit Testing | [/tests](https://github.com/justinmajetich/AirBnB_clone/tree/dev/tests) | All class-defining modules are unittested |
| 3. Make BaseModel | [/models/base_model.py](https://github.com/justinmajetich/AirBnB_clone/blob/dev/models/base_model.py) | Defines a parent class to be inherited by all model classes|
| 4. Update BaseModel w/ kwargs | [/models/base_model.py](https://github.com/justinmajetich/AirBnB_clone/blob/dev/models/base_model.py) | Add functionality to recreate an instance of a class from a dictionary representation|
| 5. Create FileStorage class | [/models/engine/file_storage.py](https://github.com/justinmajetich/AirBnB_clone/blob/dev/models/engine/file_storage.py) [/models/_ _init_ _.py](https://github.com/justinmajetich/AirBnB_clone/blob/dev/models/__init__.py) [/models/base_model.py](https://github.com/justinmajetich/AirBnB_clone/blob/dev/models/base_model.py) | Defines a class to manage persistent file storage system|
| 6. Console 0.0.1 | [console.py](https://github.com/justinmajetich/AirBnB_clone/blob/dev/console.py) | Add basic functionality to console program, allowing it to quit, handle empty lines and ^D |
| 7. Console 0.1 | [console.py](https://github.com/justinmajetich/AirBnB_clone/blob/dev/console.py) | Update the console with methods allowing the user to create, destroy, show, and update stored data |
| 8. Create User class | [console.py](https://github.com/justinmajetich/AirBnB_clone/blob/dev/console.py) [/models/engine/file_storage.py](https://github.com/justinmajetich/AirBnB_clone/blob/dev/models/engine/file_storage.py) [/models/user.py](https://github.com/justinmajetich/AirBnB_clone/blob/dev/models/user.py) | Dynamically implements a user class |
| 9. More Classes | [/models/user.py](https://github.com/justinmajetich/AirBnB_clone/blob/dev/models/user.py) [/models/place.py](https://github.com/justinmajetich/AirBnB_clone/blob/dev/models/place.py) [/models/city.py](https://github.com/justinmajetich/AirBnB_clone/blob/dev/models/city.py) [/models/amenity.py](https://github.com/justinmajetich/AirBnB_clone/blob/dev/models/amenity.py) [/models/state.py](https://github.com/justinmajetich/AirBnB_clone/blob/dev/models/state.py) [/models/review.py](https://github.com/justinmajetich/AirBnB_clone/blob/dev/models/review.py) | Dynamically implements more classes |
| 10. Console 1.0 | [console.py](https://github.com/justinmajetich/AirBnB_clone/blob/dev/console.py) [/models/engine/file_storage.py](https://github.com/justinmajetich/AirBnB_clone/blob/dev/models/engine/file_storage.py) | Update the console and file storage system to work dynamically with all  classes update file storage |
<br>
<br>
<center> <h2>General Use</h2> </center>

1. First clone this repository.

3. Once the repository is cloned locate the "console.py" file and run it as follows:
```
/AirBnB_clone$ ./console.py
```
4. When this command is run the following prompt should appear:
```
(hbnb)
```
5. This prompt designates you are in the "HBnB" console. There are a variety of commands available within the console program.

##### Commands
    * create - Creates an instance based on given class

    * destroy - Destroys an object based on class and UUID

    * show - Shows an object based on class and UUID

    * all - Shows all objects the program has access to, or all objects of a given class

    * update - Updates existing attributes an object based on class name and UUID

    * quit - Exits the program (EOF will as well)


##### Alternative Syntax
Users are able to issue a number of console command using an alternative syntax:

	Usage: <class_name>.<command>([<id>[name_arg value_arg]|[kwargs]])
Advanced syntax is implemented for the following commands: 

    * all - Shows all objects the program has access to, or all objects of a given class

	* count - Return number of object instances by class

    * show - Shows an object based on class and UUID

	* destroy - Destroys an object based on class and UUID

    * update - Updates existing attributes an object based on class name and UUID

<br>
<br>
<center> <h2>Examples</h2> </center>
<h3>Primary Command Syntax</h3>

###### Example 0: Create an object
Usage: create <class_name>
```
(hbnb) create BaseModel
```
```
(hbnb) create BaseModel
3aa5babc-efb6-4041-bfe9-3cc9727588f8
(hbnb)                   
```
###### Example 1: Show an object
Usage: show <class_name> <_id>

```
(hbnb) show BaseModel 3aa5babc-efb6-4041-bfe9-3cc9727588f8
[BaseModel] (3aa5babc-efb6-4041-bfe9-3cc9727588f8) {'id': '3aa5babc-efb6-4041-bfe9-3cc9727588f8', 'created_at': datetime.datetime(2020, 2, 18, 14, 21, 12, 96959), 
'updated_at': datetime.datetime(2020, 2, 18, 14, 21, 12, 96971)}
(hbnb)  
```
###### Example 2: Destroy an object
Usage: destroy <class_name> <_id>
```
(hbnb) destroy BaseModel 3aa5babc-efb6-4041-bfe9-3cc9727588f8
(hbnb) show BaseModel 3aa5babc-efb6-4041-bfe9-3cc9727588f8
** no instance found **
(hbnb)   
```
###### Example 3: Update an object
Usage: update <class_name> <_id>
```
(hbnb) update BaseModel b405fc64-9724-498f-b405-e4071c3d857f first_name "person"
(hbnb) show BaseModel b405fc64-9724-498f-b405-e4071c3d857f
[BaseModel] (b405fc64-9724-498f-b405-e4071c3d857f) {'id': 'b405fc64-9724-498f-b405-e4071c3d857f', 'created_at': datetime.datetime(2020, 2, 18, 14, 33, 45, 729889), 
'updated_at': datetime.datetime(2020, 2, 18, 14, 33, 45, 729907), 'first_name': 'person'}
(hbnb)
```
<h3>Alternative Syntax</h3>

###### Example 0: Show all User objects
Usage: <class_name>.all()
```
(hbnb) User.all()
[[User] (99f45908-1d17-46d1-9dd2-b7571128115b) {'updated_at': datetime.datetime(2020, 2, 19, 21, 47, 34, 92071), 'id': '99f45908-1d17-46d1-9dd2-b7571128115b', 'created_at': datetime.datetime(2020, 2, 19, 21, 47, 34, 92056)}, [User] (98bea5de-9cb0-4d78-8a9d-c4de03521c30) {'updated_at': datetime.datetime(2020, 2, 19, 21, 47, 29, 134362), 'id': '98bea5de-9cb0-4d78-8a9d-c4de03521c30', 'created_at': datetime.datetime(2020, 2, 19, 21, 47, 29, 134343)}]
```

###### Example 1: Destroy a User
Usage: <class_name>.destroy(<_id>)
```
(hbnb) User.destroy("99f45908-1d17-46d1-9dd2-b7571128115b")
(hbnb)
(hbnb) User.all()
(hbnb) [[User] (98bea5de-9cb0-4d78-8a9d-c4de03521c30) {'updated_at': datetime.datetime(2020, 2, 19, 21, 47, 29, 134362), 'id': '98bea5de-9cb0-4d78-8a9d-c4de03521c30', 'created_at': datetime.datetime(2020, 2, 19, 21, 47, 29, 134343)}]
```
###### Example 2: Update User (by attribute)
Usage: <class_name>.update(<_id>, <attribute_name>, <attribute_value>)
```
(hbnb) User.update("98bea5de-9cb0-4d78-8a9d-c4de03521c30", name "Todd the Toad")
(hbnb)
(hbnb) User.all()
(hbnb) [[User] (98bea5de-9cb0-4d78-8a9d-c4de03521c30) {'updated_at': datetime.datetime(2020, 2, 19, 21, 47, 29, 134362), 'id': '98bea5de-9cb0-4d78-8a9d-c4de03521c30', 'name': 'Todd the Toad', 'created_at': datetime.datetime(2020, 2, 19, 21, 47, 29, 134343)}]
```
###### Example 3: Update User (by dictionary)
Usage: <class_name>.update(<_id>, <dictionary>)
```
(hbnb) User.update("98bea5de-9cb0-4d78-8a9d-c4de03521c30", {'name': 'Fred the Frog', 'age': 9})
(hbnb)
(hbnb) User.all()
(hbnb) [[User] (98bea5de-9cb0-4d78-8a9d-c4de03521c30) {'updated_at': datetime.datetime(2020, 2, 19, 21, 47, 29, 134362), 'name': 'Fred the Frog', 'age': 9, 'id': '98bea5de-9cb0-4d78-8a9d-c4de03521c30', 'created_at': datetime.datetime(2020, 2, 19, 21, 47, 29, 134343)}]
```
<br>