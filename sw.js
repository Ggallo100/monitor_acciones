const CACHE_NAME = 'trading-monitor-v1';

// Recursos esenciales a cachear
const urlsToCache = [
  '/',
  '/static/manifest.json',
  '/static/styles.css',
  '/static/app.js?v=2',
  '/static/icon-192.svg',
  '/static/icon-512.svg'
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => {
        return cache.addAll(urlsToCache);
      })
  );
});

self.addEventListener('fetch', event => {
  // Solo cachear peticiones GET y evitar cachear peticiones a la API para tener datos frescos
  if(event.request.method !== 'GET' || event.request.url.includes('/api/')) {
      return; 
  }
  
  event.respondWith(
    caches.match(event.request)
      .then(response => {
        // Fallback a red si no está en cache
        return response || fetch(event.request).then(fetchRes => {
          return caches.open(CACHE_NAME).then(cache => {
             cache.put(event.request, fetchRes.clone());
             return fetchRes;
          });
        });
      })
  );
});

self.addEventListener('activate', event => {
  const cacheWhitelist = [CACHE_NAME];
  event.waitUntil(
    caches.keys().then(cacheNames => {
      return Promise.all(
        cacheNames.map(cacheName => {
          if (cacheWhitelist.indexOf(cacheName) === -1) {
            return caches.delete(cacheName);
          }
        })
      );
    })
  );
});
