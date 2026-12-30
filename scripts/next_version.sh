#!/usr/bin/env bash
set -euo pipefail

latest_tag="$(git tag --list --sort=-v:refname | grep -E '^v[0-9]+\.[0-9]+\.[0-9]+$' | head -n 1 || true)"

if [[ -z "$latest_tag" ]]; then
  major=0
  minor=0
  patch=0
  range="HEAD"
else
  version="${latest_tag#v}"
  IFS='.' read -r major minor patch <<< "$version"
  range="${latest_tag}..HEAD"
fi

commits="$(git log "$range" --pretty=format:%B)"

if [[ -z "$commits" ]]; then
  exit 0
fi

bump="none"
if echo "$commits" | grep -qE '(^|\n)(feat|fix|refactor|perf|chore)(\([^)]+\))?!:|BREAKING CHANGE:'; then
  bump="major"
elif echo "$commits" | grep -qE '(^|\n)feat(\([^)]+\))?:'; then
  bump="minor"
elif echo "$commits" | grep -qE '(^|\n)fix(\([^)]+\))?:'; then
  bump="patch"
fi

case "$bump" in
  major)
    echo "v$((major + 1)).0.0"
    ;;
  minor)
    echo "v${major}.$((minor + 1)).0"
    ;;
  patch)
    echo "v${major}.${minor}.$((patch + 1))"
    ;;
  none)
    exit 0
    ;;
esac
