-- Subqueries

-- Scalar: compare with the average
CREATE TABLE products (product_id INTEGER, category TEXT, price REAL);
CREATE TABLE sales (product_id INTEGER);
INSERT INTO products VALUES (1, 'Book', 10), (2, 'Book', 30), (3, 'Pen', 5), (4, 'Pen', 7);
INSERT INTO sales VALUES (1), (2), (2);
SELECT product_id FROM products WHERE price > (SELECT AVG(price) FROM products);
-- Result: 2

-- Correlated: compare with the category average
SELECT p.product_id FROM products AS p
WHERE p.price > (SELECT AVG(x.price) FROM products AS x WHERE x.category = p.category)
ORDER BY p.product_id;
-- Result: 2, 4

-- EXISTS: products with sales
SELECT p.product_id FROM products AS p
WHERE EXISTS (SELECT 1 FROM sales AS s WHERE s.product_id = p.product_id)
ORDER BY p.product_id;
-- Result: 1, 2

-- Derived table: average number of sales per sold product
SELECT AVG(sales_count)
FROM (SELECT product_id, COUNT(*) AS sales_count FROM sales GROUP BY product_id) AS x;
-- Result: 1.5

-- Rewrite a correlated query with a window
SELECT product_id
FROM (
    SELECT *, AVG(price) OVER (PARTITION BY category) AS category_average FROM products
) AS x
WHERE price > category_average ORDER BY product_id;
-- Result: 2, 4

-- The NOT IN null trap
INSERT INTO sales VALUES (NULL);
SELECT COUNT(*) FROM products WHERE product_id NOT IN (SELECT product_id FROM sales);
SELECT COUNT(*) FROM products AS p
WHERE NOT EXISTS (SELECT 1 FROM sales AS s WHERE s.product_id = p.product_id);
-- Result: NOT IN finds 0. NOT EXISTS correctly finds 2.
