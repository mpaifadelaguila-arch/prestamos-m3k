// Service worker mínimo: hace que el navegador ofrezca instalar la app. No guarda datos ni páginas.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', () => {});
