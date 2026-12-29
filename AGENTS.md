# AGENTS.md — k-bw

> Project context for all AI agents working in this repository.

## KπX Mantras

**Exploration:** Problem First → Why before How → Visualization
**Architecture:** 0 Trust · 100% Control | 0 Magic · 100% Transparency | 0 Hardcoding · 100% Flexibility

## Project Overview

| Field | Value |
|-------|-------|
| Purpose | Bitwarden MCP proxy — organizational vault control while keeping LLMs blind to secrets |
| Stack | Python (uv), FastMCP (stdio), Pydantic, Fernet-encrypted WAL, Browser HITL, ephemeral Docker runtime |
| Status | Production v4.0.0, Sovereign Appliance, GHCR automated publishing, user-owned config, Scoped Union Fetch |
| Binaries | `k-bw` (System-wide shim), `install.sh`, `uninstall.sh` |
| Remotes | `github: kpihx-labs/kpihx-bw`, `gitlab: kpihx-labs/kpihx-bw` |
| Config | `~/.config/k-bw/` (config.yaml, docker.env, logs, WAL) |
| Docs | `README.md`, `docs/` (Appliance, Hardening, Audit) |

## Architecture

```
AI agent
  → k-bw (MCP tools: 16 StrEnum actions)
      → Pydantic read/write firewall
      → Human-in-the-loop (Agnostic Web UI / TTY Fallback)
      → ACID 3-phase commit + WAL (Fernet-encrypted, PBKDF2-HMAC-SHA256)
      → bw CLI (subprocess, memory-wiped)
```

Core files: `src/k_bw/server.py`, `transaction.py`, `wal.py`, `models.py`, `config.py`, `ui.py`, `web_ui.py`, `scrubber.py`

## Architecture Rules

- **Security-first** — schema validation, human approval, WAL durability, and rollback matter more than convenience
- **Never log secrets** — the project exists to keep LLMs blind to real vault values
- **Test before release** — any change to redaction, rollback, or audit behavior must pass the full test suite
- **ACID invariant** — every vault mutation goes through the 3-phase commit engine; no raw `bw` calls
- **Sync docs** — `README.md`, `CHANGELOG.md`, `TODO.md`, and this file must be updated together on any action surface, transaction engine, or security posture change
- **Privacy Rule (Public Anonymity)** — NEVER include the real name (Ivann KAMDEM), internal project names (k-homelab), or private email/phone in public-facing files like `README.md` or `pyproject.toml`. Use only the alias `KpihX` and the generic project context.

## Recent Evolution

- **2026-09-10: Sovereign Rename, v4.0.0 k-bw**
  - **Unified identity**: bw-proxy and bw-mcp fused into k-bw (package k_bw, binary k-bw, image ghcr.io/kpihx-labs/k-bw).
  - **User-owned config**: state moved from /etc/bw-proxy and ~/.bw/proxy to ~/.config/k-bw/ (config.yaml, docker.env, logs, WAL); install seeds it owned by the invoking user.
  - **Env prefix**: BW_PROXY_* renamed to K_BW_* (K_BW_DATA, K_BW_CONFIG_PATH, K_BW_DOCKER_IMAGE, K_BW_DOCKER_VOLUME); BW_URL and BW_EMAIL unchanged (Bitwarden creds).
  - **Remotes**: github kpihx-labs/kpihx-bw and gitlab kpihx-labs/kpihx-bw (top-level, public); topics mcp and proxy; PyPI kpihx-bw (binary stays k-bw).

- **2026-04-27: Sovereign Appliance Standardization — v3.6.1**
  - **Agnostic System Appliance**: Transitioned to a root-owned system installation model using `/usr/local/bin` and `/etc/k-bw`.
  - **GHCR Automated Publishing**: Configured GitHub Actions to build and push multi-arch (amd64/arm64) images to the GitHub Container Registry.
  - **System-Wide Installers**: Created `install.sh` and `uninstall.sh` for one-click deployment without source code dependencies.
  - **Scoped Union Fetch Fixes**: Aligned the test suite with the new aggregate vault discovery logic.

- **2026-04-27: Meticulous Test Suite & Schema Hardening — v3.6.0**
  - **100% Verified Scoped Fetch**: Confirmed via a multi-stage test suite that Organization and Collection metadata are correctly preserved and linked for all items.
  - **Organization Creation Fix**: Added missing `collection_ids` to `CreateItemAction` and updated `transaction.py` to correctly route collection assignments during creation.
  - **Schema Duplication Cleanup**: Removed duplicate `BaseAction` and `RefactorOperation` definitions in `models.py` that were causing Pydantic validation drift.
  - **End-to-End Audit & Refactor Verification**: Successfully tested `find-duplicates` and `vault_refactor` (move) on live organization items, verifying blind secret movement.
  - **Daemon-Aware Workflow**: Hardened the testing protocol to account for daemon-side code caching, ensuring all updates are correctly loaded via a full runtime restart.

- **2026-04-27: Default Trash Exclusion — v3.5.3**
  - **Clean View by Default**: Changed `get_vault_map` default `trash_state` to `"none"`. The proxy now focuses on the active "Living Vault" by default, ignoring the noise of the trash.
  - **Implicit Sync Hardening**: Verified that all vault operations maintain the mandatory sync preflight.

- **2026-04-27: Scoped Union Fetch & Metadata-Aware Merge — v3.5.2**
  - **Scoped Discovery Phase**: Re-architected `get_vault_map` to perform early discovery of Organizations and Collections, using them as scopes for deep item retrieval.
  - **Iterative Org Fetching**: The proxy now performs an explicit `list items --organizationid <id>` for every detected organization to bypass the Bitwarden CLI's global list metadata limitations.
  - **Metadata-Aware Deduplication**: Rewrote `_dedupe_by_id` to prefer items with valid `organizationId` and `collectionIds`, ensuring that "rich" items from scoped fetches correctly overwrite "orphan" items from the global list.
  - **Source Fix vs Patch**: Transitioned from a naive single-fetch strategy to an aggregate discovery model that treats the vault as a union of personal and organizational scopes.

- **2026-04-27: Persistent Runtime (Daemon Mode) Architecture — v3.5.1**
  - **Machine Identity Stabilization**: Transitioned to a persistent container model (`k-bw-runtime-<uid>-<hash>`) to ensure the Bitwarden CLI sees a stable Hostname and Machine-ID across commands, solving decryption failures.
  - **Hybrid Routing**: The host shim now automatically detects or starts a background daemon and routes all `do` and `admin` commands via `docker exec`, while preserving one-shot `mcp serve` compatibility.
  - **Active Lease Monitoring**: The daemon automatically monitors the `session_lease.json` and self-terminates after a 5-minute grace period if no lease is active, ensuring zero resource waste.
  - **Zero-Prompt Workflows**: Verified that `admin unlock` followed by any `do` command (like `get-vault-map`) operates entirely without password prompts by leveraging the persistent local state and encrypted lease.
  - **CLI Logic Hardening**: Fixed state mismatch (`valid` vs `active`) and restored security-best-practice vault relocking.

- **2026-04-27: Unlock Lease, Policy-Driven `do`, and WAL Session-Key Alignment — v3.2.0**
  - **Docker unlock lease**: `k-bw admin unlock|lock` now manage a short-lived encrypted Docker-only unlock lease so repeated `do` commands can reuse a valid session without repeated password prompts.
  - **Policy-driven `do` commands**: auth, sync, unlock-lease reuse, and autosave eligibility are now explicit command policies instead of one generic vault wrapper.
  - **Combined HITL review**: password+review flows now use one shared `prompt_review` path, removing the useless intermediate confirmation layer.
  - **Session-key WAL alignment**: transaction recovery and WAL encryption are now compatible with unlock-lease reuse, keeping ACID flows functional without persisting the Master Password.

- **2026-04-26: CLI Contract Homogenization & Structured Logic Payloads — v3.1.0**
  - **Structured logic outputs**: CLI-facing logic functions now return JSON-compatible dictionaries consistently instead of mixing plain strings, JSON strings, and ad hoc payloads.
  - **Admin surface centralization**: `login`, `logout`, `status`, and `config get|set|edit` now define the whole operator/admin control plane; the old `admin setup` path is retired.
  - **Browser config editing**: `k-bw admin config edit` now opens the full `config.yaml` in a browser editor, validates YAML before write, and updates the real file only after explicit apply.
  - **Meta-option discipline**: `--format`, `--output-file`, and `--examples` are now reserved for `k-bw do`, keeping `admin` and `mcp` intentionally simple.

- **2026-04-26: CLI Surface Consolidation & Test Unification — v3.0.0**
  - **Dedicated MCP namespace**: server lifecycle commands now live under `k-bw mcp ...` instead of the root command surface, separating runtime control from operator/admin workflows.
  - **Default stdio route preserved**: zero-argument invocation still starts the MCP server, but now resolves internally to `k-bw mcp serve`.
  - **Pytest-only test tree**: CLI audit coverage now lives in pytest, while the ad hoc performance benchmark moved out of `tests/` into `scripts/`.
  - **Scratch hygiene**: transient `scratch/live_*` artifacts are ignored and cleaned so they stop polluting commits.

- **2026-04-25: Typed CLI Bridge Validation & Rich Schema Help — v2.6.4**
  - **Pydantic V2 at the CLI edge**: `k-bw do` now validates typed operands with `TypeAdapter(...)` before dispatch instead of relying only on loose Typer coercion or downstream logic failures.
  - **Dynamic Signature Parity**: The operator CLI surface is generated directly from `logic.py`, keeping subcommands, help text, and parameter names aligned with the source-of-truth business functions.
  - **Readable Complex Schemas**: `k-bw do help` now renders JSON schemas with Rich syntax highlighting, making nested or polymorphic payload structures easier to inspect during operator use.
  - **Alias De-duplication**: Generated CLI option aliases are de-duplicated so flags such as `--folder-id` do not register twice or emit Click parser warnings.

- **2026-04-25: Vault Map Determinism & CLI Ergonomics — v2.6.1**
  - **Predictable Read Semantics**: `get_vault_map` now post-filters Bitwarden CLI results defensively, skips irrelevant fetches for narrow searches, and de-duplicates active/trash collisions by ID.
  - **Operator CLI Cleanup**: `k-bw do` now exposes a more consistent named-flag surface (`--email`, `--file`, `--type`, `--tx-id`, `--n`, etc.) while preserving positional compatibility.
  - **Autosave Artifacts**: `do` command results now auto-save under `/var/tmp/k_bw` whenever `-o/--output-file` is not provided (configurable via `output.autosave_directory` / `K_BW_AUTOSAVE_DIR`).
  - **Coverage Expansion**: Regression tests now explicitly cover vault-map scope, temp autosave, and CLI option aliasing.

- **2026-04-25: CLI Export, JSON Import & Hardening — v2.6.0**
  - **Operator File Workflows**: Added `--output-file` across `k-bw do` commands and a new `do import-json` path that routes file-backed operations through the standard transaction engine.
  - **HTTPS Parity**: Local self-signed certificates now include SAN entries for `localhost` and loopback, improving browser acceptance of secure HITL URLs.
  - **Rollback Validation**: Added explicit tests for rollback-stage failures, incremental WAL consumption, and failed recovery preservation.
  - **Coverage Growth**: Project test collection now stands at 103 tests.

- **2026-04-25: Ephemeral Docker Runtime & Dynamic HITL Ports — v2.5.0**
  - **One Invocation = One Container**: Docker mode no longer starts a resident `serve` process. The host wrapper now launches `docker run --rm` for each MCP/admin/do invocation.
  - **Dynamic Port Allocation**: HITL uses a free loopback port chosen by the host wrapper for each invocation, eliminating fixed-port contention with overlapping Docker flows.
  - **Host Browser Ownership**: Browser opening is now fully owned by the host shim; in-container auto-open is disabled in Docker mode.
  - **No Daemon Semantics in Docker**: `status` / `stop` / `restart` are shell-mode concepts only; Docker mode is intentionally one-shot.

- **2026-04-24: Agnostic Web Approval UI — v2.3.0**
  - **Total Browser-Based HITL:** Unified all user interactions (Transactions, Comparisons, Duplicate Scans, Auth) into a lightweight `HTTPServer` on `localhost:1138`. Zenity dependency completely removed.
  - **Wow Interface:** Premium Glassmorphism design with clear rationale and destructive operation warnings.
  - **Cross-Platform:** Works on Linux, Mac, Windows, and Remote (via SSH forwarding).
  - **Networking Hardening:** AppArmor profile updated to allow local network streams; Docker ports exposed.

- **2026-04-24: Distribution & RAM-Only Hardening — v2.2.2**
  - **Classic install split:** `make install` is now the user-space CLI install; hardened `/opt` flow moved to `make install-hardened`.
  - **RAM-only auth:** no parent-environment `BW_PASSWORD` / `BW_SESSION` ingestion; every operation prompts, creates a fresh session, and wipes it.
  - **Docker hardening:** pinned SHA-verified Bitwarden CLI, non-root runtime, no secret env passthrough, headless default, Linux/X11 GUI overlay optional.
  - **Runtime naming:** current config now uses `k-bw` and `~/.bw/proxy`; historical changelog entries remain historical.

- **2026-04-23: Automated Discovery & Setup — v2.2.0**
  - **Automated setup:** `k-bw admin setup` command for step-by-step auth discovery.
  - **Sequence logic:** Strict URL -> Email -> Password flow with session check.
  - **Environment parity:** Added `.env.example` and full `.env` support in Docker.
  - **Secure Persistence:** Session is persisted internally; secrets are NEVER exposed in output.
  - **TUI fallback:** Robust getpass/input fallback for non-GUI environments.

- **2026-04-23: Sovereign Appliance Hardening — v2.1.0**
  - **X11 Automation:** Integrated `xhost` and UID/GID mapping in `Makefile` and `docker-compose` for seamless Zenity HITL.
  - **Transparent Errors:** Switched all UI/Security failures to `SecureProxyError` for clear reporting without leaking secrets.
  - **Persistent Sovereign Data:** Migrated named volumes to host-native bind-mounts (`~/.bw/proxy`) for transparent logs and WAL.
  - **Unified Orchestration:** All deployment, dev-sync, and cleanup now flow through `make`.

- **2026-04-23: Sovereign Hub Transformation — v2.0.0**
  - Renamed and rebranded to **k-bw** for authoritative appliance positioning.
  - Unified CLI: Single binary `k-bw` manages `serve`, `admin`, and `do` modes.
  - Docker-Native: Production multi-stage Dockerfile with X11/HitL stable streams.
  - Centralized Control: Full lifecycle management via `make` targets.
  - Verified stability: historical state before the later Docker/runtime hardening passes and test-suite expansion.

- **2026-04-23: Blind Refactoring — v1.9.2**

- **2026-04-23: Sovereign Sync — Documentation & Binary Alignment**
  - Renamed administration CLI to `k-bw` and synchronized all documentation.
  - Finalized v1.9.2 release with total parity between code, CLI, and simulation guides.
  - Hardened publish workflow with `bw-env` integration in `Makefile`.

- **2026-04-23: Sovereign Hardening — Root-Owned Immutability**
  - Standardized installation to `/opt/k-bw` (code) and `~/.local/bin` (binary).
  - Implemented `REAL_USER` path resolution for root-executed install/uninstall.
  - Hardened AppArmor profile generation with strict `rw` scoping for `~/.bw/mcp`.
  - Added `make audit` for automated installation security validation.
  - Fixed `make check` execution paths for `uv` and `pytest`.

- **2026-04-23: Blind Audit 2.0 & Stability Update**
  - Unified Password-First flow across all sensitive audit tools.
  - Hardened recovery with `check_recovery` integrated into audit entrypoints.
  - Implemented `find_item_duplicates` and `find_all_vault_duplicates` (Total Collision Scan).
  - Optimized Audit Engine with multi-target discovery and dynamic field pathing.
  - Fixed critical `SyntaxError` in `subprocess_wrapper` (nested triple-quotes).

## Evolution Rules

- New feature → update `TODO.md` first, propose before acting
- Significant change → update `AGENTS.md` + `README.md` + `CHANGELOG.md`
- Breaking change → bump version in `pyproject.toml` + entry in `CHANGELOG.md`
- Destructive / security-impacting → **stop and confirm with KπX first**
- **Makefile is the standard task runner** — `make push`, `make test`, `make build`
