// runs the page's own sums on the cases given by the second model
const f=require('./site/live.js'),fs=require('fs'),C=JSON.parse(fs.readFileSync(0,'utf8'));
process.stdout.write(JSON.stringify(C.map(c=>c.pp?f.ppRun(c.pp):(q=>({gap:q.gap,now:q.now,first:q.first,need:f.rbNeed(c.x),price:f.rbPrice(c.x,c.g),rent:f.rbRent(c.x,c.g)}))(f.rbRun(c.x,c.g)))));
