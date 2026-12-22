#!/bin/bash
# まとめて文法チェック＋組み立て
cd "$(dirname "$0")/.."; T=$(mktemp --suffix=.js); cat src/{1_base,gfx,3_draw,4_town,5a_cars,5_traffic,6_drive,7_sky,8_ui,9_loop}.js > $T; node --check $T && python3 build.py
