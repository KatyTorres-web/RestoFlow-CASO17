import axios from 'axios';
export const api=axios.create({baseURL:'/api/',timeout:10000});
api.interceptors.request.use(c=>{const t=sessionStorage.getItem('access');if(t)c.headers.Authorization=`Bearer ${t}`;return c});
let refreshing;
api.interceptors.response.use(r=>r,async e=>{const c=e.config;if(e.response?.status===401&&c&&!c._retry&&!c.url.startsWith('auth/')&&sessionStorage.getItem('refresh')){c._retry=true;try{refreshing ||= axios.post('/api/auth/refresh/',{refresh:sessionStorage.getItem('refresh')}).finally(()=>{refreshing=null});const {data}=await refreshing;sessionStorage.setItem('access',data.access);return api(c)}catch{sessionStorage.clear();window.location.replace('/login')}}throw e});
export const errorText=e=>{const d=e.response?.data;return typeof d==='string'?d:d?.detail|| (d?JSON.stringify(d):'No se pudo conectar con el servidor.')};
export const money=n=>`S/ ${Number(n||0).toFixed(2)}`;
