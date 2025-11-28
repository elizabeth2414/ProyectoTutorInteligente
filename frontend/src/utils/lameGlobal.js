import lamejs from 'lamejs';

if (typeof window !== 'undefined') {
  window.Lame = lamejs; // 👈 Esto es lo que el paquete necesita
}
