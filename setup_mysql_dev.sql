-- prepares a MySQL server for the project (development environment)
-- creates database hbnb_dev_db, user hbnb_dev and grants its privileges
-- create the development database if it does not already exist
CREATE DATABASE IF NOT EXISTS hbnb_dev_db;
-- create the development user if it does not already exist
CREATE USER IF NOT EXISTS 'hbnb_dev'@'localhost' IDENTIFIED BY 'hbnb_dev_pwd';
-- give hbnb_dev all privileges on hbnb_dev_db only
GRANT ALL PRIVILEGES ON hbnb_dev_db.* TO 'hbnb_dev'@'localhost';
-- give hbnb_dev the SELECT privilege on performance_schema only
GRANT SELECT ON performance_schema.* TO 'hbnb_dev'@'localhost';
-- apply the privilege changes
FLUSH PRIVILEGES;
