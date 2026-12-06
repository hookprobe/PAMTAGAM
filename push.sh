#!/bin/bash
# Commit and push this folder to GitHub under your own git identity.
# usage: bash push.sh git@github.com:<owner>/crystallum-reticulatum.git
set -e
cd "$(dirname "$0")"
REMOTE="${1:?give the repo URL, e.g. git@github.com:<owner>/crystallum-reticulatum.git}"
[ -d .git ] || git init -b main
git add -A
git commit -m "PAMTAGAM: corrected model, SolidCraft master, 672-piece complex, 1:30 kit with fit checks"
git remote get-url origin >/dev/null 2>&1 || git remote add origin "$REMOTE"
git push -u origin main
