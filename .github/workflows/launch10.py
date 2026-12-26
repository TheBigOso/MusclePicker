"""Opens the app 10 times from cleared, and says whether it is still open 8 seconds later."""
import subprocess, sys, time
APP = 'com.liftonrecord.test'
def sh(*a): return subprocess.run(['adb', *a], capture_output=True, text=True, timeout=90).stdout
n = lost = 0
for i in range(10):
    sh('shell', 'pm', 'clear', APP); sh('logcat', '-c'); sh('shell', 'am', 'start', '-n', f'{APP}/.MainActivity'); time.sleep(8)
    if sh('shell', 'echo', 'here').strip() != 'here': lost += 1; print('EMULATOR LOST at launch', i + 1, flush=True); time.sleep(10); continue
    if sh('shell', 'pidof', APP).strip(): n += 1
    else: print('CLOSED at launch', i + 1, sh('logcat', '-d', '-t', '200')[-9000:], flush=True)
print(f'LAUNCHES {sys.argv[1]}: {n} open, {lost} emulator lost, {10 - n - lost} closed'); sys.exit(10 - n - lost > 0)
