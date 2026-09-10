#!/bin/bash
set -e

# --- Configuration ---
APP_NAME="k-bw"
BIN_DEST="/usr/local/bin/$APP_NAME"
REAL_USER="${SUDO_USER:-root}"
REAL_HOME="$(getent passwd "$REAL_USER" | cut -d: -f6)"
CONFIG_DIR="$REAL_HOME/.config/k-bw"
VOLUME_NAME="k-bw-data"

# --- Colors ---
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${RED}🗑️  Purging k-bw Sovereign Appliance...${NC}"

# Check for root
if [ "$EUID" -ne 0 ]; then
  echo -e "${RED}Error: Please run as root (sudo).${NC}"
  exit 1
fi

# 1. Remove System Binary
if [ -f "$BIN_DEST" ]; then
  echo -e "${BLUE}Removing system binary: $BIN_DEST...${NC}"
  rm -f "$BIN_DEST"
fi

# 2. Remove System Config
if [ -d "$CONFIG_DIR" ]; then
  echo -e "${BLUE}Removing system configuration: $CONFIG_DIR...${NC}"
  rm -rf "$CONFIG_DIR"
fi

# 3. Purge Docker Image
echo -e "${BLUE}Removing Docker image: ghcr.io/kpihx-labs/k-bw:latest...${NC}"
docker rmi ghcr.io/kpihx-labs/k-bw:latest 2>/dev/null || true

# 4. Handle Persistent Data
echo -en "${RED}Do you want to PERMANENTLY delete the vault data (Docker Volume: $VOLUME_NAME)? [y/N]: ${NC}"
read -r response
if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
  echo -e "${RED}🔥 Deleting Docker volume $VOLUME_NAME...${NC}"
  docker volume rm "$VOLUME_NAME" || true
else
  echo -e "${GREEN}✅ Data volume preserved.${NC}"
fi

echo -e "${GREEN}✅ k-bw Appliance has been completely removed from the system.${NC}"
