set -e
cd /workspace/build
python3 gen_data_js.py
python3 build_site.py
cp data.js /workspace/site/data.js
python3 build_pages.py
python3 build_index.py
cat extra.css >> /workspace/site/style.css
cat glass.css >> /workspace/site/style.css
cat polish.css >> /workspace/site/style.css
cat design.css >> /workspace/site/style.css
node /workspace/build/optimize.mjs
rm -f /workspace/site/live-index.html
mkdir -p /workspace/site/build
cp assemble.py gen_data_js.py build_site.py build_pages.py build_index.py run_all.sh extra.css glass.css polish.css design.css optimize.mjs data.json README.md /workspace/site/build/
echo "BUILD OK"
ls /workspace/site
