INSERT INTO products (name, purchase_price, sale_price, quantity, supplier_name)
SELECT * FROM (VALUES
    ('Маркер', 35, 55, 24, 'Демо Север'),
    ('Альбом', 90, 130, 12, 'Демо Юг')
) AS sample(item, cost, price, stock, supplier)
WHERE NOT EXISTS (
    SELECT 1 FROM products p
    WHERE p.name = sample.item AND p.supplier_name = sample.supplier
);
