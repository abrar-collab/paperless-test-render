#!/bin/bash
# Start a local Redis (bound to localhost only), then hand over to Paperless's s6 init.
set -e
mkdir -p /tmp/redis-local
redis-server --daemonize yes --bind 127.0.0.1 --port 6379 --dir /tmp/redis-local \
  --save "" --appendonly no --maxmemory 64mb --maxmemory-policy noeviction
echo "[start-with-redis] local redis started"
exec /init "$@"
