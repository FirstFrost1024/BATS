import { createReadStream, existsSync, statSync } from "node:fs";
import { createServer, request as httpRequest } from "node:http";
import { extname, join, normalize } from "node:path";
import { fileURLToPath } from "node:url";
import { loadProjectEnv } from "./load-env.mjs";

loadProjectEnv();

const root = fileURLToPath(new URL("./dist", import.meta.url));
const host = process.env.FRONTEND_HOST || "127.0.0.1";
const port = Number(process.env.FRONTEND_PORT || 5173);
const apiHost = process.env.API_HOST || "127.0.0.1";
const apiPort = Number(process.env.API_PORT || 5050);

const mimeTypes = {
  ".html": "text/html; charset=utf-8",
  ".js": "application/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".ico": "image/x-icon"
};

function sendFile(response, filePath) {
  const ext = extname(filePath);
  response.writeHead(200, { "Content-Type": mimeTypes[ext] || "application/octet-stream" });
  createReadStream(filePath).pipe(response);
}

function proxyApi(clientRequest, clientResponse) {
  const proxy = httpRequest(
    {
      host: apiHost,
      port: apiPort,
      path: clientRequest.url,
      method: clientRequest.method,
      headers: clientRequest.headers
    },
    (proxyResponse) => {
      clientResponse.writeHead(proxyResponse.statusCode || 500, proxyResponse.headers);
      proxyResponse.pipe(clientResponse);
    }
  );

  proxy.on("error", () => {
    clientResponse.writeHead(502, { "Content-Type": "application/json; charset=utf-8" });
    clientResponse.end(JSON.stringify({ code: 502, message: "后端服务未启动", data: {} }));
  });

  clientRequest.pipe(proxy);
}

const server = createServer((request, response) => {
  if (request.url?.startsWith("/api/")) {
    proxyApi(request, response);
    return;
  }

  const pathname = decodeURIComponent((request.url || "/").split("?")[0]);
  const safePath = normalize(pathname).replace(/^(\.\.[/\\])+/, "");
  let filePath = join(root, safePath);

  if (!existsSync(filePath) || !statSync(filePath).isFile()) {
    filePath = join(root, "index.html");
  }

  sendFile(response, filePath);
});

server.listen(port, host, () => {
  console.log(`BATS frontend is running at http://${host}:${port}`);
});

