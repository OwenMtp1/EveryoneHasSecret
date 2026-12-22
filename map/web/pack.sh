# compresse tout ce qui concerne une zone : sh pack.sh q1
cd "$(dirname "$0")"; mkdir -p data
for f in /tmp/web/raw/$1_*.glb; do n=$(basename $f .glb); case $n in monde_ext) a="512 256 0";; *_ext) a="512 256 0.0002";; *_int_*) a="512 0 0.0003";; q5_objets) a="384 0 0.0004 0 pieces";; q6_objets|q7_objets|q8_objets|q9_objets|q10_objets|q11_objets|q12_objets) a="256 0 0.0004";; *_objets) a="256 0 0.006 0 objets";; monde_col) a="256 0 0.00002 0 col";; *_col) a="256 0 0.00012 0 col";; esac; node pack.mjs $f data/$n.glb $a 2>&1 | grep " tri " | grep -v quantize; done
