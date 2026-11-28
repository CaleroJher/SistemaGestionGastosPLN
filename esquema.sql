CREATE TABLE categorias (
    id_categoria SERIAL PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL UNIQUE,
    descripcion VARCHAR(200)
);

CREATE TABLE movimientos (
    id_movimiento SERIAL PRIMARY KEY,
    id_categoria INTEGER NOT NULL,
    concepto VARCHAR(150) NOT NULL,
    tipo_movimiento VARCHAR(20) NOT NULL,
    monto NUMERIC(12, 2) NOT NULL,
    fecha DATE NOT NULL,

    FOREIGN KEY (id_categoria)
        REFERENCES categorias(id_categoria),

    CHECK (monto > 0),

    CHECK (tipo_movimiento IN (
        'gasto',
        'ingreso',
        'devolucion'
    ))
);

CREATE TABLE presupuestos (
    id_presupuesto SERIAL PRIMARY KEY,
    id_categoria INTEGER NOT NULL,
    monto_limite NUMERIC(12, 2) NOT NULL,
    mes INTEGER NOT NULL,
    anio INTEGER NOT NULL,

    FOREIGN KEY (id_categoria)
        REFERENCES categorias(id_categoria),

    CHECK (monto_limite > 0),
    CHECK (mes BETWEEN 1 AND 12),
    CHECK (anio > 0),

    UNIQUE (id_categoria, mes, anio)
);

ALTER TABLE categorias ENABLE ROW LEVEL SECURITY;
ALTER TABLE movimientos ENABLE ROW LEVEL SECURITY;
ALTER TABLE presupuestos ENABLE ROW LEVEL SECURITY;

INSERT INTO categorias (nombre, descripcion)
VALUES
    ('Alimentación', 'Comidas y bebidas'),
    ('Transporte', 'Pasajes, taxis y combustible'),
    ('Estudios', 'Materiales y gastos académicos'),
    ('Vestimenta', 'Ropa y calzado'),
    ('Entretenimiento', 'Cine, juegos y actividades recreativas'),
    ('Salud', 'Medicamentos y atención médica'),
    ('Servicios', 'Internet, agua, electricidad y otros servicios'),
    ('Ingresos', 'Salarios y otros ingresos'),
    ('Otros', 'Movimientos sin una categoría específica');