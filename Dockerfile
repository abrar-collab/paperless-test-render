FROM ghcr.io/paperless-ngx/paperless-ngx:latest

# Render allows only one free Key Value instance per workspace and it is already
# in use, so this test image runs a local Redis inside the container instead.
USER root
RUN apt-get update \
 && apt-get install -y --no-install-recommends redis-server \
 && rm -rf /var/lib/apt/lists/*

COPY start-with-redis.sh /usr/local/bin/start-with-redis.sh
RUN chmod 755 /usr/local/bin/start-with-redis.sh

ENTRYPOINT ["/usr/local/bin/start-with-redis.sh"]
