# 🔐 k-bw — Sovereign Bitwarden Appliance

> **Zero Trust · AI-Blind · ACID Durable**  
> The authoritative appliance for Bitwarden organization vault control. Keep AI agents and LLMs blind to your real secrets while giving them full auditing and refactoring powers.

---

## 🏛️ Project Architecture (Sovereign Tree)

```ascii
BW-PROXY PROJECT
├── 📂 src/k_bw/     ◄── Core Engine (ACID Transaction, WAL, Redaction)
├── 📂 scripts/          ◄── Host-side Shims (Dynamic porting, Browser HITL)
├── 📂 docs/             ◄── Deep-dive Hardening & Operator Guides
├── 📄 install.sh        ◄── System-wide Appliance Installer (Root-owned)
├── 📄 Makefile          ◄── Developer & Release Automator
└── 📄 Dockerfile        ◄── Multi-stage Hardened Runtime
```

---

## 🚀 Installation Modes

### A. Appliance Mode (Standard Pro)
Ideal for production use. Installs a root-owned binary and uses the official image.

**Via curl (Zero-Clone):**
```bash
curl -fsSL https://raw.githubusercontent.com/kpihx-labs/kpihx-bw/main/install.sh | sudo bash
```

**What it does internally:**
1.  **Image**: Pulls `ghcr.io/kpihx-labs/k-bw:latest`.
2.  **Binary**: Creates `/usr/local/bin/k-bw` (owned by root).
3.  **Config**: Seeds `~/.config/k-bw/` (owned by the invoking user).
4.  **Data**: Creates a persistent Docker volume `k-bw-data`.

---

### B. Developer Mode (Source Clone)
Ideal for contribution or source-level auditing.

```bash
git clone https://github.com/kpihx-labs/kpihx-bw.git
cd kpihx-bw
make docker-install  # Requires SUDO for builds
```

Or from GitLab:
```bash
git clone https://gitlab.com/kpihx-labs/kpihx-bw.git
cd kpihx-bw
```

---

## ⚙️ Core Mechanisms (The Magic)

### 1. The HITL Browser Flux
When an AI agent requests a vault change, the proxy intercepts the execution:
1.  **Port Allocation**: The host shim finds a free random port.
2.  **Container Launch**: The appliance starts, mapping the internal HITL server to that port.
3.  **URL Interception**: The shim detects the Approval URL in stdout and **automatically opens your browser**.
4.  **Human Approval**: You review the rationale and the diff, then approve with your Master Password.

### 2. The 3-Phase ACID Commit (WAL)
Every mutation is transactional.
- **Simulation**: Actions are validated in RAM first.
- **WAL**: Actions are encrypted and logged to disk *before* execution.
- **Commit**: Actions are sent to the Bitwarden CLI.
- **Rollback**: If a crash occurs, the proxy performs a LIFO rollback on the next start.

### 3. Scoped Union Fetch
To handle organizational vaults without metadata loss:
- The proxy discovers all accessible **Organizations** and **Collections** first.
- It then performs scoped queries (`--organizationid`) to fetch "rich" items with full metadata.
- It merges results with the global vault list, ensuring organizational assignments are preserved.

---

## 🕹️ Interface Modes

### 1. CLI Mode (Recommended for Humans & AI Agents) 🚀
The CLI is the most efficient and agnostic way to interact with the appliance. It uses RPC 2.0 (JSON), supports exact examples, and provides rich help documentation.

**For AI Agents:** Using the CLI via `run_command` is more token-efficient than MCP and offers greater flexibility.
```bash
k-bw admin status   # Health check
k-bw admin unlock   # Create a 5-minute session lease
k-bw do list-items  # Quick redacted scan
```

**Command Output & Autosave:** Large `do` results (e.g. `get-vault-map`, audit scans) print to stdout and also autosave under `/var/tmp/k_bw` when `-o/--output-file` is omitted. Change the directory via `output.autosave_directory` in `config.yaml` or the `K_BW_AUTOSAVE_DIR` environment variable.

> [!TIP]
> **AI Integration**: To enable full AI recognition of these commands, copy the `.agents/skills/k-bw` directory to your global `~/.agents/skills/` or into a project-specific `.agents/skills/` directory.

### 2. MCP Mode (Standard Stdio)
Start the stdio server for standard MCP clients like Gemini, Claude, or Cursor.
```bash
k-bw mcp serve
```

---

## 🛠️ Maintenance & Release

- **Update**: `curl ... | sudo bash` (re-runs the installer).
- **Uninstall**: `sudo ./uninstall.sh`.
- **Release (Dev)**: `make release` (automatic tagging and GHCR propulsion).

---

## ⚖️ License
Business Source License 1.1 (BUSL-1.1) — Licensor: KpihX, Licensed Work: `kpihx-bw 4.0.1`.
Additional Use Grant: production use solely for personal, noncommercial purposes or noncommercial teaching and academic research.
Change Date: **2030-12-29** · Change License: **AGPL-3.0-only**.
See `LICENSE` for the full terms; commercial licensing inquiries: kapoivha@gmail.com.

Designed with ❤️ by **KpihX**.
