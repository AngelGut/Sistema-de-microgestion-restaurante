import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.config.database import Base
from app.models import Mesa, Categoria, Producto, Usuario, Adicional
from app.services.usuario_service import hash_password

# Motor SQLite en memoria para tests independientes
TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db_session():
    """Crea una base de datos limpia para cada test y la destruye al finalizar."""
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture
def datos_semilla(db_session):
    """Crea registros base para las pruebas (mesas, usuarios, productos, categorias)."""
    # 1. Mesas
    mesa1 = Mesa(numero=1, capacidad=4, estado="disponible")
    mesa2 = Mesa(numero=2, capacidad=2, estado="disponible")
    db_session.add_all([mesa1, mesa2])

    # 2. Usuarios
    admin = Usuario(
        nombre="Admin Test",
        username="admin_test",
        password_hash=hash_password("admin123"),
        rol="admin",
        activo=True
    )
    mesero = Usuario(
        nombre="Mesero Test",
        username="mesero_test",
        password_hash=hash_password("mesero123"),
        rol="mesero",
        activo=True
    )
    db_session.add_all([admin, mesero])

    # 3. Categoría y Productos
    cat_comidas = Categoria(nombre="Comidas", orden=1)
    db_session.add(cat_comidas)
    db_session.commit()

    prod1 = Producto(
        nombre="Hamburguesa Clásica",
        precio=10.0,
        categoria_id=cat_comidas.id,
        activo=True
    )
    prod_inactivo = Producto(
        nombre="Plato Agotado",
        precio=15.0,
        categoria_id=cat_comidas.id,
        activo=False
    )
    db_session.add_all([prod1, prod_inactivo])
    db_session.commit()

    # 4. Adicional
    adic1 = Adicional(
        producto_id=prod1.id,
        nombre="Extra Queso",
        precio_extra=2.5
    )
    db_session.add(adic1)
    db_session.commit()

    return {
        "mesa1": mesa1,
        "mesa2": mesa2,
        "admin": admin,
        "mesero": mesero,
        "cat_comidas": cat_comidas,
        "prod1": prod1,
        "prod_inactivo": prod_inactivo,
        "adic1": adic1
    }
