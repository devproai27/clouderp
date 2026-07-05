-- CloudERP MySQL initialization
CREATE DATABASE IF NOT EXISTS clouderp CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
GRANT ALL PRIVILEGES ON clouderp.* TO 'clouderp'@'%';
FLUSH PRIVILEGES;
