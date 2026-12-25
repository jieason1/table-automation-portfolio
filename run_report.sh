#!/bin/bash
cd "$(dirname "$0")"
python3 -X utf8 src/build_report.py
python3 -X utf8 src/ai_interpret.py
