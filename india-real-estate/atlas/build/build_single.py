"""One file with everything inside: opens with a double click, no server, no internet needed (the font falls back when offline)."""
import os, re, json, sys
A='/tmp/claude-0/s/368265425706/scratchpad/atlas/'; O=sys.argv[1] if len(sys.argv)>1 else A+'India property atlas.html'
h=open(A+'site/index.html').read(); css=open(A+'site/atlas.css').read(); esc=lambda t:t.replace('</','<\\/').replace('<!--','<\\!--')
assert h.count('<link rel="stylesheet" href="atlas.css">')==1; h=h.replace('<link rel="stylesheet" href="atlas.css">','<style>'+css+'</style>')
data=''.join(f'<script type="application/json" data-f="{f}">{esc(json.dumps(json.load(open(A+"site/data/"+f)),ensure_ascii=False,separators=(",",":")))}</script>\n' for f in sorted(os.listdir(A+'site/data')) if f.endswith('.json'))
import re as _re; SCRIPTS=_re.findall(r'<script src="([^"]+)"',open(A+'site/index.html').read()); assert SCRIPTS[-1]=='atlas.js' and len(SCRIPTS)>=9,SCRIPTS
js='<script>window.OFFLINE=1</script>'+''.join('<script>'+open(A+'site/'+f).read().replace('</script','<\\/script')+'</script>' for f in SCRIPTS)
a=''.join(f'<script src="{x}"></script>' for x in SCRIPTS); assert h.count(a)==1,'the script tags are not in one run'; h=h.replace(a,data+js)
open(O,'w',encoding='utf-8').write(h); print(O,os.path.getsize(O)//1024,'KB')
