// The OmniMo app for Mac and Windows talks to this site: it signs in at /device and
// asks /api/ for its models, its chat and its limits. All of that is answered by the
// gateway (repository Mega-Studios/omnimo, gateway/, a Cloudflare Worker); this passes
// the requests on, and streams the answers back.
//
// The gateway sees this site as the caller, not the person. With PROXY_SECRET set here
// and on the Worker (the same value), it believes the address and the country Vercel
// puts on the request, which its per-address limits and its region rule go by.

const GATEWAY = "https://privateslm-gateway.vasilij-lukin.workers.dev";

export const config = { matcher: ["/api/:path*", "/device"] };

export default function middleware(request) {
  const url = new URL(request.url);
  const headers = new Headers(request.headers);
  headers.delete("host");
  // Never what the caller sent: only this site may vouch for an address.
  headers.delete("x-proxy-secret");
  if (process.env.PROXY_SECRET) headers.set("x-proxy-secret", process.env.PROXY_SECRET);
  const body = request.method === "GET" || request.method === "HEAD" ? undefined : request.body;
  return fetch(`${GATEWAY}${url.pathname}${url.search}`, {
    method: request.method,
    headers,
    body,
    // Signing in with Google or Apple answers with a redirect, which is the browser's to follow.
    redirect: "manual",
    ...(body ? { duplex: "half" } : {}),
  });
}
