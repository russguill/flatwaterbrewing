// Google tag (GA) setup. Kept in its own file (instead of inline in Base.astro)
// so the Content-Security-Policy in public/_headers can block all inline scripts.
window.dataLayer = window.dataLayer || [];
function gtag(){dataLayer.push(arguments);}
gtag('js', new Date());
