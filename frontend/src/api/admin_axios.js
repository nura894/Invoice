import axios from "axios";


let accessToken = null;

export const setAccessToken = (token) => {
  accessToken = token;
}

export const getAccessToken = () => accessToken;


const admin_api = axios.create({
  baseURL: "http://localhost:8000",
  withCredentials: true,
});

admin_api.interceptors.request.use((config) => {
  const token = getAccessToken();
  

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  return config;
});



admin_api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (
      originalRequest?.url?.includes("/admin/login") ||
      originalRequest?.url?.includes("/admin/register") ||
      originalRequest?.url?.includes("/admin/refresh")
    ) {
      return Promise.reject(error);
    }

    if (error.response && error.response.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const res = await admin_api.post('/admin/refresh');

        const newToken = res.data.access_token;
        setAccessToken(newToken);

        originalRequest.headers.Authorization = `Bearer ${newToken}`;

        return admin_api(originalRequest);

      } catch (err) {
        console.log(err);
        setAccessToken(null);
        window.location.href = "/admin/login"; //login_page

        return Promise.reject(err);
      }
    }

    return Promise.reject(error);
  }
);

export default admin_api;