import api from './api';

export async function consultarAsistente(pregunta, periodo = 'hoy') {
  const { data } = await api.post('/asistente/consultar', {
    pregunta,
    periodo,
  });
  return data;
}
