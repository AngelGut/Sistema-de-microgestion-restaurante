import { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { listarCategorias, listarProductos } from '../../services/productoService';
import { urlArchivo } from '../../services/api';
import { useApp } from '../../context/AppContext';
import { ProductoDetail } from './ProductoDetail';
import { CarritoView } from './CarritoView';
import { useMesasBasePath } from '../../hooks/useMesasBasePath';
import { Loading } from '../Common/Loading';
import { Icon } from '../Common/Icon';
import { useToast } from '../Common/Toast';
import { formatPrecio } from '../../utils/formatters';

export function MenuScreen() {
  const { cuentaId } = useParams();
  const navigate = useNavigate();
  const base = useMesasBasePath();
  const { carrito, agregarAlCarrito } = useApp();
  const { addToast } = useToast();

  const [categorias, setCategorias] = useState([]);
  const [productos, setProductos] = useState([]);
  const [selectedCat, setSelectedCat] = useState(null);
  const [loading, setLoading] = useState(true);
  const [productoSeleccionado, setProductoSeleccionado] = useState(null);
  const [carritoAbierto, setCarritoAbierto] = useState(false);

  useEffect(() => {
    Promise.all([listarCategorias(), listarProductos()])
      .then(([cats, prods]) => {
        setCategorias(cats);
        setProductos(prods.filter((p) => p.activo));
        if (cats.length > 0) setSelectedCat(cats[0].id);
      })
      .catch((err) => {
        addToast(err.response?.data?.detail || 'Error al cargar el menú', 'error');
      })
      .finally(() => setLoading(false));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const categoriaActual = categorias.find((c) => c.id === selectedCat);
  const prodFiltrados = selectedCat
    ? productos.filter((p) => p.categoria_id === selectedCat)
    : productos;

  if (loading) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <Loading texto="Cargando menú..." />
      </div>
    );
  }

  return (
    <>
      <section className="flex-1 flex flex-col min-w-0 overflow-hidden">
        <header className="h-16 shrink-0 flex items-center justify-between px-margin-mobile md:px-margin-desktop border-b border-outline-variant bg-surface">
          <h1 className="font-montserrat text-headline-md text-on-surface">Menú</h1>
          <button
            onClick={() => setCarritoAbierto(true)}
            className="h-11 px-4 bg-primary text-on-primary rounded-lg flex items-center gap-2 font-inter text-label-md"
          >
            <Icon name="shopping_cart" /> {carrito.length}
          </button>
        </header>

        <div className="flex-1 overflow-y-auto p-margin-mobile lg:p-margin-desktop">
          <h2 className="font-montserrat text-headline-lg mb-4 text-on-background">Categorías</h2>
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4 mb-8">
            {categorias.map((cat) => {
              const activa = selectedCat === cat.id;
              return (
                <button
                  key={cat.id}
                  onClick={() => setSelectedCat(cat.id)}
                  className={`min-w-0 p-3 sm:p-6 rounded-xl shadow-sm hover:shadow-md transition-shadow flex flex-col items-center justify-center gap-2 sm:gap-3 min-h-28 ${
                    activa
                      ? 'bg-primary-container text-on-primary-container'
                      : 'bg-surface-container text-on-surface border border-outline-variant'
                  }`}
                >
                  <Icon name="restaurant" className={`text-4xl ${activa ? '' : 'text-primary'}`} />
                  <span className="w-full truncate text-center font-inter text-label-xl">{cat.nombre}</span>
                </button>
              );
            })}
          </div>

          <h2 className="font-montserrat text-headline-lg mb-4 text-on-background">
            {categoriaActual?.nombre || 'Productos'}
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
            {prodFiltrados.map((prod) => (
              <div
                key={prod.id}
                className="bg-surface-container-lowest border border-outline-variant rounded-xl overflow-hidden shadow-sm flex flex-col"
              >
                <div className="h-32 bg-surface-variant relative flex items-center justify-center">
                  {prod.imagen_url ? (
                    <img
                      src={urlArchivo(prod.imagen_url)}
                      alt={prod.nombre}
                      className="w-full h-full object-cover"
                    />
                  ) : (
                    <Icon name="restaurant_menu" className="text-5xl text-on-surface-variant/40" />
                  )}
                  <div className="absolute top-2 right-2 bg-surface text-primary font-inter text-label-md px-3 py-1 rounded-full shadow-sm">
                    {formatPrecio(prod.precio)}
                  </div>
                </div>
                <div className="p-4 flex flex-col flex-1">
                  <h3 className="font-inter text-label-xl mb-1 break-words">{prod.nombre}</h3>
                  {prod.descripcion && (
                    <p className="font-inter text-body-md text-on-surface-variant mb-4 line-clamp-2">
                      {prod.descripcion}
                    </p>
                  )}
                  <button
                    onClick={() => setProductoSeleccionado(prod.id)}
                    className="mt-auto bg-surface-container-high hover:bg-primary hover:text-on-primary text-primary border border-outline-variant hover:border-primary transition-colors py-2 rounded-lg font-inter text-label-md h-touch-target flex items-center justify-center gap-2"
                  >
                    <Icon name="add" /> Seleccionar
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      <ProductoDetail
        productoId={productoSeleccionado}
        isOpen={!!productoSeleccionado}
        onClose={() => setProductoSeleccionado(null)}
        onAgregar={agregarAlCarrito}
      />

      <CarritoView
        cuentaId={cuentaId}
        isOpen={carritoAbierto}
        onClose={() => setCarritoAbierto(false)}
        onEnviado={() => navigate(`${base}/cuenta/${cuentaId}`)}
      />
    </>
  );
}

export default MenuScreen;
