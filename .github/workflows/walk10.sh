#!/bin/bash
# GYM-370: the same walk twice on this emulator, each from a freshly cleared app. Five emulators make 10.
adb shell settings put global hide_error_dialogs 1   # the emulator's own home screen freezes; walk.py watches our app itself
adb shell pm disable-user --user 0 com.google.android.googlequicksearchbox >/dev/null 2>&1
sleep 45; bad=0
python3 -u .github/workflows/launch10.py $1
exit 0
