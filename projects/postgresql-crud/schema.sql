CREATE TABLE IF NOT EXISTS products (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name text NOT NULL CHECK (btrim(name) <> ''),
    purchase_price integer NOT NULL CHECK (purchase_price >= 0),
    sale_price integer NOT NULL CHECK (sale_price >= 0),
    quantity integer NOT NULL CHECK (quantity >= 0),
    supplier_name text NOT NULL CHECK (btrim(supplier_name) <> '')
);
