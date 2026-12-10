# Dockhand upgrade checklist

Run through this before promoting a beta that bundles a new upstream Dockhand version. The
wrapper depends on a few upstream behaviors that have already changed once (Dockhand 1.0.57
started sending `X-Frame-Options: DENY`, which blanked the Home Assistant Ingress iframe).

Read the upstream release notes between the old and the new version, then check:

- **Framing**: `X-Frame-Options` and `Content-Security-Policy: frame-ancestors`. The wrapper sets `DISABLE_FRAME_PROTECTION=true` and sends its own same-origin policy from nginx. The e2e test asserts `SAMEORIGIN` on Ingress and no `DENY`.
- **CSRF origin check**: `TRUSTED_ORIGINS`, `ORIGIN`, `DISABLE_CSRF_ORIGIN_CHECK`. Dockhand compares `Origin` to `Host` on form and multipart writes, so Ingress forwards `X-Forwarded-Host` as `Host`. The e2e test posts a multipart form through Ingress.
- **API tokens**: how `Authorization: Bearer` tokens are validated, since `direct_api_token_access` forwards them untouched.
- **Docker tooling**: the bundled `docker`, `docker compose` and `buildx` versions. `COMPOSE_VERSION` and its SHA-256 sums in `dockhand/Dockerfile` should follow the upstream image.
- **Paths and environment variables**: `DATA_DIR`, ports, `EXTRA_STACK_ROOTS`, healthcheck path, and anything new that needs an add-on option.
- **Database migrations**: a downgrade is not supported, so take a Home Assistant backup before the first start of a new major or minor version.

Then validate on the beta channel:

1. Update the beta add-on from the previous version and confirm the data is kept.
2. Open Dockhand from the sidebar (Ingress) and through the optional direct endpoint.
3. Deploy a compose stack on the local environment.
4. Check the add-on log for `nginx` and Dockhand errors.

Only then promote. The `Auto promote` workflow does it after the beta has soaked for seven days.
