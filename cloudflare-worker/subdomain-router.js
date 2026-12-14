// Subdomain router for the Rooted Apologetics sections.
//
// Each tradition lives in its own folder of this repository and is written with
// relative links, so it also works when it is served as the root of a subdomain.
// This Worker maps a subdomain to its folder. Deploy it as a Cloudflare Pages
// Function (or a Worker with a static-assets binding named ASSETS).
//
// Host -> folder. lds.rootedapp.space is NOT listed: it is a separate site
// (github.com/Mattjhagen/lds-rootedapp). This repository only links to it.
const ROUTES = {
  'apologetics.rootedapp.space': '/apologetics',
  'catholic.rootedapp.space': '/catholic',
  'judaism.rootedapp.space': '/judaism',
  'islam.rootedapp.space': '/islam',
  'bahai.rootedapp.space': '/bahai'
};

// Every section folder. Paths that start with one of these are served as they are,
// on any host, because the site's cross-section links are root-absolute (/islam/).
const SECTIONS = ['/apologetics', '/catholic', '/judaism', '/islam', '/bahai', '/lds'];

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const base = ROUTES[url.hostname];

    // Unknown host (llt.rootedapp.space and the *.pages.dev domain): serve as-is.
    if (!base) return env.ASSETS.fetch(request);

    // Already prefixed: leave it alone (protects direct /catholic/... links).
    if (url.pathname === base || url.pathname.startsWith(base + '/')) {
      return env.ASSETS.fetch(request);
    }

    // Cross-section link such as /islam/ or /apologetics/method.html: serve as-is.
    if (SECTIONS.some((s) => url.pathname === s || url.pathname.startsWith(s + '/'))) {
      return env.ASSETS.fetch(request);
    }

    url.pathname = base + (url.pathname.startsWith('/') ? url.pathname : '/' + url.pathname);
    return env.ASSETS.fetch(new Request(url.toString(), request));
  }
};
