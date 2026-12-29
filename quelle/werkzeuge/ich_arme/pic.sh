#!/bin/bash
# pic.sh NAME BIKE 'PL-Liste' [Spalten] : Kachelbild /tmp/arm/neu/NAME.jpg
cd /home/user/hicore-ride/quelle/tests; n=$(node -e "console.log(eval(process.argv[1]).length)" "$3"); C=""; for i in $(seq 0 $((n-1))); do C="$C;$((100+i)),0,0,100,0,1"; done
OUT=/tmp/arm/neu/ B=$2 TOD=${TOD:-nachm} W=${W:-1100} HH=${HH:-690} NAME=$1_ JS="window.PL=$3;$(cat /tmp/arm/tich_snip.js)" CAM="${C:1}" timeout 100 node tradlicht.js 2>&1 | grep -v "agent-proxy\|supabase\|^Use the\|^If a host" | cut -c1-${CUT:-420}
python3 - $1 $n ${4:-2} <<'PY'
import sys; from PIL import Image
n=int(sys.argv[2]); s=int(sys.argv[3]); I=[Image.open(f'/tmp/arm/neu/{sys.argv[1]}_{i}.jpg') for i in range(n)]; w,h=I[0].size; W=Image.new('RGB',(w*min(s,n),h*((n+s-1)//s))); [W.paste(im,((i%s)*w,(i//s)*h)) for i,im in enumerate(I)]; W.save(f'/tmp/arm/neu/{sys.argv[1]}.jpg',quality=90)
PY
