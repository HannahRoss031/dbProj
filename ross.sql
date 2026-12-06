-- Creation of the users table and insertion of a default user
-- Run once against the baseball database: mariadb -u web -p baseball <ross.sql>
-- This script creates the users and userFranchHist tables and inserts a default user if it doesn't exist.
CREATE TABLE IF NOT EXISTS users (
    userId INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(80) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
);

-- original user : hannah / grader123
INSERT INTO users (username, password)
SELECT 'hannah', 'scrypt:32768:8:1$FMywQsFGelylTRst$86da77b1268ab1b1124e8124e8c2a7d8819aa17418cebfa7f1f20ce9bc24ac78238b09fab26f3e54434205f7ec2e4b7cb16333e6582821646765f7a7a4216fcf'
WHERE NOT EXISTS (SELECT 1 FROM users WHERE username = 'hannah');

-- Creation of the userFranchHist table 
CREATE TABLE IF NOT EXISTS userFranchHist (
    userId INT NOT NULL,
    historyId INT AUTO_INCREMENT PRIMARY KEY,
    franchId VARCHAR(80) NOT NULL,
    selectTime DATETIME NOT NULL,
    FOREIGN KEY (userId) REFERENCES users(userId)
);