#!/bin/bash
# GYM-370: the same walk 10 times, each from a freshly cleared app.
pass=0
for i in 1 2 3 4 5 6 7 8 9 10; do
  adb shell pm clear com.liftonrecord.test >/dev/null
  if timeout 600 python3 -u .github/workflows/walk.py; then pass=$((pass+1)); echo "RUN $i PASS"; else echo "RUN $i FAIL"; fi
done
echo "TOTAL $pass of 10"; [ $pass = 10 ]
