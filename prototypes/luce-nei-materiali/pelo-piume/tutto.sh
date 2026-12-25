#!/bin/sh
# PROTOTYPE - NOT FOR PRODUCTION
# Every shot and every comparison of shots/.
cd "$(dirname "$0")" || exit 1
for m in basajaun bonnacon volpe wren; do ./scatta.sh model=$m zoom=near lights=back,side,noon,shade,night; done
for m in ala tarabuso; do ./scatta.sh model=$m lights=back,side,noon,shade,night; done
./scatta.sh model=basajaun lights=back,side,noon
python3 strumenti/tavole.py
