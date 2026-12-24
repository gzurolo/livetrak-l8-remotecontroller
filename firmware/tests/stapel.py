import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from t50 import *
m,w=state(); m=dict(m); m.update(SW)
s=Sim(m,{**MA}); 
try: s.call(0xc04bf848,{},maxi=20000000)
except Exception as e: print('aborted',type(e).__name__,str(e)[:200])
print('Zoom full setup: stack at least',0xc0700000-s.minsp)
