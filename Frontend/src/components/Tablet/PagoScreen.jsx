import { useEffect, useMemo, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { obtenerCuenta, cerrarCuenta } from '../../services/cuentaService';
import { useMesasBasePath } from '../../hooks/useMesasBasePath';
import { Loading } from '../Common/Loading';
import { Icon } from '../Common/Icon';
import { useToast } from '../Common/Toast';
import { formatPrecio } from '../../utils/formatters';
import { METODOS_PAGO } from '../../utils/constants';

const OPCIONES_METODO = [
  { valor: METODOS_PAGO.EFECTIVO, label: 'Efectivo', icon: 'payments' },
  { valor: METODOS_PAGO.TARJETA, label: 'Tarjeta', icon: 'credit_card' },
  { valor: METODOS_PAGO.TRANSFERENCIA, label: 'Transferencia', icon: 'qr_code_scanner' },
];

function sugerirMontos(total) {
  const roundUp = (n, paso) => Math.ceil(n / paso) * paso;
  const exacto = Math.round(total * 100) / 100;
  const opciones = new Set([exacto, roundUp(total, 5), roundUp(total, 10), roundUp(total, 20)]);
  return Array.from(opciones).sort((a, b) => a - b);
}

export function PagoScreen() {
  const { cuentaId } = useParams();
  const navigate = useNavigate();
  const base = useMesasBasePath();
  const { addToast } = useToast();

  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [metodoPago, setMetodoPago] = useState(METODOS_PAGO.EFECTIVO);
  const [propina, setPropina] = useState('0');
  const [montoRecibido, setMontoRecibido] = useState('');
  const [procesando, setProcesando] = useState(false);

  useEffect(() => {
    let cancelado = false;
    obtenerCuenta(cuentaId)
      .then((result) => {
        if (cancelado) return;
        setData(result);
      })
      .catch((err) => {
        if (cancelado) return;
        addToast(err.response?.data?.detail || 'Error al cargar la cuenta', 'error');
      })
      .finally(() => {
        if (!cancelado) setLoading(false);
      });
    return () => {
      cancelado = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [cuentaId]);

  const subtotal = data?.cuenta?.total || 0;
  const propinaNumero = Number(propina) || 0;
  const totalAPagar = subtotal + propinaNumero;
  const montoRecibidoNumero = Number(montoRecibido) || 0;
  const cambio = montoRecibidoNumero - totalAPagar;

  const montosSugeridos = useMemo(() => sugerirMontos(totalAPagar), [totalAPagar]);

  const puedeFinalizar =
    !procesando && (metodoPago !== METODOS_PAGO.EFECTIVO || montoRecibidoNumero >= totalAPagar);

  const handleFinalizar = async () => {
    setProcesando(true);
    try {
      await cerrarCuenta(cuentaId, metodoPago, propinaNumero);
      addToast('Cuenta cobrada y cerrada', 'success');
      navigate(base);
    } catch (err) {
      addToast(err.response?.data?.detail || 'No se pudo cerrar la cuenta', 'error');
    } finally {
      setProcesando(false);
    }
  };

  if (loading) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <Loading texto="Cargando cuenta..." />
      </div>
    );
  }

  if (!data) return null;

  const { cuenta, pedidos } = data;

  return (
    <>
      <div className="flex-1 flex flex-col h-full bg-surface overflow-y-auto">
        <header className="shrink-0 flex items-center gap-4 px-margin-mobile md:px-margin-desktop py-margin-mobile border-b border-outline-variant bg-surface/90 backdrop-blur-md">
          <div className="min-w-0">
            <h2 className="font-montserrat text-headline-lg font-extrabold text-on-background">
              Cobrar: {cuenta.nombre_cliente}
            </h2>
            <p className="font-inter text-body-md text-on-surface-variant">Mesa {cuenta.mesa_id}</p>
          </div>
        </header>

        <div className="flex-1 p-margin-mobile md:p-margin-desktop">
          <div className="max-w-5xl mx-auto grid grid-cols-1 lg:grid-cols-12 gap-6">
            {/* Detalle del pedido */}
            <div className="lg:col-span-5 flex flex-col gap-4">
              <div className="bg-surface-container-lowest border border-outline-variant rounded-2xl p-5 shadow-sm flex flex-col gap-3">
                <h3 className="font-montserrat text-headline-md text-on-surface border-b border-outline-variant pb-3">
                  Detalle del pedido
                </h3>
                {pedidos.map((pedido) => (
                  <div
                    key={pedido.id}
                    className="flex justify-between items-start gap-3 pb-3 border-b border-surface-variant last:border-none last:pb-0"
                  >
                    <div>
                      <span className="font-inter text-body-lg font-semibold text-on-surface">
                        {pedido.cantidad}x {pedido.producto}
                      </span>
                    </div>
                    <span className="font-inter text-body-lg font-semibold text-on-surface">
                      {formatPrecio(pedido.precio_unitario * pedido.cantidad)}
                    </span>
                  </div>
                ))}
              </div>

              <div className="bg-surface-container-low rounded-xl p-5 flex flex-col gap-2">
                <div className="flex justify-between text-on-surface-variant font-inter text-body-lg">
                  <span>Subtotal</span>
                  <span>{formatPrecio(subtotal)}</span>
                </div>
                <div className="flex justify-between items-center text-on-surface-variant font-inter text-body-lg">
                  <span>Propina</span>
                  <input
                    type="number"
                    min="0"
                    step="0.5"
                    value={propina}
                    onChange={(e) => setPropina(e.target.value)}
                    className="w-24 text-right px-2 py-1 border border-outline-variant rounded-lg font-inter"
                  />
                </div>
                <div className="pt-2 mt-1 border-t border-outline-variant flex justify-between items-center">
                  <span className="font-montserrat text-headline-md font-bold text-on-surface">TOTAL</span>
                  <span className="font-montserrat text-headline-lg font-black text-primary">
                    {formatPrecio(totalAPagar)}
                  </span>
                </div>
              </div>
            </div>

            {/* Método de pago */}
            <div className="lg:col-span-7 flex flex-col gap-4">
              <div className="bg-surface-container-lowest border border-outline-variant rounded-2xl p-5 shadow-sm">
                <h3 className="font-montserrat text-headline-md text-on-surface mb-4">Método de pago</h3>
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 sm:gap-4">
                  {OPCIONES_METODO.map((opcion) => (
                    <button
                      key={opcion.valor}
                      onClick={() => setMetodoPago(opcion.valor)}
                      className={`h-16 sm:h-24 flex sm:flex-col items-center justify-center gap-2 rounded-xl transition-all ${
                        metodoPago === opcion.valor
                          ? 'border-2 border-primary bg-primary-container text-on-primary-container shadow-md'
                          : 'border border-outline-variant bg-surface text-on-surface hover:bg-surface-container'
                      }`}
                    >
                      <Icon name={opcion.icon} className="text-[32px]" />
                      <span className="font-inter text-label-md">{opcion.label}</span>
                    </button>
                  ))}
                </div>
              </div>

              {metodoPago === METODOS_PAGO.EFECTIVO && (
                <div className="bg-surface-container-low border border-outline-variant rounded-2xl p-5 shadow-sm">
                  <h3 className="font-montserrat text-headline-md text-on-surface mb-4">
                    Calculadora de cambio
                  </h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div>
                      <label className="block font-inter text-body-md text-on-surface-variant mb-2">
                        Monto recibido
                      </label>
                      <div className="relative">
                        <span className="absolute left-4 top-1/2 -translate-y-1/2 font-montserrat text-headline-md text-on-surface-variant">
                          $
                        </span>
                        <input
                          type="number"
                          min="0"
                          step="0.5"
                          value={montoRecibido}
                          onChange={(e) => setMontoRecibido(e.target.value)}
                          placeholder={totalAPagar.toFixed(2)}
                          className="w-full h-16 pl-9 pr-4 text-right font-montserrat text-headline-lg text-on-surface bg-surface border-2 border-outline-variant rounded-xl focus:border-primary focus:outline-none"
                        />
                      </div>
                      <div className="grid grid-cols-2 sm:flex gap-2 mt-3">
                        {montosSugeridos.map((monto) => (
                          <button
                            key={monto}
                            onClick={() => setMontoRecibido(String(monto))}
                            className={`min-w-0 py-2 rounded-lg font-inter text-label-md ${
                              Number(montoRecibido) === monto
                                ? 'bg-primary-container text-on-primary-container border-2 border-primary'
                                : 'bg-surface border border-outline-variant text-on-surface hover:bg-surface-container'
                            }`}
                          >
                            {formatPrecio(monto)}
                          </button>
                        ))}
                      </div>
                    </div>

                    <div className="flex flex-col justify-center gap-3 bg-secondary-container/20 p-5 rounded-xl border border-secondary-container">
                      <div>
                        <p className="font-inter text-body-md text-on-surface-variant">Total a pagar</p>
                        <p className="font-montserrat text-headline-md text-on-surface">
                          {formatPrecio(totalAPagar)}
                        </p>
                      </div>
                      <div className="w-full h-px bg-outline-variant" />
                      <div>
                        <p className="font-inter text-body-md text-on-surface-variant">
                          {cambio >= 0 ? 'Cambio a entregar' : 'Falta recibir'}
                        </p>
                        <p
                          className={`font-montserrat text-headline-lg font-black ${
                            cambio >= 0 ? 'text-primary' : 'text-error'
                          }`}
                        >
                          {formatPrecio(Math.abs(cambio))}
                        </p>
                      </div>
                    </div>
                  </div>
                </div>
              )}

              <button
                onClick={handleFinalizar}
                disabled={!puedeFinalizar}
                className="mt-auto min-h-20 bg-primary text-on-primary rounded-2xl flex flex-col sm:flex-row items-center justify-between gap-2 px-5 sm:px-8 py-3 shadow-lg active:scale-[0.98] disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <span className="font-montserrat text-headline-md font-bold">
                  {procesando ? 'Procesando...' : 'Finalizar Pago'}
                </span>
                <div className="flex items-center gap-3">
                  <span className="font-montserrat text-headline-lg font-black">
                    {formatPrecio(totalAPagar)}
                  </span>
                  <Icon name="arrow_forward" className="text-[32px]" />
                </div>
              </button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}

export default PagoScreen;
