-- prepares a MySQL server for the project (test environment)
-- creates database hbnb_test_db, user hbnb_test and grants its privileges
-- create the test database if it does not already exist
CREATE DATABASE IF NOT EXISTS hbnb_test_db;
-- create the test user if it does not already exist
CREATE USER IF NOT EXISTS 'hbnb_test'@'localhost' IDENTIFIED BY 'hbnb_test_pwd';
-- give hbnb_test all privileges on hbnb_test_db only
GRANT ALL PRIVILEGES ON hbnb_test_db.* TO 'hbnb_test'@'localhost';
-- give hbnb_test the SELECT privilege on performance_schema only
GRANT SELECT ON performance_schema.* TO 'hbnb_test'@'localhost';
-- apply the privilege changes
FLUSH PRIVILEGES;
