FROM ghcr.io/paperless-ngx/paperless-ngx:latest

# Render allows only one free Key Value instance per workspace and it is already
# in use, so this test image runs a local Redis inside the container instead.
USER root
RUN apt-get update \
 && apt-get install -y --no-install-recommends redis-server \
 && rm -rf /var/lib/apt/lists/*

COPY start-with-redis.sh /usr/local/bin/start-with-redis.sh
COPY provision-loop.sh /usr/local/bin/provision-loop.sh
COPY provision.py /usr/local/bin/provision.py
# Sample PDFs are stored base64-encoded in the repo (samples-b64/).
COPY samples-b64/ /tmp/samples-b64/
RUN mkdir -p /opt/deepware-samples \
 && for f in /tmp/samples-b64/*.pdf.b64; do \
      out="/opt/deepware-samples/$(basename "$f" .b64)"; base64 -d "$f" > "$out"; \
    done \
 && rm -rf /tmp/samples-b64 \
 && chmod 755 /usr/local/bin/start-with-redis.sh /usr/local/bin/provision-loop.sh

ENTRYPOINT ["/usr/local/bin/start-with-redis.sh"]
