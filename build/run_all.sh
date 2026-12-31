set -e
cd /workspace/build
python3 gen_data_js.py
python3 build_site.py
cp data.js /workspace/site/data.js
cp motion.js /workspace/site/motion.js
cp liquid.css /workspace/site/liquid.css
cp ds.css /workspace/site/ds.css
cp scroll.js /workspace/site/scroll.js
python3 build_pages.py
python3 build_index.py
python3 apply_design.py
cat extra.css >> /workspace/site/style.css
cat design.css >> /workspace/site/style.css
cat liquid.css >> /workspace/site/style.css
node /workspace/build/optimize.mjs
rm -f /workspace/site/live-index.html
mkdir -p /workspace/site/build
cp assemble.py gen_data_js.py build_site.py build_pages.py build_index.py apply_design.py run_all.sh extra.css design.css liquid.css ds.css motion.js scroll.js optimize.mjs data.json README.md /workspace/site/build/
echo "BUILD OK"
ls /workspace/site
