# Cafetería Aroma — API de punto de venta

## 1. Descripción del proyecto

Cafetería Aroma es un sistema de punto de venta (POS) para administrar el catálogo de productos, clientes, empleados y ventas de una cafetería. El proyecto utiliza **Python, FastAPI, MySQL y Docker Compose**.

La API permite consultar productos y clientes, registrar y actualizar información, desactivar registros, registrar ventas, descontar existencias y obtener reportes básicos.

## 2. Objetivo

Desarrollar una API conectada a una base de datos relacional de cinco tablas, con claves primarias y foráneas, operaciones CRUD, diez consultas SQL y ejecución mediante contenedores.

## 3. Tecnologías

- **Python 3.12:** lenguaje de programación de la API.
- **FastAPI:** framework para crear los servicios web.
- **MySQL 8.4:** sistema gestor de la base de datos.
- **PyMySQL:** biblioteca que permite conectar Python con MySQL.
- **Docker:** crea los contenedores de la aplicación.
- **Docker Compose:** configura y ejecuta los servicios de API y base de datos.

## 4. Estructura de archivos

```text
cafeteria_aroma/
├── app/
│   ├── __init__.py
│   ├── db.py
│   └── main.py
├── db/
│   ├── charset.cnf
│   ├── init.sql
│   └── consultas.sql
├── diagrama_er.mmd
├── GUIA_EXPLICACION.md
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## 5. Diagrama entidad-relación

```mermaid
erDiagram
    CLIENTES ||--o{ VENTAS : realiza
    EMPLEADOS ||--o{ VENTAS : registra
    VENTAS ||--|{ DETALLE_VENTA : contiene
    PRODUCTOS ||--o{ DETALLE_VENTA : aparece_en

    CLIENTES {
        INT id_cliente PK
        VARCHAR nombre
        VARCHAR telefono
        VARCHAR email UK
        DATETIME fecha_registro
        BOOLEAN activo
    }
    EMPLEADOS {
        INT id_empleado PK
        VARCHAR nombre
        ENUM puesto
        VARCHAR usuario UK
        BOOLEAN activo
    }
    PRODUCTOS {
        INT id_producto PK
        VARCHAR nombre
        ENUM categoria
        DECIMAL precio
        INT stock
        BOOLEAN activo
    }
    VENTAS {
        INT id_venta PK
        DATETIME fecha
        INT id_cliente FK
        INT id_empleado FK
        ENUM metodo_pago
        DECIMAL total
        ENUM estado
    }
    DETALLE_VENTA {
        INT id_detalle PK
        INT id_venta FK
        INT id_producto FK
        INT cantidad
        DECIMAL precio_unitario
        DECIMAL subtotal
    }
```

El archivo independiente `diagrama_er.mmd` contiene el mismo diagrama en formato Mermaid.

## 6. Tablas y tipos de datos

La base de datos tiene exactamente cinco tablas:

| Tabla | Función |
|---|---|
| `clientes` | Guarda los datos de los clientes. |
| `empleados` | Guarda a las personas que registran las ventas. |
| `productos` | Almacena el catálogo, precio y existencias. |
| `ventas` | Guarda el encabezado de cada operación de venta. |
| `detalle_venta` | Guarda los productos, cantidades y subtotales que integran cada venta. |

### Relaciones

- Un cliente puede realizar muchas ventas. Una venta puede estar asociada a un cliente o ser de público general.
- Un empleado puede registrar muchas ventas; cada venta tiene un empleado responsable.
- Una venta contiene una o varias partidas en `detalle_venta`.
- Un producto puede aparecer en muchas partidas de venta.

### Tipos de datos principales

- `INT UNSIGNED AUTO_INCREMENT`: entero positivo que MySQL genera automáticamente.
- `VARCHAR(n)`: texto con longitud máxima definida.
- `DECIMAL(10,2)`: número decimal exacto, adecuado para precios y dinero.
- `DATETIME`: fecha y hora.
- `BOOLEAN`: valor verdadero o falso.
- `ENUM`: permite seleccionar solamente uno de los valores establecidos.
- `BOOLEAN` se declara para los campos activos; en MySQL es un sinónimo de `TINYINT(1)`. Los identificadores y cantidades se manejan con `INT`.

Las claves primarias identifican cada registro. Las claves foráneas conectan las tablas y protegen la integridad de los datos. La definición completa de cada columna se encuentra en `db/init.sql`.

## 7. Diez consultas clave

Las diez consultas completas están en `db/consultas.sql`. La API también ofrece rutas para ejecutar estas consultas:

| Núm. | Consulta | Ruta de la API | ¿Para qué sirve? |
|---:|---|---|---|
| 1 | Listar productos activos | `GET /productos` | Muestra el catálogo disponible. |
| 2 | Buscar producto por ID | `GET /productos/{id_producto}` | Recupera un producto específico. |
| 3 | Filtrar por categoría | `GET /productos/categoria/{categoria}` | Muestra, por ejemplo, los cafés o postres. |
| 4 | Productos con stock bajo | `GET /productos/stock-bajo?limite=5` | Identifica productos que necesitan reposición. |
| 5 | Listar clientes activos | `GET /clientes` | Muestra los clientes registrados. |
| 6 | Ventas con cliente y empleado | `GET /ventas` | Combina información de varias tablas mediante JOIN. |
| 7 | Detalle de una venta | `GET /ventas/{id_venta}/detalle` | Muestra los artículos y cantidades de un ticket. |
| 8 | Ventas por periodo | `GET /ventas/periodo?desde=2026-12-10&hasta=2026-12-13` | Filtra las ventas entre dos fechas. |
| 9 | Productos más vendidos | `GET /reportes/productos-mas-vendidos?limite=5` | Suma las unidades vendidas por producto. |
| 10 | Ventas por método de pago | `GET /reportes/ventas-por-metodo` | Agrupa número e importe de ventas por forma de pago. |

## 8. Operaciones CRUD

CRUD significa **Create, Read, Update y Delete**:

| Operación | Método HTTP | Ruta | Acción |
|---|---|---|---|
| Create | POST | `/productos` | Crea un producto. |
| Read | GET | `/productos` o `/productos/{id_producto}` | Consulta productos. |
| Update | PUT | `/productos/{id_producto}` | Actualiza un producto. |
| Delete | DELETE | `/productos/{id_producto}` | Desactiva un producto. |
| Create | POST | `/clientes` | Crea un cliente. |
| Read | GET | `/clientes` o `/clientes/{id_cliente}` | Consulta clientes. |
| Update | PUT | `/clientes/{id_cliente}` | Actualiza un cliente. |
| Delete | DELETE | `/clientes/{id_cliente}` | Desactiva un cliente. |
| Create | POST | `/ventas` | Registra una venta con sus partidas. |

**Importante:** los DELETE de productos y clientes son lógicos: cambian `activo` a `FALSE`, pero no borran físicamente el registro. Así se conserva el historial de ventas.

## 9. Ejecución con Docker

Requisitos: tener Docker Desktop o Docker Engine con el complemento Docker Compose.

Desde la carpeta `cafeteria_aroma`, ejecutar:

```bash
docker compose up --build -d
```

Comprobar que los dos contenedores estén activos:

```bash
docker compose ps
```

Abrir la documentación interactiva de FastAPI:

- API: <http://localhost:8000>
- Swagger UI: <http://localhost:8000/docs>
- ReDoc: <http://localhost:8000/redoc>

Para detener los contenedores:

```bash
docker compose down
```

Para borrar también el volumen de MySQL y volver a crear la base desde cero:

```bash
docker compose down -v
docker compose up --build -d
```

**Advertencia:** `docker compose down -v` elimina los datos guardados en el volumen de la base de datos. Utilizarlo solamente cuando se quiera reiniciar la información de prueba.

## 10. Datos de prueba

El script `db/init.sql` crea cinco tablas y agrega:

- 4 clientes.
- 3 empleados.
- 6 productos.
- 4 ventas.
- 7 partidas de venta.

MySQL ejecuta `init.sql` automáticamente la primera vez que se crea el volumen `mysql_data`.

## 11. Ejemplo para registrar una venta

En Swagger, abrir `POST /ventas` y enviar:

```json
{
  "id_cliente": 1,
  "id_empleado": 2,
  "metodo_pago": "efectivo",
  "items": [
    {"id_producto": 1, "cantidad": 2},
    {"id_producto": 5, "cantidad": 1}
  ]
}
```

La API consulta los precios actuales, valida el inventario, calcula el total, registra la venta, guarda sus partidas y descuenta las existencias. Todos esos cambios se confirman juntos mediante una transacción.

## 12. Archivos de apoyo

- `GUIA_EXPLICACION.md`: explicación del funcionamiento del proyecto, archivos, tablas, consultas, CRUD y posibles preguntas de evaluación.
- `diagrama_er.mmd`: diagrama entidad-relación independiente.
- `db/consultas.sql`: las diez consultas SQL comentadas.
