# Stage 1 — extract Dockhand artifacts
FROM fnsys/dockhand:v1.0.60 AS dockhand
# Stage 2 — HA Debian base (glibc, s6-overlay, bashio)
FROM ghcr.io/home-assistant/base-debian:trixie-2026.04.0@sha256:46199a9313443b34398a7c2b49bc343b11919e7e43d535ba2ee08d103dc0e311

# Install nginx, the docker CLI + buildx (the Debian "docker.io" package no longer ships the CLI on trixie)
# and Node.js 24 (NodeSource). docker compose is installed separately below.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        curl \
        gnupg \
        nginx \
        sqlite3 \
        docker-cli \
        docker-buildx \
        git \
        openssh-client \
    && curl -fsSL https://deb.nodesource.com/setup_24.x | bash - \
    && apt-get install -y --no-install-recommends nodejs \
    && rm -rf /var/lib/apt/lists/*

# docker compose: the exact release the bundled Dockhand image ships (see the
# `docker-compose=` line in https://github.com/Finsys/dockhand/blob/main/Dockerfile),
# not Debian's older package. Checksums are pinned; bump all three together.
ARG COMPOSE_VERSION=5.7.1
ARG COMPOSE_SHA256_AMD64=af426722a8af5de812fcee30cc1c39f0639f5f723cbadefb25e5d4db054064cf
ARG COMPOSE_SHA256_ARM64=f2f49f903240895fa764c0dca3a14548b754ad9426f6b609ccaf55ec5a3aa2a5
RUN set -eu; \
    case "$(dpkg --print-architecture)" in \
        amd64) arch=x86_64; sha="$COMPOSE_SHA256_AMD64" ;; \
        arm64) arch=aarch64; sha="$COMPOSE_SHA256_ARM64" ;; \
        *) echo "unsupported architecture" >&2; exit 1 ;; \
    esac; \
    mkdir -p /usr/libexec/docker/cli-plugins; \
    curl -fsSL -o /usr/libexec/docker/cli-plugins/docker-compose \
        "https://github.com/docker/compose/releases/download/v${COMPOSE_VERSION}/docker-compose-linux-${arch}"; \
    echo "${sha}  /usr/libexec/docker/cli-plugins/docker-compose" | sha256sum -c -; \
    chmod 0755 /usr/libexec/docker/cli-plugins/docker-compose; \
    ln -sf /usr/libexec/docker/cli-plugins/docker-compose /usr/local/bin/docker-compose; \
    docker compose version

# Create dockhand user (matching Dockhand's uid/gid 1001)
RUN groupadd -g 1001 dockhand \
    && useradd -u 1001 -g dockhand -m -d /home/dockhand dockhand

# Copy Dockhand application from Stage 1
COPY --from=dockhand --chown=dockhand:dockhand /app /app
COPY --from=dockhand --chown=dockhand:dockhand /home/dockhand /home/dockhand

# Copy rootfs (nginx config, s6 services, cont-init scripts)
COPY rootfs /
RUN chmod +x /etc/cont-init.d/*.sh \
    && chmod +x /etc/services.d/*/run /etc/services.d/*/finish \
    && chmod +x /usr/bin/dockhand-healthcheck /usr/bin/dockhand-diagnostics /usr/bin/dockhand-support-bundle /usr/bin/dockhand-seed-ha-environment

ENV DATA_DIR=/data \
    PORT=3000 \
    HOST=127.0.0.1 \
    NODE_ENV=production

LABEL \
    org.opencontainers.image.title="Dockhand by JigSawFr" \
    org.opencontainers.image.description="Modern Docker management UI packaged for Home Assistant." \
    org.opencontainers.image.source="https://github.com/JigSawFr/dockhand-ha-addon" \
    org.opencontainers.image.url="https://github.com/JigSawFr/dockhand-ha-addon" \
    org.opencontainers.image.documentation="https://github.com/JigSawFr/dockhand-ha-addon/blob/main/README.md" \
    org.opencontainers.image.licenses="Apache-2.0"

HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD /usr/bin/dockhand-healthcheck || exit 1
