import sys
from PIL import Image
n=sys.argv[2:]; c=2 if len(n)<5 else 3; w=1600//c; h=w*9//16; W=Image.new('RGB',(c*w,-(-len(n)//c)*h))
for i,x in enumerate(n):
    try: W.paste(Image.open(f'out/still/{x}.jpg').resize((w,h)),(i%c*w,i//c*h))
    except Exception as e: print(e)
W.save(sys.argv[1],quality=88)
