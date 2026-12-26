import sys
from PIL import Image
n=sys.argv[2:]; W=Image.new('RGB',(len(n)*380,465+380))
for i,x in enumerate(n):
    try: W.paste(Image.open(f'out/{x}_a.png').convert('RGB').resize((380,465)),(i*380,0)); W.paste(Image.open(f'out/{x}_b.png').convert('RGB').resize((380,380)),(i*380,465))
    except Exception as e: print(x,e)
W.save(sys.argv[1],quality=90)
