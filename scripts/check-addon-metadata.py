#!/usr/bin/env python3
"""Validate key Home Assistant add-on metadata invariants without external deps."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "dockhand/config.yaml"
REPOSITORY = ROOT / "repository.yaml"
DOCKERFILE = ROOT / "dockhand/Dockerfile"
NGINX = ROOT / "dockhand/rootfs/etc/nginx/conf.d/ingress.conf"
NGINX_RUN = ROOT / "dockhand/rootfs/etc/services.d/nginx/run"
APPARMOR = ROOT / "dockhand/apparmor.txt"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def scalar(text: str, key: str) -> str | None:
    match = re.search(rf"^{re.escape(key)}:\s*(?:\"([^\"]*)\"|'([^']*)'|([^#\n]+))\s*$", text, re.M)
    if not match:
        return None
    for index in (1, 2, 3):
        if match.group(index) is not None:
            return match.group(index).strip()
    return None


def bool_scalar(text: str, key: str) -> bool | None:
    value = scalar(text, key)
    if value == "true":
        return True
    if value == "false":
        return False
    return None


def block_items(text: str, key: str) -> list[str]:
    match = re.search(rf"^{re.escape(key)}:\s*$\n(?P<body>(?:^[ \t]+-.+$\n?)+)", text, re.M)
    if not match:
        return []
    return [line.strip()[2:].strip() for line in match.group("body").splitlines() if line.strip().startswith("- ")]


def has_data_map(text: str) -> bool:
    return bool(re.search(r"^map:\s*$\n(?:^[ \t]+.*\n)*?^[ \t]+-\s+type:\s+data\s*$\n^[ \t]+read_only:\s+false\s*$", text, re.M))


def has_mapping_key(text: str, block: str, key: str) -> bool:
    match = re.search(rf"^{re.escape(block)}:\s*$\n(?P<body>(?:^[ \t]+[^\n]+\n?)+)", text, re.M)
    return bool(match and re.search(rf"^[ \t]+{re.escape(key)}:\s+", match.group("body"), re.M))


def has_null_mapping(text: str, block: str, key: str) -> bool:
    match = re.search(rf"^{re.escape(block)}:\s*$\n(?P<body>(?:^[ \t]+[^\n]+\n?)+)", text, re.M)
    return bool(match and re.search(rf"^[ \t]+{re.escape(key)}:\s+null\s*$", match.group("body"), re.M))


def is_beta_version(version: str | None) -> bool:
    return bool(version and "-beta." in version)


def main() -> int:
    errors: list[str] = []
    cfg = read(CONFIG)
    repo = read(REPOSITORY)

    config_version = scalar(cfg, "version")
    beta = is_beta_version(config_version)
    expected_config_name = "Dockhand Beta by JigSawFr" if beta else "Dockhand by JigSawFr"
    expected_scalars = {
        "name": expected_config_name,
        "slug": "dockhand",
        "image": "ghcr.io/jigsawfr/dockhand-ha-addon",
    }
    for key, expected in expected_scalars.items():
        actual = scalar(cfg, key)
        if actual != expected:
            errors.append(f"config {key!r} must be {expected!r}, got {actual!r}")

    expected_bools = {
        "ingress": True,
        "ingress_stream": True,
        "docker_api": True,
        "init": False,
    }
    for key, expected in expected_bools.items():
        actual = bool_scalar(cfg, key)
        if actual is not expected:
            errors.append(f"config {key!r} must be {expected!r}, got {actual!r}")

    for key in ["panel_admin", "apparmor", "watchdog"]:
        if scalar(cfg, key) is not None:
            errors.append(f"config {key!r} should be omitted to stay linter-compatible")

    stage = scalar(cfg, "stage")
    if beta:
        if stage != "experimental":
            errors.append("beta config must define stage: experimental")
    elif stage is not None:
        errors.append("stable config must not define stage; it must not be marked experimental")

    arch = block_items(cfg, "arch")
    if arch != ["aarch64", "amd64"]:
        errors.append(f"arch must be ['aarch64', 'amd64'], got {arch!r}")

    if not has_data_map(cfg):
        errors.append("config map must include writable data mapping")

    if not has_null_mapping(cfg, "ports", "3001/tcp"):
        errors.append("ports must include disabled optional direct proxy endpoint 3001/tcp")
    if has_mapping_key(cfg, "ports", "3000/tcp"):
        errors.append("ports must not expose loopback-only Dockhand application port 3000/tcp")
    if not has_mapping_key(cfg, "ports_description", "3001/tcp"):
        errors.append("ports_description must describe optional direct proxy endpoint 3001/tcp")

    dockerfile = read(DOCKERFILE)
    nginx = read(NGINX)
    nginx_run = read(NGINX_RUN)
    apparmor = read(APPARMOR)
    if "HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3" not in dockerfile:
        errors.append("Dockerfile must define the native Docker HEALTHCHECK")
    if "CMD /usr/bin/dockhand-healthcheck || exit 1" not in dockerfile:
        errors.append("Dockerfile HEALTHCHECK must call dockhand-healthcheck")
    if "/usr/bin/dockhand-support-bundle" not in dockerfile:
        errors.append("Dockerfile must make dockhand-support-bundle executable")
    if "/usr/bin/dockhand-seed-ha-environment" not in dockerfile:
        errors.append("Dockerfile must make dockhand-seed-ha-environment executable")
    for package in ["git", "openssh-client"]:
        if not re.search(rf"^[ \t]*{re.escape(package)}[ \t]*\\\\?$", dockerfile, re.M):
            errors.append(f"Dockerfile runtime packages must include {package!r} for Git stack SSH deploys")
    run_script = read(ROOT / "dockhand/rootfs/etc/services.d/dockhand/run")
    if "export DISABLE_FRAME_PROTECTION=true" not in run_script:
        errors.append("Dockhand run script must set DISABLE_FRAME_PROTECTION=true so Home Assistant Ingress can embed it")
    for conf, snippet in (("ingress", "frame-ingress"), ("direct", "frame-direct")):
        text = read(ROOT / f"dockhand/rootfs/etc/nginx/conf.d/{conf}.conf")
        if f"/etc/nginx/{snippet}.conf" not in text:
            errors.append(f"{conf}.conf must include {snippet}.conf so nginx sets the framing policy")
        if not (ROOT / f"dockhand/rootfs/etc/nginx/{snippet}.conf").is_file():
            errors.append(f"missing nginx snippet {snippet}.conf")
    if not re.search(r"^ARG COMPOSE_VERSION=\d+\.\d+\.\d+$", dockerfile, re.M):
        errors.append("Dockerfile must pin the docker compose release (ARG COMPOSE_VERSION) with SHA-256 checksums")
    sub_filter_types = re.search(r"^[ \t]*sub_filter_types[ \t]+([^;]+);", nginx, re.M)
    if sub_filter_types is None:
        errors.append("nginx ingress must declare sub_filter_types so the shim reaches XHTML responses")
    else:
        declared = sub_filter_types.group(1).split()
        if "application/xhtml+xml" not in declared:
            errors.append("nginx ingress must inject shim into application/xhtml+xml")
        if "text/html" in declared:
            # text/html is always covered; the directive's default is exactly that.
            errors.append(
                "nginx ingress must not list text/html in sub_filter_types: it is the "
                "directive's implicit default, and relisting it makes nginx warn "
                "'duplicate MIME type \"text/html\"' on every start"
            )
    if "/usr/bin/dockhand-seed-ha-environment" not in nginx_run:
        errors.append("nginx service must seed the default Home Assistant environment before exposing ingress")
    for entry in ["profile dockhand", "network inet stream,", "network unix stream,", "/var/run/docker.sock rw,", "/data/** rw,"]:
        if entry not in apparmor:
            errors.append(f"AppArmor profile must contain {entry!r}")

    if scalar(cfg, "backup_pre") is None or "wal_checkpoint(TRUNCATE)" not in cfg:
        errors.append("backup_pre must checkpoint the Dockhand SQLite WAL before HA backups")
    backup_exclude = block_items(cfg, "backup_exclude")
    if "\"backups/*.sqlite\"" not in backup_exclude and "backups/*.sqlite" not in backup_exclude:
        errors.append("backup_exclude must exclude lightweight startup SQLite backups")

    for key in ["log_level", "auto_backup_on_start", "backup_retention", "seed_home_assistant_environment"]:
        if not has_mapping_key(cfg, "options", key):
            errors.append(f"options must include {key}")
        if not has_mapping_key(cfg, "schema", key):
            errors.append(f"schema must include {key}")

    devices = block_items(cfg, "devices")
    if "/var/run/docker.sock" not in devices:
        errors.append("config devices must include /var/run/docker.sock")

    repo_name = scalar(repo, "name")
    repo_url = scalar(repo, "url")
    expected_repo_name = "Dockhand Beta by JigSawFr" if beta else "Dockhand by JigSawFr"
    expected_repo_url = "https://github.com/JigSawFr/dockhand-ha-addon#dev" if beta else "https://github.com/JigSawFr/dockhand-ha-addon"
    if repo_name != expected_repo_name:
        errors.append(f"repository.yaml name must be {expected_repo_name!r} for this release channel")
    if repo_url != expected_repo_url:
        errors.append(f"repository.yaml url must be {expected_repo_url!r} for this release channel")

    if errors:
        print("addon_metadata=fail")
        for error in errors:
            print(f"- {error}")
        return 1

    print("addon_metadata=ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
