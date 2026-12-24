"""One file with everything inside: opens with a double click, no server, no internet needed (the font falls back when offline)."""
import os, re, json, sys
A='/tmp/claude-0/s/368265425706/scratchpad/atlas/'; O=sys.argv[1] if len(sys.argv)>1 else A+'India property atlas.html'
h=open(A+'site/index.html').read(); css=open(A+'site/atlas.css').read(); esc=lambda t:t.replace('</','<\\/').replace('<!--','<\\!--')
assert h.count('<link rel="stylesheet" href="atlas.css">')==1; h=h.replace('<link rel="stylesheet" href="atlas.css">','<style>'+css+'</style>')
data=''.join(f'<script type="application/json" data-f="{f}">{esc(json.dumps(json.load(open(A+"site/data/"+f)),ensure_ascii=False,separators=(",",":")))}</script>\n' for f in sorted(os.listdir(A+'site/data')) if f.endswith('.json'))
js='<script>window.OFFLINE=1</script>'+''.join('<script>'+open(A+'site/'+f).read().replace('</script','<\\/script')+'</script>' for f in('builder.js','machine.js','check.js','atlas.js'))
a='<script src="builder.js"></script><script src="machine.js"></script><script src="check.js"></script><script src="atlas.js"></script>'; assert h.count(a)==1; h=h.replace(a,data+js)
open(O,'w',encoding='utf-8').write(h); print(O,os.path.getsize(O)//1024,'KB')
