#!/bin/bash

# ─────────────────────────────────────────
#  GitVault — Build & Push to Docker Hub
#  Run this once whenever you release a new version.
#  Buyers never need this script.
# ─────────────────────────────────────────

cd "$(dirname "$0")"

DOCKER_USER="vishnun5"   # ← change this to your Docker Hub username
IMAGE_BACKEND="${DOCKER_USER}/gitvault-backend"
IMAGE_FRONTEND="${DOCKER_USER}/gitvault-frontend"
TAG="${1:-latest}"   # pass a version tag as argument, e.g. ./push.sh 1.0.0

G='\033[0;32m'; Y='\033[1;33m'; R='\033[0;31m'; N='\033[0m'

echo ""
echo "  🔐 GitVault — Build & Push"
echo "  Tag: ${TAG}"
echo "  ───────────────────────────────"

# Check Docker running
if ! docker info &> /dev/null; then
  echo -e "${R}  ✗ Docker is not running.${N}"
  exit 1
fi

# Login check
echo -e "${Y}  Logging in to Docker Hub...${N}"
docker login
if [ $? -ne 0 ]; then
  echo -e "${R}  ✗ Docker Hub login failed.${N}"
  exit 1
fi

# Build backend
echo ""
echo -e "${Y}  Building backend...${N}"
docker build -t "${IMAGE_BACKEND}:${TAG}" -t "${IMAGE_BACKEND}:latest" ./backend
if [ $? -ne 0 ]; then echo -e "${R}  ✗ Backend build failed.${N}"; exit 1; fi

# Build frontend
echo ""
echo -e "${Y}  Building frontend...${N}"
docker build -t "${IMAGE_FRONTEND}:${TAG}" -t "${IMAGE_FRONTEND}:latest" ./frontend
if [ $? -ne 0 ]; then echo -e "${R}  ✗ Frontend build failed.${N}"; exit 1; fi

# Push both
echo ""
echo -e "${Y}  Pushing to Docker Hub...${N}"
docker push "${IMAGE_BACKEND}:${TAG}"
docker push "${IMAGE_BACKEND}:latest"
docker push "${IMAGE_FRONTEND}:${TAG}"
docker push "${IMAGE_FRONTEND}:latest"

echo ""
echo -e "${G}  ✓ Done! Images live at:${N}"
echo "  https://hub.docker.com/r/${IMAGE_BACKEND}"
echo "  https://hub.docker.com/r/${IMAGE_FRONTEND}"
echo ""
echo "  Now package the buyer zip:"
echo "  zip -r gitvault-buyer.zip buyer/"
echo ""
