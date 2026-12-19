-- Prepares a MySQL server for the project: database hbnb_test_db and user
-- hbnb_test (password hbnb_test_pwd) with all privileges on hbnb_test_db
-- and SELECT privilege on performance_schema (and only on these databases)
-- creates the database hbnb_test_db if it doesn't exist
CREATE DATABASE IF NOT EXISTS hbnb_test_db;
-- creates the user hbnb_test (localhost) if it doesn't exist
CREATE USER IF NOT EXISTS 'hbnb_test'@'localhost' IDENTIFIED BY 'hbnb_test_pwd';
-- grants all privileges on hbnb_test_db to hbnb_test
GRANT ALL PRIVILEGES ON `hbnb_test_db`.* TO 'hbnb_test'@'localhost';
-- grants SELECT privilege on performance_schema to hbnb_test
GRANT SELECT ON `performance_schema`.* TO 'hbnb_test'@'localhost';
-- applies the privileges
FLUSH PRIVILEGES;
