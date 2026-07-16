import { useCallback, useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { obtenerMesa } from '../../services/mesaService';
import { crearCuenta, cerrarCuenta, actualizarCuenta } from '../../services/cuentaService';
import { useMesasBasePath } from '../../hooks/useMesasBasePath';
import { Loading } from '../Common/Loading';
import { Modal } from '../Common/Modal';
import { Icon } from '../Common/Icon';
import { useToast } from '../Common/Toast';
import { formatPrecio } from '../../utils/formatters';
import { validarNombreCliente } from '../../utils/validators';

export function CuentaScreen() {
  const { mesaId } = useParams();
  const navigate = useNavigate();
  const base = useMesasBasePath();
  const { addToast } = useToast();

  const [mesa, setMesa] = useState(null);
  const [loading, setLoading] = useState(true);
  const [modalNueva, setModalNueva] = useState(false);
  const [cuentaAEditar, setCuentaAEditar] = useState(null);
  const [nombreCliente, setNombreCliente] = useState('');
  const [procesando, setProcesando] = useState(false);

  const cargarMesa = useCallback(async () => {
    try {
      const data = await obtenerMesa(mesaId);
      setMesa(data);
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al cargar la mesa', 'error');
    } finally {
      setLoading(false);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [mesaId]);

  useEffect(() => {
    cargarMesa();
  }, [cargarMesa]);

  const handleCrearCuenta = async (e) => {
    e.preventDefault();
    const error = validarNombreCliente(nombreCliente);
    if (error) {
      addToast(error, 'error');
      return;
    }

    setProcesando(true);
    try {
      const cuenta = await crearCuenta(Number(mesaId), nombreCliente.trim());
      setModalNueva(false);
      setNombreCliente('');
      navigate(`${base}/cuenta/${cuenta.id}`);
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al crear la cuenta', 'error');
    } finally {
      setProcesando(false);
    }
  };

  const handleEditarNombre = async (e) => {
    e.preventDefault();
    const error = validarNombreCliente(nombreCliente);
    if (error) {
      addToast(error, 'error');
      return;
    }

    setProcesando(true);
    try {
      await actualizarCuenta(cuentaAEditar.id, nombreCliente.trim());
      setCuentaAEditar(null);
      setNombreCliente('');
      cargarMesa();
    } catch (err) {
      addToast(err.response?.data?.detail || 'Error al renombrar la cuenta', 'error');
    } finally {
      setProcesando(false);
    }
  };

  const handleCerrarCuenta = async (cuentaId) => {
    try {
      await cerrarCuenta(cuentaId);
      addToast('Cuenta cerrada', 'success');
      cargarMesa();
    } catch (err) {
      addToast(err.response?.data?.detail || 'No se pudo cerrar la cuenta', 'error');
    }
  };

  const handleCerrarTodas = async () => {
    setProcesando(true);
    let algunError = false;
    for (const cuenta of mesa.cuentas) {
      try {
        await cerrarCuenta(cuenta.id);
      } catch {
        algunError = true;
      }
    }
    setProcesando(false);
    addToast(
      algunError ? 'Algunas cuentas no pudieron cerrarse (items pendientes)' : 'Todas las cuentas cerradas',
      algunError ? 'error' : 'success'
    );
    cargarMesa();
  };

  if (loading) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <Loading texto="Cargando mesa..." />
      </div>
    );
  }
  if (!mesa) return null;

  return (
    <>
      <div className="flex-1 overflow-y-auto p-margin-mobile md:p-margin-tablet">
        <div className="max-w-2xl mx-auto flex flex-col gap-6">
          <h2 className="font-montserrat text-headline-lg text-on-surface">Mesa {mesa.numero}</h2>

          <div className="flex gap-3">
            <button
              onClick={() => setModalNueva(true)}
              className="flex-1 h-touch-target bg-primary text-on-primary font-inter text-label-xl rounded-lg shadow-md flex items-center justify-center gap-2 active:scale-95"
            >
              <Icon name="add" /> Nueva Cuenta
            </button>
            {mesa.cuentas.length > 0 && (
              <button
                onClick={handleCerrarTodas}
                disabled={procesando}
                className="h-touch-target px-4 bg-surface-container text-on-surface-variant font-inter text-label-md rounded-lg border border-outline-variant disabled:opacity-50"
              >
                Cerrar Todas
              </button>
            )}
          </div>

          {mesa.cuentas.length === 0 ? (
            <p className="font-inter text-body-md text-on-surface-variant text-center py-8">
              No hay cuentas activas en esta mesa
            </p>
          ) : (
            <div className="flex flex-col gap-3">
              {mesa.cuentas.map((cuenta) => (
                <div
                  key={cuenta.id}
                  className="bg-surface-container-lowest border border-outline-variant rounded-xl p-4 flex justify-between items-center gap-3 shadow-sm"
                >
                  <div>
                    <div className="font-inter text-label-xl text-on-surface">
                      {cuenta.nombre_cliente}
                    </div>
                    <div className="font-inter text-body-md text-on-surface-variant">
                      {formatPrecio(cuenta.total)}
                    </div>
                  </div>
                  <div className="flex gap-2">
                    <button
                      onClick={() => {
                        setCuentaAEditar(cuenta);
                        setNombreCliente(cuenta.nombre_cliente);
                      }}
                      aria-label="Editar nombre"
                      className="w-10 h-10 flex items-center justify-center rounded-full hover:bg-surface-container-highest text-on-surface-variant bg-transparent border-none cursor-pointer"
                    >
                      <Icon name="edit" className="text-lg" />
                    </button>
                    <button
                      onClick={() => navigate(`${base}/cuenta/${cuenta.id}`)}
                      className="h-touch-target px-4 bg-primary text-on-primary font-inter text-label-md rounded-lg"
                    >
                      Pedir
                    </button>
                    <button
                      onClick={() => handleCerrarCuenta(cuenta.id)}
                      className="h-touch-target px-4 bg-surface-container text-on-surface-variant font-inter text-label-md rounded-lg border border-outline-variant"
                    >
                      Cerrar
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      <Modal isOpen={modalNueva} onClose={() => setModalNueva(false)} title="Nueva cuenta">
        <form onSubmit={handleCrearCuenta} className="flex flex-col gap-3">
          <input
            type="text"
            placeholder="Nombre del cliente"
            value={nombreCliente}
            onChange={(e) => setNombreCliente(e.target.value)}
            disabled={procesando}
            autoFocus
            className="h-touch-target px-4 border border-outline-variant rounded-lg font-inter text-body-md"
          />
          <button
            type="submit"
            disabled={procesando}
            className="h-touch-target bg-primary text-on-primary font-inter text-label-xl rounded-lg disabled:opacity-50"
          >
            {procesando ? 'Creando...' : 'Crear cuenta'}
          </button>
        </form>
      </Modal>

      <Modal
        isOpen={!!cuentaAEditar}
        onClose={() => setCuentaAEditar(null)}
        title="Editar nombre"
      >
        <form onSubmit={handleEditarNombre} className="flex flex-col gap-3">
          <input
            type="text"
            placeholder="Nombre del cliente"
            value={nombreCliente}
            onChange={(e) => setNombreCliente(e.target.value)}
            disabled={procesando}
            autoFocus
            className="h-touch-target px-4 border border-outline-variant rounded-lg font-inter text-body-md"
          />
          <button
            type="submit"
            disabled={procesando}
            className="h-touch-target bg-primary text-on-primary font-inter text-label-xl rounded-lg disabled:opacity-50"
          >
            {procesando ? 'Guardando...' : 'Guardar'}
          </button>
        </form>
      </Modal>
    </>
  );
}

export default CuentaScreen;
