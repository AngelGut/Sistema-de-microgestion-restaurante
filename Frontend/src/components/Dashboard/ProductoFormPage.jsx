import { useEffect, useRef, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import {
  obtenerProducto,
  crearProducto,
  actualizarProducto,
  listarCategorias,
  crearCategoria,
  eliminarCategoria,
  agregarIngrediente,
  eliminarIngrediente,
  listarCatalogoIngredientes,
  agregarAdicional,
  eliminarAdicional,
  listarCatalogoAdicionales,
  subirFotoProducto,
} from '../../services/productoService';
import { urlArchivo } from '../../services/api';
import { Modal } from '../Common/Modal';
import { Loading } from '../Common/Loading';
import { Icon } from '../Common/Icon';
import { useToast } from '../Common/Toast';
import { formatPrecio } from '../../utils/formatters';
import { validarPrecio } from '../../utils/validators';

const FORM_INICIAL = { nombre: '', categoria_id: '', precio: '', descripcion: '' };

export function ProductoFormPage() {
  const { productoId } = useParams();
  const esNuevo = !productoId;
  const navigate = useNavigate();
  const { addToast } = useToast();
  const fileInputRef = useRef(null);

  const [categorias, setCategorias] = useState([]);
  const [producto, setProducto] = useState(null);
  const [loading, setLoading] = useState(true);
  const [guardando, setGuardando] = useState(false);
  const [subiendoFoto, setSubiendoFoto] = useState(false);
  const [form, setForm] = useState(FORM_INICIAL);

  const [catalogoIngredientes, setCatalogoIngredientes] = useState([]);
  const [catalogoAdicionales, setCatalogoAdicionales] = useState([]);

  const [modalCategoria, setModalCategoria] = useState(false);
  const [nombreCategoria, setNombreCategoria] = useState('');

  const [modalIngrediente, setModalIngrediente] = useState(false);
  const [nombreIngrediente, setNombreIngrediente] = useState('');

  const [nombreAdicional, setNombreAdicional] = useState('');
  const [precioAdicional, setPrecioAdicional] = useState('');
  const [agregandoAdicional, setAgregandoAdicional] = useState(false);

  const cargarCategorias = () => listarCategorias().then(setCategorias);
  const cargarCatalogos = () => {
    // Solo son sugerencias; si fallan no bloquean el formulario.
    listarCatalogoIngredientes().then(setCatalogoIngredientes).catch(() => {});
    listarCatalogoAdicionales().then(setCatalogoAdicionales).catch(() => {});
  };

  const cargarProducto = async () => {
    if (esNuevo) {
      setLoading(false);
      return;
    }
    try {
      const detalle = await obtenerProducto(productoId);
      setProducto(detalle);
      setForm({
        nombre: detalle.nombre,
        categoria_id: detalle.categoria_id,
        precio: detalle.precio,
        descripcion: detalle.descripcion || '',
      });
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al cargar el producto', 'error');
      navigate('/dashboard/menu');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    cargarCategorias();
    cargarCatalogos();
    cargarProducto();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [productoId]);

  const handleCambiarNombreAdicional = (valor) => {
    setNombreAdicional(valor);
    const sugerido = catalogoAdicionales.find((a) => a.nombre === valor);
    if (sugerido) setPrecioAdicional(String(sugerido.precio_extra));
  };

  const handleGuardar = async (e) => {
    e.preventDefault();
    const errorPrecio = validarPrecio(form.precio);
    if (errorPrecio) {
      addToast(errorPrecio, 'error');
      return;
    }
    if (!form.categoria_id) {
      addToast('Selecciona una categoría', 'error');
      return;
    }

    setGuardando(true);
    try {
      if (esNuevo) {
        const nuevo = await crearProducto({
          nombre: form.nombre,
          precio: Number(form.precio),
          categoria_id: Number(form.categoria_id),
          descripcion: form.descripcion || null,
        });
        addToast('Producto creado', 'success');
        navigate(`/dashboard/menu/${nuevo.id}`, { replace: true });
      } else {
        await actualizarProducto(productoId, {
          nombre: form.nombre,
          precio: Number(form.precio),
          descripcion: form.descripcion || null,
        });
        addToast('Cambios guardados', 'success');
        cargarProducto();
      }
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al guardar', 'error');
    } finally {
      setGuardando(false);
    }
  };

  const handleCrearCategoria = async (e) => {
    e.preventDefault();
    if (!nombreCategoria.trim()) return;
    try {
      const cat = await crearCategoria({ nombre: nombreCategoria.trim() });
      addToast('Categoría creada', 'success');
      setModalCategoria(false);
      setNombreCategoria('');
      await cargarCategorias();
      setForm((f) => ({ ...f, categoria_id: cat.id }));
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al crear categoría', 'error');
    }
  };

  const handleEliminarCategoria = async (categoria) => {
    const productos = categoria.productos_count || 0;
    const detalle = productos
      ? ` Sus ${productos} producto(s) dejarán de mostrarse a los meseros.`
      : '';
    if (!window.confirm(`¿Quitar la categoría “${categoria.nombre}” del menú?${detalle}`)) {
      return;
    }

    try {
      await eliminarCategoria(categoria.id);
      addToast('Categoría retirada del menú', 'success');
      if (String(form.categoria_id) === String(categoria.id)) {
        setForm((prev) => ({ ...prev, categoria_id: '' }));
      }
      await cargarCategorias();
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al retirar la categoría', 'error');
    }
  };

  const handleAgregarIngrediente = async (e) => {
    e.preventDefault();
    if (!nombreIngrediente.trim()) return;
    try {
      await agregarIngrediente(productoId, nombreIngrediente.trim());
      setNombreIngrediente('');
      setModalIngrediente(false);
      cargarProducto();
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al agregar ingrediente', 'error');
    }
  };

  const handleEliminarIngrediente = async (ingredienteId) => {
    try {
      await eliminarIngrediente(ingredienteId);
      cargarProducto();
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al eliminar ingrediente', 'error');
    }
  };

  const handleAgregarAdicional = async (e) => {
    e.preventDefault();
    const errorPrecio = validarPrecio(precioAdicional);
    if (!nombreAdicional.trim() || errorPrecio) {
      addToast(errorPrecio || 'Ingresa un nombre', 'error');
      return;
    }
    setAgregandoAdicional(true);
    try {
      await agregarAdicional(productoId, nombreAdicional.trim(), Number(precioAdicional));
      setNombreAdicional('');
      setPrecioAdicional('');
      cargarProducto();
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al agregar adicional', 'error');
    } finally {
      setAgregandoAdicional(false);
    }
  };

  const handleEliminarAdicional = async (adicionalId) => {
    try {
      await eliminarAdicional(adicionalId);
      cargarProducto();
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al eliminar adicional', 'error');
    }
  };

  const handleSubirFoto = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setSubiendoFoto(true);
    try {
      await subirFotoProducto(productoId, file);
      addToast('Foto actualizada', 'success');
      cargarProducto();
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al subir la foto', 'error');
    } finally {
      setSubiendoFoto(false);
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };

  if (loading) return <Loading texto="Cargando..." />;

  return (
    <div className="flex flex-col gap-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between sm:items-center gap-4">
        <h1 className="font-montserrat text-headline-lg text-primary">
          {esNuevo ? 'Crear Producto' : 'Editar Producto'}
        </h1>
        <div className="flex gap-2 flex-wrap">
          <button
            onClick={() => setModalCategoria(true)}
            className="h-10 px-4 bg-surface-container-high hover:bg-surface-variant text-on-surface rounded-lg font-inter text-label-md flex items-center gap-1 border border-outline-variant"
          >
            <Icon name="category" className="text-[20px]" /> Gestionar Tipos
          </button>
          {!esNuevo && (
            <button
              onClick={() => setModalIngrediente(true)}
              className="h-10 px-4 bg-secondary-container hover:bg-secondary text-on-secondary-container rounded-lg font-inter text-label-md flex items-center gap-1"
            >
              <Icon name="add_circle" className="text-[20px]" /> Crear Ingrediente
            </button>
          )}
        </div>
      </div>

      {/* Detalles del producto */}
      <section className="bg-surface-container-lowest border border-outline-variant rounded-xl p-6 shadow-sm">
        <h2 className="font-montserrat text-headline-md mb-6 text-on-background">Detalles del Producto</h2>
        <form onSubmit={handleGuardar} className="flex flex-col md:flex-row gap-8">
          <div className="flex-none w-full md:w-48 space-y-2">
            <label className="font-inter text-label-md text-on-surface-variant block">Foto del Producto</label>
            {esNuevo ? (
              <div className="aspect-square w-full bg-surface-container-low border-2 border-dashed border-outline-variant rounded-xl flex flex-col items-center justify-center gap-2 text-on-surface-variant/60">
                <Icon name="add_a_photo" className="text-4xl" />
                <span className="font-inter text-label-md text-center px-2">Disponible al guardar</span>
              </div>
            ) : (
              <>
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="image/jpeg,image/png,image/webp"
                  onChange={handleSubirFoto}
                  disabled={subiendoFoto}
                  className="hidden"
                  id="foto-input"
                />
                <label
                  htmlFor="foto-input"
                  className="aspect-square w-full bg-surface-container-low border-2 border-dashed border-outline-variant rounded-xl flex flex-col items-center justify-center gap-2 hover:bg-surface-container-high transition-colors cursor-pointer group overflow-hidden"
                >
                  {producto?.imagen_url ? (
                    <img
                      src={urlArchivo(producto.imagen_url)}
                      alt={producto.nombre}
                      className="w-full h-full object-cover"
                    />
                  ) : (
                    <>
                      <Icon
                        name="add_a_photo"
                        className="text-4xl text-on-surface-variant group-hover:text-primary transition-colors"
                      />
                      <span className="font-inter text-label-md text-on-surface-variant group-hover:text-primary transition-colors">
                        {subiendoFoto ? 'Subiendo...' : 'Subir Foto'}
                      </span>
                    </>
                  )}
                </label>
              </>
            )}
          </div>

          <div className="flex-1 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 content-start">
            <div className="space-y-2">
              <label className="font-inter text-label-md text-on-surface-variant block">Nombre</label>
              <input
                type="text"
                value={form.nombre}
                onChange={(e) => setForm({ ...form, nombre: e.target.value })}
                placeholder="Ej. Arepa Pelúa"
                className="w-full h-touch-target px-4 bg-surface rounded-lg border border-outline focus:border-primary focus:ring-2 focus:ring-primary focus:outline-none font-inter text-body-md"
              />
            </div>
            <div className="space-y-2">
              <label className="font-inter text-label-md text-on-surface-variant block">Categoría</label>
              <div className="relative">
                <select
                  value={form.categoria_id}
                  onChange={(e) => setForm({ ...form, categoria_id: e.target.value })}
                  className="w-full h-touch-target px-4 appearance-none bg-surface rounded-lg border border-outline focus:border-primary focus:ring-2 focus:ring-primary focus:outline-none font-inter text-body-md pr-10"
                >
                  <option value="">Selecciona...</option>
                  {categorias.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.nombre}
                    </option>
                  ))}
                </select>
                <Icon
                  name="expand_more"
                  className="absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none text-on-surface-variant"
                />
              </div>
            </div>
            <div className="space-y-2">
              <label className="font-inter text-label-md text-on-surface-variant block">Precio</label>
              <div className="relative">
                <span className="absolute left-4 top-1/2 -translate-y-1/2 text-on-surface-variant font-inter">
                  $
                </span>
                <input
                  type="number"
                  step="0.01"
                  placeholder="0.00"
                  value={form.precio}
                  onChange={(e) => setForm({ ...form, precio: e.target.value })}
                  className="w-full h-touch-target pl-8 pr-4 bg-surface rounded-lg border border-outline focus:border-primary focus:ring-2 focus:ring-primary focus:outline-none font-inter text-body-md"
                />
              </div>
            </div>
            <div className="space-y-2 md:col-span-2 lg:col-span-3">
              <label className="font-inter text-label-md text-on-surface-variant block">Descripción</label>
              <textarea
                value={form.descripcion}
                onChange={(e) => setForm({ ...form, descripcion: e.target.value })}
                rows={2}
                className="w-full p-4 bg-surface rounded-lg border border-outline focus:border-primary focus:ring-2 focus:ring-primary focus:outline-none font-inter text-body-md resize-none"
              />
            </div>
            <div className="md:col-span-2 lg:col-span-3 flex justify-end gap-3 pt-2">
              <button
                type="button"
                onClick={() => navigate('/dashboard/menu')}
                className="h-touch-target bg-transparent text-primary hover:bg-surface-container rounded-lg px-8 font-inter text-label-xl border border-primary"
              >
                Cancelar
              </button>
              <button
                type="submit"
                disabled={guardando}
                className="h-touch-target bg-primary hover:bg-primary-container text-on-primary rounded-lg px-12 font-inter text-label-xl shadow-md disabled:opacity-50"
              >
                {guardando ? 'Guardando...' : esNuevo ? 'Guardar Producto' : 'Guardar Cambios'}
              </button>
            </div>
          </div>
        </form>
      </section>

      {/* Ingredientes */}
      <section className="bg-surface-container-lowest border border-outline-variant rounded-xl p-6 shadow-sm">
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-6 gap-4">
          <h2 className="font-montserrat text-headline-md text-on-background">
            Ingredientes (personalización gratis)
          </h2>
          {!esNuevo && (
            <button
              onClick={() => setModalIngrediente(true)}
              className="h-touch-target bg-primary hover:bg-primary-container text-on-primary rounded-lg px-6 font-inter text-label-md flex items-center gap-2 shadow-sm"
            >
              <Icon name="add" /> Agregar Ingrediente
            </button>
          )}
        </div>
        {esNuevo ? (
          <p className="font-inter text-body-md text-on-surface-variant/60 italic">
            Disponible al guardar el producto.
          </p>
        ) : producto?.ingredientes?.length > 0 ? (
          <div className="overflow-x-auto rounded-lg border border-outline-variant">
            <table className="w-full min-w-[560px] text-left border-collapse">
              <thead>
                <tr className="bg-surface-container-high border-b border-outline-variant">
                  <th className="p-4 font-inter text-label-md text-on-surface-variant">Nombre</th>
                  <th className="p-4 font-inter text-label-md text-on-surface-variant w-24 text-center">
                    Acción
                  </th>
                </tr>
              </thead>
              <tbody>
                {producto.ingredientes.map((ing) => (
                  <tr
                    key={ing.id}
                    className="border-b border-outline-variant last:border-0 hover:bg-surface-container-lowest"
                  >
                    <td className="p-4 font-inter text-body-md font-medium">{ing.nombre}</td>
                    <td className="p-4 text-center">
                      <button
                        onClick={() => handleEliminarIngrediente(ing.id)}
                        className="p-2 text-error hover:bg-error-container hover:text-on-error-container rounded-full transition-colors bg-transparent border-none cursor-pointer"
                      >
                        <Icon name="delete" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="font-inter text-body-md text-on-surface-variant">
            Sin ingredientes personalizables todavía.
          </p>
        )}
      </section>

      {/* Adicionales */}
      <section className="bg-surface-container-lowest border border-outline-variant rounded-xl p-6 shadow-sm">
        <h2 className="font-montserrat text-headline-md text-on-background mb-6">
          Adicionales (extras pagados)
        </h2>
        {esNuevo ? (
          <p className="font-inter text-body-md text-on-surface-variant/60 italic">
            Disponible al guardar el producto.
          </p>
        ) : (
          <>
            {producto?.adicionales?.length > 0 && (
              <div className="overflow-x-auto rounded-lg border border-outline-variant mb-4">
                <table className="w-full min-w-[560px] text-left border-collapse">
                  <thead>
                    <tr className="bg-surface-container-high border-b border-outline-variant">
                      <th className="p-4 font-inter text-label-md text-on-surface-variant">Nombre</th>
                      <th className="p-4 font-inter text-label-md text-on-surface-variant w-32">
                        Precio extra
                      </th>
                      <th className="p-4 font-inter text-label-md text-on-surface-variant w-24 text-center">
                        Acción
                      </th>
                    </tr>
                  </thead>
                  <tbody>
                    {producto.adicionales.map((a) => (
                      <tr
                        key={a.id}
                        className="border-b border-outline-variant last:border-0 hover:bg-surface-container-lowest"
                      >
                        <td className="p-4 font-inter text-body-md font-medium">{a.nombre}</td>
                        <td className="p-4 font-inter text-body-md">{formatPrecio(a.precio_extra)}</td>
                        <td className="p-4 text-center">
                          <button
                            onClick={() => handleEliminarAdicional(a.id)}
                            className="p-2 text-error hover:bg-error-container hover:text-on-error-container rounded-full transition-colors bg-transparent border-none cursor-pointer"
                          >
                            <Icon name="delete" />
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
            <form onSubmit={handleAgregarAdicional} className="flex flex-col sm:flex-row gap-3">
              <input
                type="text"
                list="catalogo-adicionales"
                placeholder="Nombre (ej: Extra queso)"
                value={nombreAdicional}
                onChange={(e) => handleCambiarNombreAdicional(e.target.value)}
                className="flex-1 h-touch-target px-4 border border-outline-variant rounded-lg font-inter text-body-md"
              />
              <datalist id="catalogo-adicionales">
                {catalogoAdicionales.map((a) => (
                  <option key={a.nombre} value={a.nombre} />
                ))}
              </datalist>
              <input
                type="number"
                step="0.01"
                placeholder="Precio"
                value={precioAdicional}
                onChange={(e) => setPrecioAdicional(e.target.value)}
                className="sm:w-32 h-touch-target px-4 border border-outline-variant rounded-lg font-inter text-body-md"
              />
              <button
                type="submit"
                disabled={agregandoAdicional}
                className="h-touch-target px-6 bg-primary text-on-primary rounded-lg font-inter text-label-md disabled:opacity-50 flex items-center justify-center gap-2"
              >
                <Icon name="add" /> Agregar
              </button>
            </form>
          </>
        )}
      </section>

      {/* Modal Gestionar Categorías */}
      <Modal isOpen={modalCategoria} onClose={() => setModalCategoria(false)} title="Gestionar tipos">
        <form onSubmit={handleCrearCategoria} className="flex flex-col gap-3">
          <input
            type="text"
            placeholder="Nombre de la categoría"
            value={nombreCategoria}
            onChange={(e) => setNombreCategoria(e.target.value)}
            className="h-touch-target px-4 border border-outline-variant rounded-lg font-inter text-body-md"
            autoFocus
          />
          <button
            type="submit"
            className="h-touch-target bg-primary text-on-primary font-inter text-label-xl rounded-lg"
          >
            Crear tipo
          </button>
        </form>
        <div className="mt-6 border-t border-outline-variant pt-4">
          <h3 className="font-inter text-label-xl text-on-surface mb-3">Tipos disponibles</h3>
          {categorias.length === 0 ? (
            <p className="font-inter text-body-md text-on-surface-variant">
              Aún no hay tipos creados.
            </p>
          ) : (
            <div className="flex flex-col gap-2">
              {categorias.map((categoria) => (
                <div
                  key={categoria.id}
                  className="flex items-center justify-between gap-3 rounded-lg bg-surface-container-low p-3"
                >
                  <div className="min-w-0">
                    <p className="truncate font-inter text-body-md font-semibold text-on-surface">
                      {categoria.nombre}
                    </p>
                    <p className="font-inter text-label-md text-on-surface-variant">
                      {categoria.productos_count || 0} producto(s) activo(s)
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={() => handleEliminarCategoria(categoria)}
                    className="shrink-0 h-10 px-3 rounded-lg border border-error text-error font-inter text-label-md flex items-center gap-1 hover:bg-error-container"
                    aria-label={`Quitar categoría ${categoria.nombre}`}
                  >
                    <Icon name="delete" className="text-lg" /> Quitar
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      </Modal>

      {/* Modal Crear Ingrediente */}
      <Modal isOpen={modalIngrediente} onClose={() => setModalIngrediente(false)} title="Crear Ingrediente">
        <form onSubmit={handleAgregarIngrediente} className="flex flex-col gap-3">
          <input
            type="text"
            list="catalogo-ingredientes"
            placeholder="Nombre (ej: Sin cebolla)"
            value={nombreIngrediente}
            onChange={(e) => setNombreIngrediente(e.target.value)}
            className="h-touch-target px-4 border border-outline-variant rounded-lg font-inter text-body-md"
            autoFocus
          />
          <datalist id="catalogo-ingredientes">
            {catalogoIngredientes.map((nombre) => (
              <option key={nombre} value={nombre} />
            ))}
          </datalist>
          <p className="font-inter text-label-md text-on-surface-variant">
            Empieza a escribir para ver ingredientes ya usados en otros productos.
          </p>
          <button
            type="submit"
            className="h-touch-target bg-primary text-on-primary font-inter text-label-xl rounded-lg"
          >
            Agregar
          </button>
        </form>
      </Modal>
    </div>
  );
}

export default ProductoFormPage;
