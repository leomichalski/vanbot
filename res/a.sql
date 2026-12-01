-- Abrir arquivo de backup para conferir o nome da database
-- docker run --name sql -p 3306:3306 -p 33060:33060 -e MYSQL_ROOT_PASSWORD=pass1234 -d mysql
-- docker cp caminho/para/arquivo.sql sql:/
-- docker exec -it sql sh
-- mysql
-- create database mydb;
-- mysql -u root -p mydb < /arquivo.sql

-- mysql -p -u user mydb < caminho/para/arquivo.sql
use mydb;





































SHOW TABLES;

SELECT 'table1' AS Tabela, COUNT(*) AS TuplaQtd FROM table1
UNION ALL
SELECT 'table2' AS Tabela, COUNT(*) AS TuplaQtd FROM table2
UNION ALL
SELECT 'table3' AS Tabela, COUNT(*) AS TuplaQtd FROM table3;














































-- Ele pediu para deletar, ler a tabela, se tem uma tabela com chave estrangeira (ratings) depois a 
DELETE FROM users 
WHERE UserID NOT IN (
    -- TODO: distinct
    SELECT UserID 
    FROM ratings
);










































-- Sempre que uma ou mais tuplas tiverem o mesmo ISBN e UserID, contar
SELECT 
    b.ISBN,
    b.BookTitle,
    r.UserID,
    r.BookRating,
    COUNT(b.ISBN) OVER (
        PARTITION BY r.UserID 
        ORDER BY b.ISBN
    ) AS Acumulador
FROM books b
INNER JOIN ratings r ON b.ISBN = r.ISBN
WHERE b.ISBN IN ('0385504209', '0316666343', '0312195516')
ORDER BY r.UserID, b.ISBN;

SHOW STATUS LIKE 'Last_Query_Cost';


-- USAR _IDX no final!! tabela_Coluna1_Coluna2_Coluna3_IDX
-- IDX em MySQL:
--   Usar em colunas muito requisitadas (WHERE, JOIN, ORDER BY) que NÃO sejam PRIMARY KEY ou UNIQUE.
--   A PK já organiza a tabela fisicamente em uma árvore (Clustered Index).
--   Criar um INDEX gera uma árvore secundária (B+ Tree) que aponta para a PK, evitando ler a tabela inteira (Full Table Scan).
CREATE INDEX idx_ratings_covering_IDX ON ratings (ISBN, UserID, BookRating);



































-- View
CREATE VIEW vw_BookRatingsAccumulator AS
SELECT 
    b.ISBN,
    b.BookTitle,
    r.UserID,
    r.BookRating,
    COUNT(b.ISBN) OVER (
        PARTITION BY r.UserID 
        ORDER BY b.ISBN
    ) AS Acumulador
FROM books b
INNER JOIN ratings r ON b.ISBN = r.ISBN
WHERE b.ISBN IN ('0385504209', '0316666343', '0312195516');

-- Select
SELECT * 
FROM vw_BookRatingsAccumulator
ORDER BY UserID, b.ISBN;
































CREATE TABLE `HITMUSICAL_TEMP` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `station` varchar(50) NOT NULL,
  `played_time` date NOT NULL,
  `artists_id` bigint NOT NULL,
  `songs_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `HITMUSICAL_TEMP_ARTISTA_FK` (`artists_id`),
  KEY `HITMUSICAL_TEMP_MUSICA_FK` (`songs_id`),
  CONSTRAINT `HITMUSICAL_TEMP_ARTISTA_FK` FOREIGN KEY (`artists_id`) REFERENCES `artista` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `HITMUSICAL_TEMP_MUSICA_FK` FOREIGN KEY (`songs_id`) REFERENCES `musica` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE=InnoDB AUTO_INCREMENT=800000 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

INSERT INTO `HITMUSICAL_TEMP` SELECT * FROM `hitmusical` WHERE station IN ('mai',  'more',  'edge',  'magic');

select Count(*) from hitmusical; select Count(*) from HITMUSICAL_TEMP;

