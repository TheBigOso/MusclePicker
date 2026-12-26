"""Walks from sign in to the Workout page on an emulator, by test id, and prints the crash if the app closes."""
import base64, re, subprocess, sys, time
T0 = time.time()
_print = print
def print(*a): _print(f'[{time.time() - T0:4.0f}s]', *a, flush=True)
APP = 'com.liftonrecord.test'
def sh(*a, t=90): return subprocess.run(['adb', *a], capture_output=True, text=True, timeout=t).stdout
def alive(): return bool(sh('shell', 'pidof', APP).strip())
def nodes():
    t0 = time.time()
    for _ in range(3):  # a moving 3D figure can stop Android giving a reading: never fall back on an old one
        sh('shell', 'rm', '-f', '/sdcard/u.xml'); said = sh('shell', 'uiautomator', 'dump', '/sdcard/u.xml'); x = sh('shell', 'cat', '/sdcard/u.xml')
        if '<node' in x: break
        print('no reading:', said.strip()[:120]); alive() or crash('reading the screen')
    if time.time() - t0 > 6: print(f'slow reading {time.time() - t0:.0f} s')
    out = []
    for n in re.findall(r'<node [^>]*>', x):
        g = lambda k: (re.search(rf' {k}="([^"]*)"', n) or [0, ''])[1]
        b = list(map(int, re.findall(r'\d+', g('bounds'))))
        if len(b) == 4 and b[2] > b[0] and b[3] > b[1]: out.append((g('resource-id'), g('text') or g('content-desc'), b))
    wait = next((b for r, t, b in out if r == 'android:id/aerr_wait'), None)
    if wait:  # Android's "isn't responding" box. Say whose it is: one about our own app is a real failure.
        title = next((t for r, t, b in out if r == 'android:id/alertTitle'), ''); print('box on screen:', title)
        if 'Lift On Record' in title: crash('it stopped responding')
        sh('shell', 'input', 'tap', str((wait[0] + wait[2]) // 2), str((wait[1] + wait[3]) // 2)); time.sleep(4); return nodes()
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
time.sleep(3)
picks = [r for r in ids() if r.startswith('ex-pick-')][:2]; print('picking', picks)
for p in picks: tap(re.escape(p), scroll=True)
tap('lets-go', scroll=True)
def shot(name):
    """A small picture in the log, since the log is the only thing that can be read back from here."""
    raw = subprocess.run(['adb', 'exec-out', 'screencap', '-p'], capture_output=True, timeout=60).stdout; open('s.png', 'wb').write(raw)
    from PIL import Image; im = Image.open('s.png').convert('RGB'); im.resize((360, im.height * 360 // im.width)).save('s.jpg', quality=55)
    d = base64.b64encode(open('s.jpg', 'rb').read()).decode(); print(f'@@{name}@@' + d + '@@end@@')
def text(want): return next((t for r, t, b in nodes() if r == want), None)
bad = []
def ok(cond, what): print(('ok   ' if cond else 'FAIL ') + what); cond or bad.append(what)
for i in range(15):
    time.sleep(2)
    if not alive(): crash(f'{2 * i + 4} s after Let\'s go to the workout')
shot('workout'); seen = ids(); print(seen)
ok('model-player' in seen and 'model-error' not in seen and 'model-loading' not in seen, 'the 3D figure is on the page with no error and not still loading')
shot('later'); print('cpu', sh('shell', 'top', '-b', '-n', '1', '-m', '4')[-420:])
tap('model-play', scroll=True); shot('paused')
tap('exercise-star.*'); shot('starred')
first = None
def top():
    for _ in range(4): sh('shell', 'input', 'swipe', '540', '900', '540', '1900', '200')
    time.sleep(1)
find('sets-for', scroll=True); first = text('sets-for')
if 'set-weight-1' not in ids(): tap('set-1', scroll=True)
tap('set-weight-1', scroll=True); sh('shell', 'input', 'text', '135'); time.sleep(1); sh('shell', 'input', 'keyevent', '4'); time.sleep(2)
tap('set-done-1', scroll=True); find('set-numbers-1', scroll=True); print('set 1 reads', text('set-numbers-1') or text('set-1')); 
ok('135' in ((text('set-numbers-1') or '') + (text('set-1') or '')), 'set 1 keeps 135 after the keyboard is closed first'); shot('set-done')
r, t, b = find('sets-for', scroll=True); y = (b[1] + b[3]) // 2
sh('shell', 'input', 'swipe', '900', str(y), '150', str(y), '200'); time.sleep(4)
if not alive(): crash('after the swipe')
find('sets-for', scroll=True); print('exercise', first, '->', text('sets-for')); ok(text('sets-for') != first, 'a swipe left opens the next exercise')
for _ in range(9):
    sh('shell', 'input', 'swipe', '540', '1800', '540', '700', '250'); time.sleep(1.5)
    if not alive(): crash('scrolling down the page')
shot('bottom'); top(); shot('second')
tap('finish-workout', scroll=True); time.sleep(4); shot('finished')
if not alive(): crash('after Finish workout')
print(sh('logcat', '-d', '-s', 'ReactNativeJS:V')[-3000:]); print('FAILED: ' + '; '.join(bad) if bad else 'ALL PASSED'); sys.exit(1 if bad else 0)
