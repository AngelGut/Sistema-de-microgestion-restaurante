import axios from 'axios';

// Relativa por defecto: así funciona sin configurar nada sin importar desde
// qué dispositivo/IP de la red local se abra la app (backend y frontend
// quedan servidos desde el mismo origen). REACT_APP_API_URL sigue
// disponible para separar backend/frontend en desarrollo si hace falta.
const API_URL = process.env.REACT_APP_API_URL || '/api';

const api = axios.create({
  baseURL: API_URL,
});

// El backend devuelve rutas relativas para archivos estáticos (ej. fotos de
// producto: "/static/productos/x.jpg"). Esto arma la URL absoluta al origen
// del backend (sin el sufijo /api) para usarlas en <img src>.
export function urlArchivo(rutaRelativa) {
  if (!rutaRelativa) return null;
  const origen = API_URL.replace(/\/api\/?$/, '');
  return `${origen}${rutaRelativa}`;
}

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.clear();
      window.location.href = '/login';
    }
    return Promise.reject(err);
  }
);

export default api;