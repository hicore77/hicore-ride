# hg.sh NAME [RAD] : Griff lösen (road, road_b = Bremse gezogen, mtb, mtb_b) und 4 kleine Ansichten
cd /tmp/arm; python3 griffe.py ${2:-road} $1 || exit 1; blender -b -P z_hand.py -- ${2:-road} $1 2>&1 | grep -i -A5 error; python3 -c "
from PIL import Image
W=Image.new('RGB',(1520,1120)); [W.paste(Image.open(f'/tmp/arm/h{i}_${2:-road}_$1.jpg'),((i%2)*760,(i//2)*560)) for i in range(4)]; W.save('/tmp/arm/h_${2:-road}_$1.jpg')"
