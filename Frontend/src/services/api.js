import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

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