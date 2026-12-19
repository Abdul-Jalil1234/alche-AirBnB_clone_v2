-- Prepares a MySQL server for the project: database hbnb_dev_db and user
-- hbnb_dev (password hbnb_dev_pwd) with all privileges on hbnb_dev_db
-- and SELECT privilege on performance_schema (and only on these databases)
-- creates the database hbnb_dev_db if it doesn't exist
CREATE DATABASE IF NOT EXISTS hbnb_dev_db;
-- creates the user hbnb_dev (localhost) if it doesn't exist
CREATE USER IF NOT EXISTS 'hbnb_dev'@'localhost' IDENTIFIED BY 'hbnb_dev_pwd';
-- grants all privileges on hbnb_dev_db to hbnb_dev
GRANT ALL PRIVILEGES ON `hbnb_dev_db`.* TO 'hbnb_dev'@'localhost';
-- grants SELECT privilege on performance_schema to hbnb_dev
GRANT SELECT ON `performance_schema`.* TO 'hbnb_dev'@'localhost';
-- applies the privileges
FLUSH PRIVILEGES;
