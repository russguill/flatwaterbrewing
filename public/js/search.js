// Starts the Pagefind search box on /search/. Kept in its own file (instead of
// inline in search.astro) so the Content-Security-Policy in public/_headers can
// block all inline scripts.
window.addEventListener('DOMContentLoaded', () => {
  if (!window.PagefindUI) {
    document.getElementById('search').innerHTML = '<p>Search is built when the site is built, so it isn’t available in development. Browse <a href="/beers/">every beer</a> instead.</p>';
    return;
  }
  new window.PagefindUI({ element: '#search', showSubResults: false, showImages: false, resetStyles: false,
    translations: { placeholder: 'Try “saison” or “Citra”' } });
});
