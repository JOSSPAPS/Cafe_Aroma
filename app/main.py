from datetime import date
from decimal import Decimal
from typing import Literal

import pymysql
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from app.db import get_connection


app = FastAPI(
    title="API Cafetería Aroma",
    version="1.0.0",
    description="API para administrar productos, clientes y ventas de una cafetería.",
)

Categoria = Literal["cafe", "te", "bebida_fria", "alimento", "postre", "otro"]
MetodoPago = Literal["efectivo", "tarjeta", "transferencia"]

# MODELOS: definen y validan la información que recibe la API.
class ProductoInput(BaseModel):
    nombre: str = Field(min_length=2, max_length=80)
    categoria: Categoria
    precio: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    stock: int = Field(ge=0)


class ClienteInput(BaseModel):
    nombre: str = Field(min_length=2, max_length=80)
    telefono: str | None = Field(default=None, max_length=20)
    email: str | None = Field(default=None, max_length=100)


class ItemVenta(BaseModel):
    id_producto: int = Field(gt=0)
    cantidad: int = Field(gt=0)


class VentaInput(BaseModel):
    id_cliente: int | None = Field(default=None, gt=0)
    id_empleado: int = Field(gt=0)
    metodo_pago: MetodoPago
    items: list[ItemVenta] = Field(min_length=1)


@app.get("/")
def raiz():
    """Comprueba que la API está funcionando."""
    return {"mensaje": "API de Cafetería Aroma funcionando"}


# -----------------------------------------------------------------------------
# CONSULTAS DE PRODUCTOS
# -----------------------------------------------------------------------------
@app.get("/productos")
def listar_productos():
    """Consulta 1: muestra el catálogo de productos activos."""
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT id_producto, nombre, categoria, precio, stock "
                "FROM productos WHERE activo = TRUE ORDER BY nombre"
            )
            return cursor.fetchall()


@app.get("/productos/stock-bajo")
def productos_stock_bajo(limite: int = Query(default=5, ge=0)):
    """Consulta 4: muestra productos cuyo stock es igual o menor al límite."""
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT id_producto, nombre, stock FROM productos "
                "WHERE stock <= %s AND activo = TRUE ORDER BY stock ASC",
                (limite,),
            )
            return cursor.fetchall()


@app.get("/productos/categoria/{categoria}")
def productos_por_categoria(categoria: Categoria):
    """Consulta 3: filtra los productos por categoría."""
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT id_producto, nombre, precio, stock FROM productos "
                "WHERE categoria = %s AND activo = TRUE ORDER BY precio",
                (categoria,),
            )
            return cursor.fetchall()


@app.get("/productos/{id_producto}")
def obtener_producto(id_producto: int):
    """Consulta 2: busca un producto específico por su clave primaria."""
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT id_producto, nombre, categoria, precio, stock "
                "FROM productos WHERE id_producto = %s AND activo = TRUE",
                (id_producto,),
            )
            producto = cursor.fetchone()
            if producto is None:
                raise HTTPException(status_code=404, detail="Producto no encontrado")
            return producto


# -----------------------------------------------------------------------------
# CRUD DE PRODUCTOS: CREATE, READ, UPDATE Y DELETE LÓGICO
# -----------------------------------------------------------------------------
@app.post("/productos", status_code=201)
def crear_producto(producto: ProductoInput):
    """CREATE: registra un producto nuevo."""
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO productos (nombre, categoria, precio, stock) "
                "VALUES (%s, %s, %s, %s)",
                (producto.nombre, producto.categoria, producto.precio, producto.stock),
            )
            nuevo_id = cursor.lastrowid
        conn.commit()
    return {"mensaje": "Producto creado", "id_producto": nuevo_id}


@app.put("/productos/{id_producto}")
def actualizar_producto(id_producto: int, producto: ProductoInput):
    """UPDATE: reemplaza los datos editables de un producto activo."""
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT id_producto FROM productos "
                "WHERE id_producto = %s AND activo = TRUE",
                (id_producto,),
            )
            if cursor.fetchone() is None:
                raise HTTPException(status_code=404, detail="Producto no encontrado")

            cursor.execute(
                "UPDATE productos SET nombre = %s, categoria = %s, precio = %s, stock = %s "
                "WHERE id_producto = %s",
                (producto.nombre, producto.categoria, producto.precio, producto.stock, id_producto),
            )
        conn.commit()
    return {"mensaje": "Producto actualizado", "id_producto": id_producto}


@app.delete("/productos/{id_producto}")
def eliminar_producto(id_producto: int):
    """DELETE lógico: desactiva el producto sin borrar su historial de ventas."""
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT id_producto FROM productos "
                "WHERE id_producto = %s AND activo = TRUE",
                (id_producto,),
            )
            if cursor.fetchone() is None:
                raise HTTPException(status_code=404, detail="Producto no encontrado")
            cursor.execute(
                "UPDATE productos SET activo = FALSE WHERE id_producto = %s",
                (id_producto,),
            )
        conn.commit()
    return {"mensaje": "Producto desactivado", "id_producto": id_producto}


# -----------------------------------------------------------------------------
# CONSULTAS Y CRUD DE CLIENTES
# -----------------------------------------------------------------------------
@app.get("/clientes")
def listar_clientes():
    """Consulta 5: muestra los clientes activos."""
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT id_cliente, nombre, telefono, email, fecha_registro "
                "FROM clientes WHERE activo = TRUE ORDER BY nombre"
            )
            return cursor.fetchall()


@app.get("/clientes/{id_cliente}")
def obtener_cliente(id_cliente: int):
    """READ: busca un cliente por su clave primaria."""
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT id_cliente, nombre, telefono, email, fecha_registro "
                "FROM clientes WHERE id_cliente = %s AND activo = TRUE",
                (id_cliente,),
            )
            cliente = cursor.fetchone()
            if cliente is None:
                raise HTTPException(status_code=404, detail="Cliente no encontrado")
            return cliente


@app.post("/clientes", status_code=201)
def crear_cliente(cliente: ClienteInput):
    """CREATE: registra un cliente nuevo."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO clientes (nombre, telefono, email) VALUES (%s, %s, %s)",
                    (cliente.nombre, cliente.telefono, cliente.email),
                )
                nuevo_id = cursor.lastrowid
            conn.commit()
    except pymysql.err.IntegrityError as error:
        if error.args and error.args[0] == 1062:
            raise HTTPException(status_code=409, detail="Ese correo ya está registrado")
        raise
    return {"mensaje": "Cliente creado", "id_cliente": nuevo_id}


@app.put("/clientes/{id_cliente}")
def actualizar_cliente(id_cliente: int, cliente: ClienteInput):
    """UPDATE: modifica los datos de un cliente activo."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT id_cliente FROM clientes "
                    "WHERE id_cliente = %s AND activo = TRUE",
                    (id_cliente,),
                )
                if cursor.fetchone() is None:
                    raise HTTPException(status_code=404, detail="Cliente no encontrado")
                cursor.execute(
                    "UPDATE clientes SET nombre = %s, telefono = %s, email = %s "
                    "WHERE id_cliente = %s",
                    (cliente.nombre, cliente.telefono, cliente.email, id_cliente),
                )
            conn.commit()
    except pymysql.err.IntegrityError as error:
        if error.args and error.args[0] == 1062:
            raise HTTPException(status_code=409, detail="Ese correo ya está registrado")
        raise
    return {"mensaje": "Cliente actualizado", "id_cliente": id_cliente}


@app.delete("/clientes/{id_cliente}")
def eliminar_cliente(id_cliente: int):
    """DELETE lógico: desactiva al cliente y conserva las ventas anteriores."""
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT id_cliente FROM clientes "
                "WHERE id_cliente = %s AND activo = TRUE",
                (id_cliente,),
            )
            if cursor.fetchone() is None:
                raise HTTPException(status_code=404, detail="Cliente no encontrado")
            cursor.execute(
                "UPDATE clientes SET activo = FALSE WHERE id_cliente = %s",
                (id_cliente,),
            )
        conn.commit()
    return {"mensaje": "Cliente desactivado", "id_cliente": id_cliente}


# -----------------------------------------------------------------------------
# CONSULTAS DE VENTAS Y REPORTES
# -----------------------------------------------------------------------------
@app.get("/ventas")
def listar_ventas():
    """Consulta 6: lista ventas y relaciona clientes y empleados."""
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT v.id_venta, v.fecha, "
                "COALESCE(c.nombre, 'Público general') AS cliente, "
                "e.nombre AS empleado, v.metodo_pago, v.total, v.estado "
                "FROM ventas AS v "
                "LEFT JOIN clientes AS c ON v.id_cliente = c.id_cliente "
                "INNER JOIN empleados AS e ON v.id_empleado = e.id_empleado "
                "ORDER BY v.fecha DESC"
            )
            return cursor.fetchall()


@app.get("/ventas/periodo")
def ventas_por_periodo(desde: date, hasta: date):
    """Consulta 8: filtra ventas entre dos fechas, incluyendo todo el último día."""
    if desde > hasta:
        raise HTTPException(status_code=400, detail="La fecha inicial no puede ser posterior a la final")
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT id_venta, fecha, metodo_pago, total FROM ventas "
                "WHERE fecha >= %s AND fecha < DATE_ADD(%s, INTERVAL 1 DAY) "
                "AND estado = 'completada' ORDER BY fecha",
                (desde, hasta),
            )
            return cursor.fetchall()


@app.get("/ventas/{id_venta}/detalle")
def detalle_de_venta(id_venta: int):
    """Consulta 7: devuelve el encabezado de una venta y los productos comprados."""
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT v.id_venta, v.fecha, v.metodo_pago, v.total, v.estado, "
                "COALESCE(c.nombre, 'Público general') AS cliente, e.nombre AS empleado "
                "FROM ventas AS v "
                "LEFT JOIN clientes AS c ON v.id_cliente = c.id_cliente "
                "INNER JOIN empleados AS e ON v.id_empleado = e.id_empleado "
                "WHERE v.id_venta = %s",
                (id_venta,),
            )
            venta = cursor.fetchone()
            if venta is None:
                raise HTTPException(status_code=404, detail="Venta no encontrada")

            cursor.execute(
                "SELECT p.nombre AS producto, dv.cantidad, dv.precio_unitario, dv.subtotal "
                "FROM detalle_venta AS dv "
                "INNER JOIN productos AS p ON dv.id_producto = p.id_producto "
                "WHERE dv.id_venta = %s ORDER BY p.nombre",
                (id_venta,),
            )
            productos = cursor.fetchall()
            return {"venta": venta, "productos": productos}


@app.get("/reportes/productos-mas-vendidos")
def productos_mas_vendidos(limite: int = Query(default=5, ge=1, le=20)):
    """Consulta 9: suma las unidades y el importe vendido por producto."""
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT p.id_producto, p.nombre, "
                "SUM(dv.cantidad) AS unidades_vendidas, "
                "SUM(dv.subtotal) AS importe_vendido "
                "FROM detalle_venta AS dv "
                "INNER JOIN productos AS p ON dv.id_producto = p.id_producto "
                "INNER JOIN ventas AS v ON dv.id_venta = v.id_venta "
                "WHERE v.estado = 'completada' "
                "GROUP BY p.id_producto, p.nombre "
                "ORDER BY unidades_vendidas DESC, importe_vendido DESC LIMIT %s",
                (limite,),
            )
            return cursor.fetchall()


@app.get("/reportes/ventas-por-metodo")
def ventas_por_metodo():
    """Consulta 10: agrupa el número y el importe de ventas por método de pago."""
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT metodo_pago, COUNT(*) AS numero_ventas, SUM(total) AS importe_total "
                "FROM ventas WHERE estado = 'completada' "
                "GROUP BY metodo_pago ORDER BY importe_total DESC"
            )
            return cursor.fetchall()


# -----------------------------------------------------------------------------
# REGISTRO DE VENTAS: transacción para guardar venta, detalle y descontar stock.
# -----------------------------------------------------------------------------
@app.post("/ventas", status_code=201)
def crear_venta(venta: VentaInput):
    """Registra una venta completa y actualiza las existencias de forma segura."""
    # Si el mismo producto viene repetido en el pedido, se suman sus cantidades.
    cantidades_por_producto: dict[int, int] = {}
    for item in venta.items:
        cantidades_por_producto[item.id_producto] = (
            cantidades_por_producto.get(item.id_producto, 0) + item.cantidad
        )

    with get_connection() as conn:
        try:
            with conn.cursor() as cursor:
                # Comprueba que el empleado exista y esté activo.
                cursor.execute(
                    "SELECT id_empleado FROM empleados "
                    "WHERE id_empleado = %s AND activo = TRUE",
                    (venta.id_empleado,),
                )
                if cursor.fetchone() is None:
                    raise HTTPException(status_code=404, detail="Empleado no encontrado o inactivo")

                # El cliente es opcional: si no se envía, la venta será de público general.
                if venta.id_cliente is not None:
                    cursor.execute(
                        "SELECT id_cliente FROM clientes "
                        "WHERE id_cliente = %s AND activo = TRUE",
                        (venta.id_cliente,),
                    )
                    if cursor.fetchone() is None:
                        raise HTTPException(status_code=404, detail="Cliente no encontrado o inactivo")

                lineas = []
                total = Decimal("0.00")

                # FOR UPDATE bloquea temporalmente las filas mientras se valida el stock.
                for id_producto, cantidad in cantidades_por_producto.items():
                    cursor.execute(
                        "SELECT id_producto, nombre, precio, stock FROM productos "
                        "WHERE id_producto = %s AND activo = TRUE FOR UPDATE",
                        (id_producto,),
                    )
                    producto = cursor.fetchone()
                    if producto is None:
                        raise HTTPException(
                            status_code=404,
                            detail=f"El producto {id_producto} no existe o está inactivo",
                        )
                    if producto["stock"] < cantidad:
                        raise HTTPException(
                            status_code=409,
                            detail=f"Stock insuficiente para {producto['nombre']}",
                        )

                    precio = producto["precio"]
                    subtotal = precio * cantidad
                    total += subtotal
                    lineas.append(
                        {
                            "id_producto": id_producto,
                            "cantidad": cantidad,
                            "precio_unitario": precio,
                            "subtotal": subtotal,
                        }
                    )

                # Primero se crea el encabezado de la venta para obtener su ID.
                cursor.execute(
                    "INSERT INTO ventas (id_cliente, id_empleado, metodo_pago, total) "
                    "VALUES (%s, %s, %s, %s)",
                    (venta.id_cliente, venta.id_empleado, venta.metodo_pago, total),
                )
                id_venta = cursor.lastrowid

                # Se guardan las partidas y se descuenta la cantidad vendida del inventario.
                for linea in lineas:
                    cursor.execute(
                        "INSERT INTO detalle_venta "
                        "(id_venta, id_producto, cantidad, precio_unitario, subtotal) "
                        "VALUES (%s, %s, %s, %s, %s)",
                        (
                            id_venta,
                            linea["id_producto"],
                            linea["cantidad"],
                            linea["precio_unitario"],
                            linea["subtotal"],
                        ),
                    )
                    cursor.execute(
                        "UPDATE productos SET stock = stock - %s WHERE id_producto = %s",
                        (linea["cantidad"], linea["id_producto"]),
                    )

            # Confirma todos los cambios juntos: venta, detalle e inventario.
            conn.commit()
        except Exception:
            # Si algo falla, deshace todos los cambios para evitar una venta incompleta.
            conn.rollback()
            raise

    return {
        "mensaje": "Venta registrada correctamente",
        "id_venta": id_venta,
        "total": str(total),
    }
