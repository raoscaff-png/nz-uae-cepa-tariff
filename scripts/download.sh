#!/bin/sh
# Fetch the official annex from MFAT into source/ and check it.
set -eu
cd "$(dirname "$0")/.."
mkdir -p source
F=Annex-2-A-General-Notes-and-Schedules-of-Tariff-Commitments.pdf
curl -sfL -o "source/$F" "https://www.mfat.govt.nz/assets/Trade-agreements/UAE-CEPA/$F"
shasum -a 256 -c data/source-files.sha256
