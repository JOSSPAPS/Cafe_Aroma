CREATE DATABASE IF NOT EXISTS cafeteria
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_0900_ai_ci;
USE cafeteria;

-- TABLA 1: clientes que realizan compras en la cafetería.
CREATE TABLE clientes (
    id_cliente INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(80) NOT NULL,
    telefono VARCHAR(20) NULL,
    email VARCHAR(100) NULL UNIQUE,
    fecha_registro DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    activo BOOLEAN NOT NULL DEFAULT TRUE
) ENGINE=InnoDB;

-- TABLA 2: empleados que atienden y registran las ventas.
CREATE TABLE empleados (
    id_empleado INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(80) NOT NULL,
    puesto ENUM('administrador', 'barista', 'cajero') NOT NULL DEFAULT 'cajero',
    usuario VARCHAR(40) NOT NULL UNIQUE,
    activo BOOLEAN NOT NULL DEFAULT TRUE
) ENGINE=InnoDB;

-- TABLA 3: catálogo de productos y existencias.
CREATE TABLE productos (
    id_producto INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(80) NOT NULL,
    categoria ENUM('cafe', 'te', 'bebida_fria', 'alimento', 'postre', 'otro') NOT NULL,
    precio DECIMAL(10,2) NOT NULL,
    stock INT UNSIGNED NOT NULL DEFAULT 0,
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT chk_producto_precio CHECK (precio > 0)
) ENGINE=InnoDB;

-- TABLA 4: encabezado de cada venta.
CREATE TABLE ventas (
    id_venta INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    fecha DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    id_cliente INT UNSIGNED NULL,
    id_empleado INT UNSIGNED NOT NULL,
    metodo_pago ENUM('efectivo', 'tarjeta', 'transferencia') NOT NULL,
    total DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    estado ENUM('completada', 'cancelada') NOT NULL DEFAULT 'completada',
    CONSTRAINT chk_venta_total CHECK (total >= 0),
    CONSTRAINT fk_ventas_clientes
        FOREIGN KEY (id_cliente) REFERENCES clientes(id_cliente)
        ON UPDATE CASCADE ON DELETE SET NULL,
    CONSTRAINT fk_ventas_empleados
        FOREIGN KEY (id_empleado) REFERENCES empleados(id_empleado)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    INDEX idx_ventas_fecha (fecha),
    INDEX idx_ventas_metodo_pago (metodo_pago)
) ENGINE=InnoDB;

-- TABLA 5: productos que integran cada venta (detalle o partidas).
CREATE TABLE detalle_venta (
    id_detalle INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    id_venta INT UNSIGNED NOT NULL,
    id_producto INT UNSIGNED NOT NULL,
    cantidad INT UNSIGNED NOT NULL,
    precio_unitario DECIMAL(10,2) NOT NULL,
    subtotal DECIMAL(10,2) NOT NULL,
    CONSTRAINT chk_detalle_cantidad CHECK (cantidad > 0),
    CONSTRAINT chk_detalle_precio CHECK (precio_unitario > 0),
    CONSTRAINT chk_detalle_subtotal CHECK (subtotal >= 0),
    CONSTRAINT uq_venta_producto UNIQUE (id_venta, id_producto),
    CONSTRAINT fk_detalle_ventas
        FOREIGN KEY (id_venta) REFERENCES ventas(id_venta)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_detalle_productos
        FOREIGN KEY (id_producto) REFERENCES productos(id_producto)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    INDEX idx_detalle_producto (id_producto)
) ENGINE=InnoDB;

-- DATOS DE EJEMPLO: 4 clientes, 3 empleados, 6 productos, 4 ventas y 7 partidas.
INSERT INTO clientes (id_cliente, nombre, telefono, email) VALUES
(1, 'Laura Gómez', '2221001001', 'laura@gmail.com'),
(2, 'Daniel Ruiz', '2221001002', 'daniel@gmail.com'),
(3, 'Fernanda Cruz', '2221001003', 'fernanda@gmail.com'),
(4, 'Miguel Sánchez', '2221001004', 'miguel@gmail.com');

INSERT INTO empleados (id_empleado, nombre, puesto, usuario) VALUES
(1, 'Mariana López', 'administrador', 'mariana'),
(2, 'José Pérez', 'barista', 'jose'),
(3, 'Ana Torres', 'cajero', 'ana');

-- El stock representa las existencias actuales de este conjunto de datos de demostración.
INSERT INTO productos (id_producto, nombre, categoria, precio, stock) VALUES
(1, 'Café americano', 'cafe', 35.00, 24),
(2, 'Latte', 'cafe', 50.00, 19),
(3, 'Capuchino', 'cafe', 48.00, 19),
(4, 'Té chai', 'te', 42.00, 14),
(5, 'Brownie', 'postre', 28.00, 27),
(6, 'Croissant', 'alimento', 32.00, 19);

INSERT INTO ventas (id_venta, fecha, id_cliente, id_empleado, metodo_pago, total, estado) VALUES
(1, '2026-12-10 10:15:00', 1, 2, 'efectivo', 63.00, 'completada'),
(2, '2026-12-11 11:30:00', 2, 3, 'tarjeta', 82.00, 'completada'),
(3, '2026-12-12 12:05:00', NULL, 2, 'efectivo', 90.00, 'completada'),
(4, '2026-12-13 16:20:00', 3, 1, 'transferencia', 56.00, 'completada');

INSERT INTO detalle_venta (id_detalle, id_venta, id_producto, cantidad, precio_unitario, subtotal) VALUES
(1, 1, 1, 1, 35.00, 35.00),
(2, 1, 5, 1, 28.00, 28.00),
(3, 2, 2, 1, 50.00, 50.00),
(4, 2, 6, 1, 32.00, 32.00),
(5, 3, 3, 1, 48.00, 48.00),
(6, 3, 4, 1, 42.00, 42.00),
(7, 4, 5, 2, 28.00, 56.00);
