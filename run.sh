#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p results
python3 src/extract.py "${1:-/usr/share/locale/ar/LC_MESSAGES}"
g++ -std=c++17 -O3 -Wall -Wextra src/benchmark.cpp -o benchmark -lz -l:libbz2.so.1.0
{ uname -a; g++ --version; lscpu || (grep -m1 "model name" /proc/cpuinfo || true); dpkg-query -W zlib1g libbz2-1.0 2>/dev/null || true; echo 'flags: -std=c++17 -O3 -Wall -Wextra'; } > results/environment.txt
./benchmark corpus > results/raw.csv
python3 src/analyze.py
python3 src/extended_analysis.py
python3 src/report_tables.py > results/paper_tables.txt
