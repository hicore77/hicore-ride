# hg.sh NAME : Griff lösen (Rennrad) und 4 kleine Ansichten
cd /tmp/arm; python3 griffe.py road $1 || exit 1; blender -b -P z_hand.py -- road $1 2>&1 | grep -i -A5 error; python3 -c "
from PIL import Image
W=Image.new('RGB',(1520,1120)); [W.paste(Image.open(f'/tmp/arm/h{i}_road_$1.jpg'),((i%2)*760,(i//2)*560)) for i in range(4)]; W.save('/tmp/arm/h_road_$1.jpg')"
