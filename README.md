<div align="center">

<p>
  <a href="https://www.home-assistant.io/"><img src="home-assistant-logo.svg" alt="Home Assistant" height="58" /></a>
  &nbsp;&nbsp;<img src="plus-icon.svg" alt="plus" height="28" />&nbsp;&nbsp;
  <a href="https://github.com/Finsys/dockhand"><img src="dockhand/logo.png" alt="Dockhand" height="58" /></a>
</p>

### Dockhand by JigSawFr — Docker management, at home

**Ingress · Persistent&nbsp;data · Stable&nbsp;&amp;&nbsp;beta · Multi-arch · Backups**

[![latest release](https://img.shields.io/github/v/release/JigSawFr/dockhand-ha-addon?label=release)](https://github.com/JigSawFr/dockhand-ha-addon/releases/latest)
[![lint](https://github.com/JigSawFr/dockhand-ha-addon/actions/workflows/lint.yaml/badge.svg)](https://github.com/JigSawFr/dockhand-ha-addon/actions/workflows/lint.yaml)
[![CodeQL](https://github.com/JigSawFr/dockhand-ha-addon/actions/workflows/codeql.yaml/badge.svg)](https://github.com/JigSawFr/dockhand-ha-addon/actions/workflows/codeql.yaml)
![aarch64](https://img.shields.io/badge/aarch64-yes-green.svg)
![amd64](https://img.shields.io/badge/amd64-yes-green.svg)
[![Home Assistant add-on](https://img.shields.io/badge/Home%20Assistant-Add--on-41BDF5)](https://www.home-assistant.io/addons/)
[![license: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

[![Open your Home Assistant instance and show the add-on repository dialog with this repository URL pre-filled.](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_addon/?repository_url=https%3A%2F%2Fgithub.com%2FJigSawFr%2Fdockhand-ha-addon&addon=dockhand)

[**Install**](#-install) ·
[**First start**](#-first-start) ·
[**Security**](#-security-plainly) ·
[**Documentation**](#-documentation) ·
[**Dockhand**](https://github.com/Finsys/dockhand)

</div>

---

**Dockhand by JigSawFr** packages [Dockhand](https://github.com/Finsys/dockhand), a modern,
lightweight Docker management UI (a cleaner Portainer-style experience), as a Home Assistant
add-on for Home Assistant OS and Supervisor. It opens from the sidebar through Ingress, keeps
its data across updates, and ships through a stable and a beta channel so wrapper changes are
tested before they reach everyone.

> [!WARNING]
> Dockhand manages Docker, so the add-on needs the Docker socket and **Protection Mode
> disabled**. Treat it like Portainer: read [Security, plainly](#-security-plainly) first.

> [!NOTE]
> Community project, not affiliated with Dockhand, Finsys or Home Assistant.

## ✨ Features

- 🧭 **Home Assistant Ingress** as the default access path, with streaming for long-lived views. [Architecture](docs/architecture.md)
- 💾 **Persistent `/data`** for Dockhand's database, with Home Assistant backup hooks and startup backups. [Backups](docs/backup-restore.md)
- 🐳 **Docker CLI and Compose** bundled, so stack deploys work on the local environment.
- 🏠 **A ready-made Home Assistant environment** seeded for `/var/run/docker.sock`. [Installation](docs/installation.md)
- 🔌 **Optional direct access** on `3001/tcp`, deny-by-default, with a proxy token or a Dockhand API token for integrations. [Installation](docs/installation.md#optional-direct-proxy-access)
- 🧪 **Stable and beta channels**, promoted and back-merged by automation. [Channels](docs/channels.md)
- 🛡️ **Supply chain**: pinned actions, SBOM, provenance and cosign signatures. [Supply chain](docs/supply-chain.md)
- 🧰 **Safe support bundle** with redaction tests. [Support bundle](docs/support-bundle.md)
- 🖥️ **Multi-arch images** for `aarch64` and `amd64` on GHCR.

## 📦 Install

### Stable channel

Best for normal use. Use the button at the top of this page, or add the repository by hand:

```text
https://github.com/JigSawFr/dockhand-ha-addon
```

It appears in Home Assistant as `Dockhand by JigSawFr`.

### Beta channel

Best for testing wrapper changes before stable promotion. Add this repository URL manually:

```text
https://github.com/JigSawFr/dockhand-ha-addon#dev
```

It appears as `Dockhand Beta by JigSawFr`. Beta versions look like `1.0.41.2-beta.1` and publish
the GHCR tags `beta` plus the exact version. See [Release channels](docs/channels.md).

## 🚀 First start

1. Install **Dockhand** from the selected repository.
2. Open the add-on page and disable **Protection Mode**.
3. Start the add-on.
4. Open Dockhand from the Home Assistant sidebar.
5. A default **Home Assistant** Docker environment is created automatically when no equivalent
   `/var/run/docker.sock` environment exists.

Useful Dockhand setting: enable automatic image pruning under environment **Updates** to reduce
image buildup.

## 🔒 Security, plainly

That is powerful access. Treat it like Portainer:

- install it only on Home Assistant systems you administer;
- keep access through Home Assistant Ingress where possible;
- do not expose the optional direct port to the public internet;
- read the [Security model](docs/security-model.md) before sharing access with other users.

Defense in depth included by the wrapper:

- Home Assistant's admin-only panel default;
- a dedicated direct endpoint on `3001/tcp`, denied without a configured token and not published on the host by default;
- Dockhand itself kept on loopback-only `127.0.0.1:3000`;
- a Docker `HEALTHCHECK` using the packaged helper;
- Home Assistant backup hooks for the SQLite database;
- a safe support bundle with redaction tests;
- release dry-run, SBOM/provenance and image signing in release automation.

## 🔀 Channels at a glance

| Channel | Home Assistant repository | Branch | Current version | Versions | GHCR tags |
|---|---|---:|---:|---|---|
| Stable | `Dockhand by JigSawFr` | `main` | `1.0.60.1` | `X.Y.Z`, `X.Y.Z.N` | `<version>`, `latest` |
| Beta | `Dockhand Beta by JigSawFr` | `dev` | `1.0.60.2-beta.3` | `X.Y.Z.N-beta.M` | `<version>`, `beta` |

Stable users do not receive beta builds unless they explicitly add the `#dev` repository URL.

## ⚙️ Add-on options

| Option | Default | Purpose |
|---|---:|---|
| `seed_home_assistant_environment` | `true` | Create a default `Home Assistant` Docker environment for `/var/run/docker.sock` when no equivalent environment exists. |
| `auto_backup_on_start` | `true` | Create a lightweight SQLite backup during startup. |
| `backup_retention` | `5` | Keep the newest local startup backups. |
| `direct_proxy_token` | empty | Token required in `X-Dockhand-Proxy-Token` on port `3001`. |
| `direct_api_token_access` | `false` | Let integrations call `/api/` on port `3001` with a Dockhand API token. |

## 🔢 Versioning

The add-on version stays anchored to the bundled Dockhand version.

Example:

| Surface | Example |
|---|---|
| Bundled Dockhand image | `fnsys/dockhand:v1.0.43` |
| Beta preview of the new upstream | `1.0.43.1-beta.1` |
| Stable release of that preview | `1.0.43.1` |
| Stable wrapper-only fix on top | `1.0.43.2` |

Wrapper-only stable updates use numeric revisions (`X.Y.Z.N`) so Home Assistant can sort them as updates from `X.Y.Z`. A beta must carry a revision (`X.Y.Z.N-beta.M`), so an upstream bump validated through beta lands on `X.Y.Z.1` rather than a bare `X.Y.Z`.

## 📖 Documentation

- [Installation](docs/installation.md) · [Troubleshooting](docs/troubleshooting.md) · [Migration](docs/migration.md)
- [Release channels](docs/channels.md) · [Release process](docs/release.md) · [Upgrade checklist](docs/upgrade-checklist.md)
- [Security model](docs/security-model.md) · [Supply chain](docs/supply-chain.md) · [Architecture](docs/architecture.md)
- [Backup and restore](docs/backup-restore.md) · [Support bundle](docs/support-bundle.md)

## 🤝 Contributing

- A problem: [Getting help](.github/SUPPORT.md).
- [CONTRIBUTING.md](CONTRIBUTING.md) · [DEVELOPMENT.md](DEVELOPMENT.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · [SECURITY.md](SECURITY.md) (a security problem goes there, privately, never in a public issue).

## 🧭 How it's made

Maintained by [JigSawFr](https://github.com/JigSawFr), with AI coding assistants as part of the
toolbox: the maintainer decides scope and what ships, and every change is reviewed and tested
before it reaches `main`.

## 📜 License and credits

**Apache-2.0** (see [`LICENSE`](LICENSE)). Based on the Apache-2.0 work of
[`alexschwantes/home-assistant-dockhand-app`](https://github.com/alexschwantes/home-assistant-dockhand-app),
adapted for independent community maintenance.

Dockhand itself is developed by [Finsys](https://github.com/Finsys/dockhand). This repository packages the
upstream application; it does not replace upstream Dockhand licensing, privacy or support terms.

<sub>Not affiliated with or endorsed by Dockhand, Finsys or the Home Assistant project.</sub>
