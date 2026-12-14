#!/bin/sh
# Copy the shared stylesheet and script into every tradition section.
# Edit shared/compare.css or shared/compare.js, then run this file.
set -e
cd "$(dirname "$0")/.."
for section in apologetics catholic judaism islam bahai lds; do
  mkdir -p "$section/assets"
  cp shared/compare.css "$section/assets/compare.css"
  cp shared/compare.js "$section/assets/compare.js"
  echo "synced $section/assets"
done
