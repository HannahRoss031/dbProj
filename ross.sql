-- Creation of the users table and insertion of a default user
-- Run once against the baseball database: mariadb -u web -p baseball <ross.sql>
-- This script creates the users and userFranchHist tables and inserts a default user if it doesn't exist.
CREATE TABLE IF NOT EXISTS users (
    userId INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(80) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
);

INSERT INTO users (username, password)
SELECT 'hannah', 'scrypt:32768:8:1$7Dl4gwCFlaSZcRnC$0b45ea22f658742fef820c2874469255eced22cc220f44abf4dd3d001389b45904154e208ab25327b2547d1087dac9807860d3fb91bf98dfbd2617df66c84aee'
WHERE NOT EXISTS (SELECT 1 FROM users WHERE username = 'hannah');

-- Creation of the userFranchHist table 
CREATE TABLE IF NOT EXISTS userFranchHist (
    userId INT NOT NULL,
    historyId INT AUTO_INCREMENT PRIMARY KEY,
    franchId VARCHAR(80) NOT NULL,
    selectTime DATETIME NOT NULL,
    FOREIGN KEY (userId) REFERENCES users(userId)
);