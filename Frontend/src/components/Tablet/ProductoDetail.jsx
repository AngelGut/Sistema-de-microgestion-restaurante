import { useEffect, useState } from 'react';
import { obtenerProducto } from '../../services/productoService';
import { Modal } from '../Common/Modal';
import { Loading } from '../Common/Loading';
import { Icon } from '../Common/Icon';
import { useToast } from '../Common/Toast';
import { formatPrecio } from '../../utils/formatters';

export function ProductoDetail({
  productoId,
  isOpen,
  onClose,
  onAgregar,
  valoresIniciales,
  onGuardar,
}) {
  const { addToast } = useToast();
  const [producto, setProducto] = useState(null);
  const [loading, setLoading] = useState(true);
  const [cantidad, setCantidad] = useState(1);
  const [especificaciones, setEspecificaciones] = useState({});
  const [adicionalesSeleccionados, setAdicionalesSeleccionados] = useState([]);
  const modoEdicion = !!valoresIniciales;

  useEffect(() => {
    if (!isOpen || !productoId) return;

    setLoading(true);
    setCantidad(valoresIniciales?.cantidad || 1);
    setEspecificaciones(valoresIniciales?.especificaciones || {});
    setAdicionalesSeleccionados([]);

    obtenerProducto(productoId)
      .then((data) => {
        setProducto(data);
        if (valoresIniciales?.adicionalesNombres?.length) {
          setAdicionalesSeleccionados(
            (data.adicionales || []).filter((a) =>
              valoresIniciales.adicionalesNombres.includes(a.nombre)
            )
          );
        }
      })
      .catch((err) => {
        addToast(err.response?.data?.detail || 'Error al cargar el producto', 'error');
        onClose();
      })
      .finally(() => setLoading(false));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isOpen, productoId]);

  const toggleIngrediente = (nombre) => {
    setEspecificaciones((prev) => ({ ...prev, [nombre]: !prev[nombre] }));
  };

  const toggleAdicional = (adicional) => {
    setAdicionalesSeleccionados((prev) =>
      prev.some((a) => a.id === adicional.id)
        ? prev.filter((a) => a.id !== adicional.id)
        : [...prev, adicional]
    );
  };

  const totalAdicionales = adicionalesSeleccionados.reduce((sum, a) => sum + a.precio_extra, 0);
  const totalItem = producto ? (producto.precio + totalAdicionales) * cantidad : 0;

  const handleAgregar = () => {
    if (modoEdicion) {
      onGuardar({ cantidad, especificaciones, adicionalesSeleccionados });
    } else {
      onAgregar({ producto, cantidad, especificaciones, adicionalesSeleccionados });
    }
    onClose();
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title={producto?.nombre || 'Producto'}
      footer={
        !loading &&
        producto && (
          <button
            onClick={handleAgregar}
            className="w-full h-touch-target bg-primary text-on-primary font-inter text-label-xl rounded-lg flex items-center justify-center gap-2 active:scale-95"
          >
            <Icon name={modoEdicion ? 'save' : 'add_shopping_cart'} />
            {modoEdicion ? 'Guardar Cambios' : 'Agregar'} · {formatPrecio(totalItem)}
          </button>
        )
      }
    >
      {loading || !producto ? (
        <Loading texto="Cargando producto..." />
      ) : (
        <div className="flex flex-col gap-6">
          {producto.descripcion && (
            <p className="font-inter text-body-md text-on-surface-variant m-0">
              {producto.descripcion}
            </p>
          )}

          <div className="flex items-center gap-4">
            <span className="font-inter text-label-md text-on-surface">Cantidad</span>
            <button
              onClick={() => setCantidad((c) => Math.max(1, c - 1))}
              className="w-10 h-10 rounded-lg border border-outline-variant bg-surface flex items-center justify-center active:scale-95"
            >
              <Icon name="remove" className="text-lg" />
            </button>
            <span className="font-inter text-label-xl min-w-[24px] text-center">{cantidad}</span>
            <button
              onClick={() => setCantidad((c) => c + 1)}
              className="w-10 h-10 rounded-lg border border-outline-variant bg-surface flex items-center justify-center active:scale-95"
            >
              <Icon name="add" className="text-lg" />
            </button>
          </div>

          {producto.ingredientes?.length > 0 && (
            <div>
              <h4 className="font-inter text-label-xl mb-3 border-b border-outline-variant pb-2">
                Ingredientes
              </h4>
              <div className="flex flex-col gap-1">
                {producto.ingredientes.map((ing) => (
                  <label
                    key={ing.id}
                    className="flex items-center gap-3 py-2 cursor-pointer font-inter text-body-md"
                  >
                    <input
                      type="checkbox"
                      checked={!!especificaciones[ing.nombre]}
                      onChange={() => toggleIngrediente(ing.nombre)}
                      className="w-6 h-6 rounded border-outline-variant text-primary focus:ring-primary"
                    />
                    {ing.nombre}
                  </label>
                ))}
              </div>
            </div>
          )}

          {producto.adicionales?.length > 0 && (
            <div>
              <h4 className="font-inter text-label-xl mb-3 border-b border-outline-variant pb-2">
                Adicionales
              </h4>
              <div className="flex flex-col gap-1">
                {producto.adicionales.map((ad) => (
                  <label
                    key={ad.id}
                    className="flex items-center justify-between py-2 cursor-pointer font-inter text-body-md"
                  >
                    <span className="flex items-center gap-3">
                      <input
                        type="checkbox"
                        checked={adicionalesSeleccionados.some((a) => a.id === ad.id)}
                        onChange={() => toggleAdicional(ad)}
                        className="w-6 h-6 rounded border-outline-variant text-primary focus:ring-primary"
                      />
                      {ad.nombre}
                    </span>
                    <span className="text-primary">+{formatPrecio(ad.precio_extra)}</span>
                  </label>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </Modal>
  );
}

export default ProductoDetail;
