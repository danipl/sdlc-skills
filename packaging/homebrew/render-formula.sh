#!/usr/bin/env bash
# Print the Homebrew formula for one sdlc-skills version published on npm.
# Usage: packaging/homebrew/render-formula.sh 0.1.0 > Formula/sdlc-skills.rb
set -euo pipefail

version="${1:?usage: $0 <version>}"
version="${version#v}"
url="https://registry.npmjs.org/sdlc-skills/-/sdlc-skills-${version}.tgz"

# npm can take a moment to serve a version it just accepted, so retry.
sha=""
for _ in 1 2 3 4 5 6; do
  if sha=$(curl -fsSL "$url" | shasum -a 256 | cut -d' ' -f1) && [ -n "$sha" ]; then break; fi
  sha=""
  sleep 10
done
[ -n "$sha" ] || { echo "error: cannot download $url" >&2; exit 1; }

sed -e "s/@VERSION@/${version}/g" -e "s/@SHA256@/${sha}/g" \
  "$(dirname "$0")/sdlc-skills.rb.in"
