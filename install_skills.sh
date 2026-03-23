#!/usr/bin/env bash
set -e

cd "$(dirname "$0")"
target_skills_dir=~/.openclaw/workspace/skills
mkdir -p "$target_skills_dir"

for skill_dir in skills/*; do
  [ -d "$skill_dir" ] || continue
  skill_name="$(basename "$skill_dir")"
  src="$(pwd)/$skill_dir"
  dst="$target_skills_dir/$skill_name"

  ln -sfn "$src" "$dst"
  echo "[OK] $dst -> $src"
done