#!/bin/bash
# Reverse proxy do DVWA (host 'dvwa' w tej samej sieci docker-compose)
TARGET=http://dvwa

echo "[ENTRYPOINT] Startuję IDPS z reverse proxy na $TARGET"

# Uruchom mitmproxy w trybie reverse proxy
echo "[MITM] Odpalam mitmweb..."

exec mitmweb \
  --mode reverse:$TARGET \
  --listen-port 8080 \
  --web-port 8081 \
  --web-host 0.0.0.0 \
  --listen-host 0.0.0.0 \
  -s /script.py