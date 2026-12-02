USE smartlogix;

START TRANSACTION;

INSERT INTO roles (role_id, role_name) VALUES
    (1, 'admin'),
    (2, 'user'),
    (3, 'owner');

INSERT INTO warehouses (warehouse_id, name, code, location) VALUES
    (1, 'Main Warehouse', 'MAIN', 'Main storage area'),
    (2, 'Packaging Warehouse', 'PACK', 'Packaging area');

INSERT INTO products (product_id, sku, name, description) VALUES
    (1, 'WOOD-001', 'Wooden Panel', 'Standard wooden panel'),
    (2, 'METAL-001', 'Metal Screw', 'Standard metal screw'),
    (3, 'PACK-001', 'Packaging Box', 'Cardboard packaging box'),
    (4, 'LABEL-001', 'Barcode Label', 'Product identification label'),
    (5, 'SAFETY-001', 'Protective Gloves', 'Available for future receipts');

INSERT INTO users
    (user_id, first_name, last_name, email, username, password_hash, role_id, warehouse_id)
VALUES
    (1, 'Demo', 'Owner', 'admin@example.com', 'admin', '$argon2id$v=19$m=65536,t=3,p=4$ZWTHJA8saEVtStlty2OTXg$8sQqD8/tMC3Xnu6pXsYeTIJZOAfgbxYcnj1F4G248ps', 3, NULL),
    (2, 'Alex', 'Main', 'main@example.com', 'main_operator', '$argon2id$v=19$m=65536,t=3,p=4$iaKX8en5S61Z3VY7znPNCg$Ov6zkEHE5dWOkS+6r7wRZCpA4aOLO/ozr2k//ZIxOqE', 2, 1),
    (3, 'Mira', 'Packaging', 'pack@example.com', 'pack_operator', '$argon2id$v=19$m=65536,t=3,p=4$Q0kAq4zy50yH9e9iQKjaNg$syJDaaCwjumQbpI3AWxvDqYxJcguc/ZSDfhweFpxu+c', 2, 2);

INSERT INTO stock_movements
    (movement_id, product_id, movement_type, from_warehouse_id, to_warehouse_id, quantity, created_by, note)
VALUES
    (1, 1, 'RECEIVE', NULL, 1, 12, 1, 'Initial Main stock'),
    (2, 1, 'RECEIVE', NULL, 2, 3, 1, 'Initial Packaging stock'),
    (3, 1, 'RECEIVE', NULL, 1, 8, 2, 'Additional Main delivery'),
    (4, 1, 'TRANSFER', 1, 2, 5, 2, 'Transfer to Packaging'),
    (5, 1, 'ISSUE', 2, NULL, 6, 3, 'Packaging dispatch'),
    (6, 2, 'RECEIVE', NULL, 1, 100, 1, 'Initial Main stock'),
    (7, 2, 'RECEIVE', NULL, 2, 40, 1, 'Initial Packaging stock'),
    (8, 2, 'TRANSFER', 1, 2, 20, 2, 'Replenish Packaging'),
    (9, 2, 'ISSUE', 2, NULL, 15, 3, 'Order dispatch'),
    (10, 3, 'RECEIVE', NULL, 2, 60, 3, 'New packaging boxes'),
    (11, 3, 'ISSUE', 2, NULL, 8, 3, 'Used for packing'),
    (12, 4, 'RECEIVE', NULL, 1, 25, 2, 'New labels'),
    (13, 4, 'TRANSFER', 1, 2, 10, 2, 'Labels sent to Packaging');

INSERT INTO inventory (warehouse_id, product_id, quantity) VALUES
    (1, 1, 15),
    (1, 2, 80),
    (1, 4, 15),
    (2, 1, 2),
    (2, 2, 45),
    (2, 3, 52),
    (2, 4, 10);

COMMIT;
