# makes Bubble-Wash-Kingdom-for-ChatGPT.pdf from page.html:  bash make.sh <folder with the screens, *.jpg> <out.pdf>
set -e;here=$(cd "$(dirname "$0")" && pwd);tmp=$(mktemp -d);mkdir $tmp/s
for f in "$1"/*.jpg;do convert "$f" -resize 460x -quality 80 -strip $tmp/s/$(basename "$f");done
sed "s#url(FONT)#url(file://$here/../../Game/web/art/nunito.ttf)#" "$here/page.html" > $tmp/page.html
cat > $tmp/pdf.cjs <<'JS'
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage();await p.goto('file://'+process.argv[2]);await p.evaluate(()=>document.fonts.ready);
await p.pdf({path:process.argv[3],preferCSSPageSize:true,printBackground:true,tagged:true,outline:true,displayHeaderFooter:true,headerTemplate:'<span></span>',footerTemplate:'<div style="font:7pt sans-serif;color:#8a6aa3;width:100%;text-align:center"><span class="pageNumber"></span> / <span class="totalPages"></span></div>'});await b.close()})();
JS
node $tmp/pdf.cjs $tmp/page.html "$2";rm -r $tmp
