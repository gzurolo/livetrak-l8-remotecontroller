#!/usr/bin/env python3
"""Small helpers for the emulator: device.py <serial> texts|tap <text>|field <n> <input>|shot <file>|back|wait <s>|rotate <n> ..."""
import re,subprocess,sys,time,xml.etree.ElementTree as E
S=sys.argv[1]
def adb(*a,**k): return subprocess.run(['adb','-s',S,*a],capture_output=True,**k).stdout
def tree():
    for _ in range(4):
        t=adb('exec-out','uiautomator','dump','/dev/tty').decode('utf8','replace');i=t.find('<?xml');j=t.rfind('</hierarchy>')
        if i>=0 and j>0: return E.fromstring(t[i:j+12])
        time.sleep(1)
    return E.Element('empty')
def centre(n): x1,y1,x2,y2=map(int,re.findall(r'-?\d+',n.get('bounds')));return str((x1+x2)//2),str((y1+y2)//2)
def name(n): return n.get('text') or n.get('content-desc') or ''
a=sys.argv[2:]
while a:
    b=a.pop(0)
    if b=='texts': print(' | '.join(filter(None,(name(n) for n in tree().iter('node')))))
    elif b=='tap':
        t=a.pop(0);n=[n for n in tree().iter('node') if t.lower() in name(n).lower()]
        if not n: print('NOT FOUND',t);sys.exit(1)
        adb('shell','input','tap',*centre(n[-1]))
    elif b=='field':
        i,t=int(a.pop(0)),a.pop(0);n=[n for n in tree().iter('node') if n.get('class','').endswith('EditText')][i]
        adb('shell','input','tap',*centre(n));time.sleep(1);adb('shell','input','text',t)
    elif b=='back': adb('shell','input','keyevent','4')
    elif b=='wait': time.sleep(float(a.pop(0)))
    elif b=='rotate': adb('shell','settings','put','system','accelerometer_rotation','0');adb('shell','settings','put','system','user_rotation',a.pop(0))
    elif b=='shot': open(a.pop(0),'wb').write(adb('exec-out','screencap','-p'))
