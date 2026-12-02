CREATE DATABASE IF NOT EXISTS smartlogix
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE smartlogix;

SET NAMES utf8mb4 COLLATE utf8mb4_unicode_ci;
SET default_storage_engine = InnoDB;


CREATE TABLE roles (
    role_id INT NOT NULL AUTO_INCREMENT,
    role_name VARCHAR(20) NOT NULL UNIQUE,
    PRIMARY KEY (role_id)
);


CREATE TABLE warehouses (
    warehouse_id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    code VARCHAR(20) NOT NULL UNIQUE,
    location VARCHAR(255) NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    PRIMARY KEY (warehouse_id)
);


CREATE TABLE products (
    product_id INT NOT NULL AUTO_INCREMENT,
    sku VARCHAR(50) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL,
    description TEXT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    PRIMARY KEY (product_id)
);


CREATE TABLE users (
    user_id INT NOT NULL AUTO_INCREMENT,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    username VARCHAR(30) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role_id INT NOT NULL,
    warehouse_id INT NULL,
    is_blocked BOOLEAN NOT NULL DEFAULT FALSE,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (user_id),

    CONSTRAINT fk_users_role
        FOREIGN KEY (role_id) REFERENCES roles(role_id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_users_warehouse
        FOREIGN KEY (warehouse_id) REFERENCES warehouses(warehouse_id)
        ON DELETE RESTRICT
);


CREATE TABLE user_sessions (
    token_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
    user_id INT NOT NULL,
    expires_at DATETIME NOT NULL,

    PRIMARY KEY (token_hash),
    INDEX idx_sessions_user_expiry (user_id, expires_at),

    CONSTRAINT fk_sessions_user
        FOREIGN KEY (user_id) REFERENCES users(user_id)
        ON DELETE CASCADE
);


CREATE TABLE inventory (
    warehouse_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL DEFAULT 0,

    PRIMARY KEY (warehouse_id, product_id),

    CONSTRAINT fk_inventory_warehouse
        FOREIGN KEY (warehouse_id) REFERENCES warehouses(warehouse_id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_inventory_product
        FOREIGN KEY (product_id) REFERENCES products(product_id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_inventory_quantity
        CHECK (quantity >= 0)
);


CREATE TABLE stock_movements (
    movement_id INT NOT NULL AUTO_INCREMENT,
    product_id INT NOT NULL,
    movement_type VARCHAR(12) NOT NULL,
    from_warehouse_id INT NULL,
    to_warehouse_id INT NULL,
    quantity INT NOT NULL,
    created_by INT NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    note VARCHAR(255) NULL,

    PRIMARY KEY (movement_id),

    CONSTRAINT fk_movements_product
        FOREIGN KEY (product_id) REFERENCES products(product_id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_movements_from_warehouse
        FOREIGN KEY (from_warehouse_id) REFERENCES warehouses(warehouse_id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_movements_to_warehouse
        FOREIGN KEY (to_warehouse_id) REFERENCES warehouses(warehouse_id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_movements_user
        FOREIGN KEY (created_by) REFERENCES users(user_id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_movements_quantity
        CHECK (quantity > 0),

    CONSTRAINT chk_movements_type
        CHECK (movement_type IN ('RECEIVE', 'TRANSFER', 'ISSUE')),

    CONSTRAINT chk_movements_warehouses
        CHECK (
            (movement_type = 'RECEIVE'
                AND from_warehouse_id IS NULL
                AND to_warehouse_id IS NOT NULL)
            OR
            (movement_type = 'TRANSFER'
                AND from_warehouse_id IS NOT NULL
                AND to_warehouse_id IS NOT NULL
                AND from_warehouse_id <> to_warehouse_id)
            OR
            (movement_type = 'ISSUE'
                AND from_warehouse_id IS NOT NULL
                AND to_warehouse_id IS NULL)
        )
);
