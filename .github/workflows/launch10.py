"""GYM-370: why is the app sometimes not open after a launch? Three ways of launching, 20 each, on each emulator."""
import subprocess, sys, time
APP = 'com.liftonrecord.test'
def sh(*a): return subprocess.run(['adb', *a], capture_output=True, text=True, timeout=90).stdout
closed_all = 0
for mode in ('wipe then open at once', 'wipe, wait 5 s, open', 'no wipe, close and reopen'):
    n = lost = closed = 0
    for i in range(20):
        sh('logcat', '-b', 'all', '-c')
        if mode.startswith('wipe'): sh('shell', 'pm', 'clear', APP)
        else: sh('shell', 'am', 'force-stop', APP)
        if mode != 'wipe then open at once': time.sleep(5)
        sh('shell', 'am', 'start', '-n', f'{APP}/.MainActivity'); time.sleep(7)
        if sh('shell', 'echo', 'here').strip() != 'here': lost += 1; time.sleep(10); continue
        if sh('shell', 'pidof', APP).strip(): n += 1; continue
        closed += 1; print(f'CLOSED [{mode}] launch {i + 1}')
        for line in sh('logcat', '-d', '-b', 'events,system,crash,main').splitlines():
            if APP in line or 'AndroidRuntime' in line or 'F DEBUG' in line or 'F libc' in line: print('   ', line[:260])
        sys.stdout.flush()
    closed_all += closed; print(f'LAUNCHES {sys.argv[1]} [{mode}]: {n} open, {lost} emulator lost, {closed} closed', flush=True)
