USE cafeteria;

-- CONSULTA 1. Listar todos los productos activos.
SELECT id_producto, nombre, categoria, precio, stock
FROM productos
WHERE activo = TRUE
ORDER BY nombre;

-- CONSULTA 2. Buscar un producto por su identificador.
-- Cambia el valor 1 por el id_producto que quieras consultar.
SELECT id_producto, nombre, categoria, precio, stock
FROM productos
WHERE id_producto = 1 AND activo = TRUE;

-- CONSULTA 3. Mostrar los productos de una categoría.
-- En este ejemplo se consultan los productos de la categoría 'cafe'.
SELECT id_producto, nombre, precio, stock
FROM productos
WHERE categoria = 'cafe' AND activo = TRUE
ORDER BY precio;

-- CONSULTA 4. Detectar productos con pocas existencias.
-- El número 5 es el límite de stock que se desea revisar.
SELECT id_producto, nombre, stock
FROM productos
WHERE stock <= 5 AND activo = TRUE
ORDER BY stock ASC;

-- CONSULTA 5. Listar los clientes activos.
SELECT id_cliente, nombre, telefono, email, fecha_registro
FROM clientes
WHERE activo = TRUE
ORDER BY nombre;

-- CONSULTA 6. Consultar ventas con el nombre del cliente y del empleado.
-- LEFT JOIN permite mostrar también ventas de público general (sin cliente registrado).
SELECT v.id_venta, v.fecha,
       COALESCE(c.nombre, 'Público general') AS cliente,
       e.nombre AS empleado, v.metodo_pago, v.total, v.estado
FROM ventas AS v
LEFT JOIN clientes AS c ON v.id_cliente = c.id_cliente
INNER JOIN empleados AS e ON v.id_empleado = e.id_empleado
ORDER BY v.fecha DESC;

-- CONSULTA 7. Consultar los artículos que contiene una venta.
-- Cambia el valor 1 por el id_venta que quieras revisar.
SELECT dv.id_venta, p.nombre AS producto, dv.cantidad,
       dv.precio_unitario, dv.subtotal
FROM detalle_venta AS dv
INNER JOIN productos AS p ON dv.id_producto = p.id_producto
WHERE dv.id_venta = 1;

-- CONSULTA 8. Consultar las ventas de un periodo de fechas.
SELECT id_venta, fecha, metodo_pago, total
FROM ventas
WHERE fecha >= '2026-12-10'
  AND fecha < DATE_ADD('2026-12-13', INTERVAL 1 DAY)
  AND estado = 'completada'
ORDER BY fecha;

-- CONSULTA 9. Obtener los productos más vendidos.
SELECT p.id_producto, p.nombre,
       SUM(dv.cantidad) AS unidades_vendidas,
       SUM(dv.subtotal) AS importe_vendido
FROM detalle_venta AS dv
INNER JOIN productos AS p ON dv.id_producto = p.id_producto
INNER JOIN ventas AS v ON dv.id_venta = v.id_venta
WHERE v.estado = 'completada'
GROUP BY p.id_producto, p.nombre
ORDER BY unidades_vendidas DESC, importe_vendido DESC
LIMIT 5;

-- CONSULTA 10. Calcular cuántas ventas y cuánto dinero se recibió por método de pago.
SELECT metodo_pago,
       COUNT(*) AS numero_ventas,
       SUM(total) AS importe_total
FROM ventas
WHERE estado = 'completada'
GROUP BY metodo_pago
ORDER BY importe_total DESC;
