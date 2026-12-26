"""Walks from sign in to the Workout page on an emulator, by test id, and prints the crash if the app closes."""
import re, subprocess, sys, time
APP = 'com.liftonrecord.test'
def sh(*a, t=90): return subprocess.run(['adb', *a], capture_output=True, text=True, timeout=t).stdout
def alive(): return bool(sh('shell', 'pidof', APP).strip())
def nodes():
    sh('shell', 'uiautomator', 'dump', '/sdcard/u.xml'); x = sh('shell', 'cat', '/sdcard/u.xml')
    out = []
    for n in re.findall(r'<node [^>]*>', x):
        g = lambda k: (re.search(rf' {k}="([^"]*)"', n) or [0, ''])[1]
        b = list(map(int, re.findall(r'\d+', g('bounds'))))
        if len(b) == 4 and b[2] > b[0] and b[3] > b[1]: out.append((g('resource-id'), g('text') or g('content-desc'), b))
    return out
def crash(where):
    print(f'== THE APP CLOSED: {where}'); print(sh('logcat', '-d', '-b', 'crash')[-7000:])
    print(sh('logcat', '-d', '-s', 'ReactNativeJS:V', 'AndroidRuntime:E', 'ReactNative:W', 'unknown:ReactNative:W', 'libc:F', 'DEBUG:F')[-7000:]); sys.exit(1)
def find(want, tries=8, scroll=False):
    for i in range(tries):
        if not alive(): crash(f'looking for {want}')
        for rid, text, b in nodes():
            if re.fullmatch(want, rid) or re.fullmatch(want, text): return rid, text, b
        if scroll and i: sh('shell', 'input', 'swipe', '540', '1700', '540', '900', '300')
        time.sleep(2)
    print('NOT FOUND', want, [(r, t[:30]) for r, t, b in nodes() if r or t][:80]); print(sh('logcat', '-d', '-s', 'ReactNativeJS:V')[-2000:]); sys.exit(2)
def tap(want, **k):
    rid, text, b = find(want, **k); sh('shell', 'input', 'tap', str((b[0] + b[2]) // 2), str((b[1] + b[3]) // 2)); print('tapped', rid or text); time.sleep(2.5)
    if not alive(): crash(f'after {want}')
def say(want, words): tap(want); sh('shell', 'input', 'text', words); sh('shell', 'input', 'keyevent', '111'); time.sleep(1)
sh('logcat', '-c'); sh('shell', 'am', 'start', '-W', '-n', f'{APP}/.MainActivity'); time.sleep(12)
ids = lambda: [r for r, t, b in nodes()]
if 'email' in ids(): say('email', 'a@b.co'); say('password', 'testing123'); tap('sign-in', scroll=True); time.sleep(4)
for step in ('home-start-workout', 'group-Chest', 'next-pick'): tap(step, scroll=True)
time.sleep(3); tap('ex-pick-.*', scroll=True); tap('lets-go', scroll=True)
for i in range(15):
    time.sleep(2)
    if not alive(): crash(f'{2 * i + 4} s after Let\'s go to the workout')
print('STILL OPEN 30 s after Let\'s go'); print([(r, t[:40]) for r, t, b in nodes() if r or t][:40])
print(sh('logcat', '-d', '-s', 'ReactNativeJS:V')[-3000:])
