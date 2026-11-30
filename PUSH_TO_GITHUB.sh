#!/usr/bin/env bash
# =============================================================================
#  VAJRA OS - push this repository to your GitHub account
# =============================================================================
#  Use this when you have a token. Two ways, pick one.
#
#  ---------------------------------------------------------------------------
#  WAY 1 - run this script (nothing is uploaded anywhere except your own repo)
#  ---------------------------------------------------------------------------
#      export GH_TOKEN=ghp_xxxxxxxxxxxxxxxxxxxx
#      ./PUSH_TO_GITHUB.sh <your-github-username> <repo-name>
#
#      ./PUSH_TO_GITHUB.sh deshwalrockstar vajra-os
#
#  It creates the repository if it does not exist yet, then pushes `main`.
#
#  ---------------------------------------------------------------------------
#  WAY 2 - plain git, if you already made the repo on github.com
#  ---------------------------------------------------------------------------
#      git remote add origin https://<username>:<token>@github.com/<username>/<repo>.git
#      git branch -M main
#      git push -u origin main
#
#  ---------------------------------------------------------------------------
#  SAFETY
#  ---------------------------------------------------------------------------
#  * The token is never written into this file or into .git/config permanently -
#    the remote URL is removed at the end.
#  * Use a classic token with the `repo` scope, and delete it from
#    github.com/settings/tokens when you are done.
#  * Never paste a token into a chat you do not control, and never commit it.
# =============================================================================
set -euo pipefail

USERNAME="${1:-}"
REPO="${2:-vajra-os}"

if [ -z "$USERNAME" ]; then
    echo "usage: ./PUSH_TO_GITHUB.sh <github-username> [repo-name]"
    exit 1
fi

if [ -z "${GH_TOKEN:-}" ]; then
    echo "error: set GH_TOKEN first"
    echo "   export GH_TOKEN=ghp_xxxxxxxxxxxxxxxxxxxx"
    exit 1
fi

cd "$(dirname "$0")"

echo "==> checking the token is valid"
API_USER=$(curl -s -H "Authorization: token $GH_TOKEN" https://api.github.com/user | sed -n 's/.*"login": *"\([^"]*\)".*/\1/p' | head -1)
if [ -z "$API_USER" ]; then
    echo "error: GitHub rejected the token"
    exit 1
fi
echo "    authenticated as: $API_USER"

echo "==> creating $USERNAME/$REPO if it does not exist"
HTTP=$(curl -s -o /tmp/ghcreate.json -w '%{http_code}' \
    -H "Authorization: token $GH_TOKEN" \
    -H "Accept: application/vnd.github+json" \
    https://api.github.com/user/repos \
    -d "{\"name\":\"$REPO\",\"description\":\"VAJRA OS - firmware for the ESP32-S3 N16R8 handheld. Fork of Bruce.\",\"private\":false}")
if [ "$HTTP" = "201" ]; then
    echo "    created"
elif [ "$HTTP" = "422" ]; then
    echo "    already exists, reusing it"
else
    echo "    WARNING: create returned HTTP $HTTP - trying to push anyway"
fi

echo "==> pushing main"
git remote remove origin 2>/dev/null || true
git remote add origin "https://$USERNAME:$GH_TOKEN@github.com/$USERNAME/$REPO.git"
git branch -M main
git push -u origin main

echo "==> removing the token from .git/config"
git remote set-url origin "https://github.com/$USERNAME/$REPO.git"

echo
echo "done. your repository is at:"
echo "   https://github.com/$USERNAME/$REPO"
echo
echo "clone it anywhere with:"
echo "   git clone https://github.com/$USERNAME/$REPO.git"
