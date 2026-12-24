INSERT INTO orders (user_id, order_id, order_time, order_cost, success_order_flg)
SELECT user_id, order_id, 1704067200::bigint + day * 86400 + second_of_day, cost, delivered
FROM (VALUES
    ('A', 'a01',   0,     0, 100, TRUE),
    ('A', 'a02',   0, 86399,  20, TRUE),
    ('A', 'a03',  30,     0,  50, TRUE),
    ('A', 'a04',  20,     0, 900, FALSE),
    ('A', 'a05', 130,     0,  70, TRUE),
    ('A', 'a06', 130,     1,   5, TRUE),
    ('A', 'a07', 220,     0,  10, TRUE),
    ('A', 'a08', 311,     0,  40, TRUE),
    ('B', 'b01', 130,     0, 200, TRUE),
    ('C', 'c01',   0,     0,  10, TRUE),
    ('C', 'c02',  90,     0,  20, TRUE),
    ('C', 'c03', 180,     0,  30, TRUE),
    ('C', 'c04', 270,     0,  40, TRUE),
    ('C', 'c05', 359,     0,  50, TRUE),
    ('C', 'c06', 360,     0,  60, TRUE),
    ('D', 'd01',   5,     0, 999, FALSE),
    ('D', 'd02',  95,     0,  15, TRUE),
    ('E', 'e01',  10,     0, 500, FALSE)
) AS demo(user_id, order_id, day, second_of_day, cost, delivered);
