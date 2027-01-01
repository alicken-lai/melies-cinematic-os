# SPDX-License-Identifier: Apache-2.0
"""CPU painter raster from Blender-projected polygons, then FFmpeg encode."""
import json,sys,subprocess,pathlib
from PIL import Image,ImageDraw,ImageFont
from previs import FPS
frames=json.loads(pathlib.Path(sys.argv[1]).read_text()); out=sys.argv[2]; label=sys.argv[3]
font=ImageFont.truetype("DejaVuSans.ttf",13); small=ImageFont.truetype("DejaVuSans.ttf",11)
cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pixel_format","rgb24","-video_size","480x270","-framerate",str(FPS),"-i","-","-an","-c:v","libx264","-preset","fast","-crf","19","-pix_fmt","yuv420p",out]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for f in frames:
    im=Image.new("RGB",(480,270),(25,35,43));d=ImageDraw.Draw(im)
    for xy in f["grid"]:d.line([tuple(x) for x in xy],fill=(45,61,71),width=1)
    for _,rgb,poly in f["polys"]:d.polygon([tuple(x) for x in poly],fill=tuple(rgb),outline=tuple(max(0,c-14) for c in rgb))
    d.rectangle((0,0,480,26),fill=(15,21,27)); d.text((10,5),label,fill=(240,241,232),font=font)
    d.rectangle((0,239,480,270),fill=(15,21,27));d.text((10,246),f'{f["id"]}  /  {f["purpose"].upper()}   |   {f["lens"]} mm',font=small,fill=(216,224,222))
    d.text((401,246),f'{f["frame"]/24:05.2f}s',font=small,fill=(216,224,222))
    d.rectangle((0,267,round((f["frame"]+1)/720*480),270),fill=(222,179,99))
    p.stdin.write(im.tobytes())
p.stdin.close()
if p.wait():raise SystemExit("FFmpeg failed")
