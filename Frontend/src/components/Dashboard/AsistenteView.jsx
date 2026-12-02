import { useState } from 'react';
import { consultarAsistente } from '../../services/asistenteService';
import { Icon } from '../Common/Icon';

const MAX_PREGUNTA = 500;

const OPCIONES_PERIODO = [
  { value: 'hoy', label: 'Hoy' },
  { value: 'semana', label: 'Últimos 7 días' },
  { value: 'mes', label: 'Este Mes' },
];

const ETIQUETAS_PERIODO = {
  hoy: 'Hoy',
  semana: 'Últimos 7 días',
  mes: 'Este Mes',
};

function traducirErrorAsistente(err) {
  const status = err?.response?.status;
  if (status === 401 || status === 403) {
    return 'No tienes permiso para usar el asistente de IA.';
  }
  if (status === 502 || status === 503) {
    return 'El asistente no está disponible, intenta en unos minutos';
  }
  if (status === 400 || status === 422) {
    const detail = err?.response?.data?.detail;
    return typeof detail === 'string' && detail.trim()
      ? detail
      : 'La pregunta no es válida. Debe tener entre 1 y 500 caracteres.';
  }
  return 'Ocurrió un error al consultar el asistente. Intenta nuevamente.';
}

function MensajeAsistente({ item }) {
  const [datosAbiertos, setDatosAbiertos] = useState(false);

  return (
    <div className="flex flex-col gap-3">
      {/* Pregunta del administrador */}
      <div className="flex justify-end">
        <div className="max-w-[85%] sm:max-w-[75%] bg-primary text-on-primary rounded-2xl rounded-br-sm px-4 py-3 shadow-sm">
          <div className="flex items-center justify-end gap-2 mb-1">
            <span className="text-[11px] font-inter uppercase tracking-wider bg-surface/20 px-2 py-0.5 rounded-full">
              {ETIQUETAS_PERIODO[item.periodo] || item.periodo}
            </span>
          </div>
          <p className="font-inter text-body-md whitespace-pre-wrap break-words">
            {item.pregunta}
          </p>
        </div>
      </div>

      {/* Respuesta del asistente */}
      <div className="flex justify-start">
        <div className="max-w-[90%] sm:max-w-[80%] bg-surface-container-lowest border border-outline-variant rounded-2xl rounded-bl-sm p-4 shadow-sm flex flex-col gap-3">
          <div className="flex items-center gap-2 text-primary">
            <Icon name="smart_toy" className="text-[20px]" />
            <span className="font-inter text-label-md uppercase tracking-wider">
              Asistente IA
            </span>
          </div>

          <p className="font-inter text-body-md text-on-surface whitespace-pre-wrap break-words">
            {item.respuesta}
          </p>

          {item.datos_referencia && (
            <div className="border-t border-outline-variant pt-2">
              <button
                type="button"
                onClick={() => setDatosAbiertos((prev) => !prev)}
                aria-expanded={datosAbiertos}
                className="flex items-center gap-1.5 text-on-surface-variant hover:text-primary font-inter text-label-md bg-transparent border-none cursor-pointer p-0 transition-colors"
              >
                <Icon
                  name={datosAbiertos ? 'expand_less' : 'expand_more'}
                  className="text-[18px]"
                />
                <span>Datos usados</span>
              </button>

              {datosAbiertos && (
                <pre className="mt-2 p-3 bg-surface-container-low border border-outline-variant rounded-xl text-xs font-mono text-on-surface overflow-x-auto whitespace-pre-wrap break-words">
                  {JSON.stringify(item.datos_referencia, null, 2)}
                </pre>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export function AsistenteView() {
  const [periodo, setPeriodo] = useState('hoy');
  const [pregunta, setPregunta] = useState('');
  const [conversacion, setConversacion] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const enviarConsulta = async (e) => {
    if (e) e.preventDefault();
    if (loading) return;

    const texto = pregunta.trim();
    if (!texto) {
      setError('Escribe una pregunta antes de enviar.');
      return;
    }
    if (texto.length > MAX_PREGUNTA) {
      setError(`La pregunta no puede superar los ${MAX_PREGUNTA} caracteres.`);
      return;
    }

    setError('');
    setLoading(true);

    try {
      const data = await consultarAsistente(texto, periodo);
      setConversacion((prev) => [
        ...prev,
        {
          id: Date.now(),
          pregunta: texto,
          periodo: data.periodo || periodo,
          respuesta: data.respuesta,
          datos_referencia: data.datos_referencia,
        },
      ]);
      setPregunta('');
    } catch (err) {
      setError(traducirErrorAsistente(err));
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
      enviarConsulta(e);
    }
  };

  return (
    <div className="flex flex-col gap-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="font-montserrat text-display-lg text-on-surface">
            Asistente IA
          </h1>
          <p className="font-inter text-body-md text-on-surface-variant mt-1">
            Consultas de solo lectura sobre ventas, productos, cocina y cancelaciones.
          </p>
        </div>

        <div className="relative">
          <select
            aria-label="Período de consulta"
            value={periodo}
            onChange={(e) => setPeriodo(e.target.value)}
            disabled={loading}
            className="appearance-none bg-surface-container-lowest border border-outline-variant text-on-surface font-inter text-body-md rounded-lg pl-4 pr-10 py-3 shadow-sm focus:outline-none focus:ring-2 focus:ring-primary min-h-[48px] min-w-[200px] disabled:opacity-60"
          >
            {OPCIONES_PERIODO.map((opt) => (
              <option key={opt.value} value={opt.value}>
                {opt.label}
              </option>
            ))}
          </select>
          <div className="pointer-events-none absolute inset-y-0 right-0 flex items-center px-2 text-on-surface-variant">
            <Icon name="expand_more" />
          </div>
        </div>
      </div>

      {/* Área de conversación */}
      <div className="bg-surface-container-low border border-outline-variant rounded-2xl p-4 sm:p-6 shadow-sm flex flex-col gap-6 min-h-[320px]">
        {conversacion.length === 0 && !loading ? (
          <div className="flex-1 flex flex-col items-center justify-center text-center py-10 px-4 gap-3 text-on-surface-variant">
            <div className="w-12 h-12 rounded-2xl bg-surface-container-lowest border border-outline-variant flex items-center justify-center text-primary shadow-sm">
              <Icon name="smart_toy" className="text-[28px]" />
            </div>
            <h2 className="font-montserrat text-headline-md text-on-surface">
              ¿Qué te gustaría consultar?
            </h2>
            <p className="font-inter text-body-md max-w-lg">
              Selecciona el período y escribe una pregunta sobre los indicadores del restaurante.
              Las respuestas se basan únicamente en las métricas registradas.
            </p>
          </div>
        ) : (
          <div className="flex flex-col gap-6">
            {conversacion.map((item) => (
              <MensajeAsistente key={item.id} item={item} />
            ))}
          </div>
        )}

        {loading && (
          <div className="flex justify-start">
            <div className="bg-surface-container-lowest border border-outline-variant rounded-2xl rounded-bl-sm px-4 py-3 shadow-sm flex items-center gap-3 text-on-surface-variant">
              <div className="w-5 h-5 border-2 border-outline-variant border-t-primary rounded-full animate-spin" />
              <span className="font-inter text-body-md">
                Consultando indicadores del período...
              </span>
            </div>
          </div>
        )}
      </div>

      {/* Error */}
      {error && (
        <div
          role="alert"
          className="bg-error-container text-on-error-container border border-error/30 rounded-xl px-4 py-3 flex items-center gap-3 font-inter text-body-md"
        >
          <Icon name="error" className="text-[20px] shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Formulario de pregunta */}
      <form
        onSubmit={enviarConsulta}
        className="bg-surface-container-lowest border border-outline-variant rounded-2xl p-4 shadow-sm flex flex-col gap-3"
      >
        <label
          htmlFor="asistente-pregunta"
          className="font-inter text-label-md text-on-surface-variant uppercase tracking-wider"
        >
          Tu pregunta
        </label>
        <textarea
          id="asistente-pregunta"
          rows={3}
          maxLength={MAX_PREGUNTA}
          value={pregunta}
          onChange={(e) => setPregunta(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={loading}
          placeholder="Ej. ¿Cómo van las ventas hoy y qué productos se vendieron más?"
          className="w-full resize-none bg-surface-bright border border-outline-variant rounded-xl p-3 font-inter text-body-md text-on-surface placeholder:text-on-surface-variant/60 focus:outline-none focus:ring-2 focus:ring-primary disabled:opacity-60"
        />
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3">
          <span className="font-inter text-xs text-on-surface-variant">
            {pregunta.length}/{MAX_PREGUNTA} caracteres · Solo lectura (requiere revisión humana)
          </span>
          <button
            type="submit"
            disabled={loading || !pregunta.trim()}
            className="inline-flex items-center justify-center gap-2 bg-primary text-on-primary hover:bg-primary-container font-inter text-label-md px-6 py-3 rounded-xl shadow-sm transition-colors min-h-[48px] border-none cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed self-end sm:self-auto"
          >
            <Icon name="send" className="text-[18px]" />
            <span>{loading ? 'Enviando...' : 'Enviar'}</span>
          </button>
        </div>
      </form>
    </div>
  );
}

export default AsistenteView;
