"""Creative Studio PRO: local inventory, safe safetensors import and tile geometry."""
import json
import math
import os
import shutil
import struct
import tempfile
from pathlib import Path
CONTROL={
 "Contours / Canny":("Canny","canny",0.75,0.0,0.85),
 "Profondeur":("Depth","depth",0.7,0.0,0.85),
 "Pose humaine":("OpenPose","pose",0.8,0.0,0.9),
 "Lignes / Architecture":("Lineart","lineart",0.65,0.0,0.8),
}
def guide(kind,family,names):
    if family not in ("SDXL","SD 1.5"):raise ValueError("Famille inconnue.")
    label,key,weight,start,end=CONTROL[kind]
    candidates=[n for n in names if key in n.lower()]
    return {"type":label,"family":family,"weight":weight,"start":start,"end":end,"candidates":candidates}
def tag(name,weight):
    if not isinstance(name,str) or not name.strip() or len(name)>240 or any(c in name for c in "<>:\r\n"):
        raise ValueError("Nom LoRA non compatible avec la syntaxe Forge.")
    if not math.isfinite(weight) or not 0<=weight<=1.5:raise ValueError("Poids hors limites.")
    return f"<lora:{name}:{weight:.2f}>"
def inventory(root,limit=3000):
    root=Path(root)
    if not root.is_dir():return []
    result=[]
    for parent,dirs,files in os.walk(root,followlinks=False):
        dirs[:]=[d for d in dirs if not Path(parent,d).is_symlink()]
        for name in sorted(files):
            p=Path(parent,name)
            if p.suffix.lower() not in (".safetensors",".pt",".ckpt",".pth",".bin",".patch") or p.is_symlink():continue
            try:
                result.append((p.relative_to(root).as_posix(),p.stat().st_size))
            except OSError:continue
            if len(result)>=limit:return sorted(result)
    return sorted(result)
def validate_safetensors(path):
    path=Path(path)
    size=path.stat().st_size
    if path.suffix.lower()!=".safetensors" or not 10<=size<=12*1024**3:raise ValueError("Fichier safetensors requis (12 Gio max).")
    with path.open("rb") as f:
        n=struct.unpack("<Q",f.read(8))[0]
        if not 2<=n<=16*1024**2 or n>size-8:raise ValueError("En-tête safetensors invalide.")
        header=json.loads(f.read(n))
    if not isinstance(header,dict):raise ValueError("En-tête invalide.")
    tensors=[]
    for k,v in header.items():
        if k=="__metadata__":continue
        if not isinstance(v,dict) or not isinstance(v.get("shape"),list) or not isinstance(v.get("dtype"),str):raise ValueError("Tenseur invalide.")
        offsets=v.get("data_offsets")
        if not isinstance(offsets,list) or len(offsets)!=2 or any(type(x) is not int for x in offsets) or not 0<=offsets[0]<=offsets[1]<=size-8-n:raise ValueError("Offsets invalides.")
        tensors.append(tuple(offsets))
    if not tensors:raise ValueError("Aucun tenseur.")
    cursor=0
    for start,end in sorted(tensors):
        if start!=cursor:raise ValueError("Données discontinues ou chevauchantes.")
        cursor=end
    if cursor!=size-8-n:raise ValueError("Taille des données incohérente.")
    return size
def import_model(source,root):
    source=Path(source)
    size=validate_safetensors(source)
    root=Path(root)
    root.mkdir(parents=True,exist_ok=True)
    name=source.name
    if any(c in name for c in '<>:"/\\|?*') or name.endswith((" ",".")):raise ValueError("Nom de fichier incompatible.")
    dest=root/name
    if dest.exists():raise FileExistsError("Un modèle du même nom existe : aucun écrasement.")
    if shutil.disk_usage(root).free<size+16*1024**2:raise OSError("Espace disque insuffisant.")
    fd,tmp=tempfile.mkstemp(prefix=".philou-import-",suffix=".part",dir=root)
    try:
        with os.fdopen(fd,"wb") as out,source.open("rb") as inp:
            shutil.copyfileobj(inp,out,1024*1024)
            out.flush()
            os.fsync(out.fileno())
        if Path(tmp).stat().st_size!=size:raise OSError("Copie incomplète.")
        # Atomic promotion without replacing any pre-existing checkpoint.
        if os.name=="nt":os.rename(tmp,dest)
        else:os.link(tmp,dest)
        return dest.name,size
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
def target_size(w,h,mode):
    if min(w,h)<8 or w*h>36_000_000:raise ValueError("Image source hors limites (36 MP).")
    long,short={"4K":(3840,2160),"8K":(7680,4320)}[mode]
    mw,mh=(long,short) if w>=h else (short,long)
    ratio=min(mw/w,mh/h)
    return max(1,round(w*ratio)),max(1,round(h*ratio))
def tile_plan(w,h,mode,scale,tile,pad):
    target=target_size(w,h,mode)
    if scale not in (2,3,4) or tile not in (128,256,384,512) or not 8<=pad<=64:raise ValueError("Paramètres de tuiles invalides.")
    if target[0]<=w and target[1]<=h:return target,(w,h),[]
    # Limit full RGB assembly to 40 MP. No giant float accumulation buffers.
    factor=min(1.,math.sqrt(40_000_000/(w*h*scale*scale)))
    sw,sh=max(8,int(w*factor)),max(8,int(h*factor))
    if sw*sh*scale*scale>40_000_000:raise ValueError("Image intermédiaire trop grande.")
    tiles=[]
    for y in range(0,sh,tile):
        for x in range(0,sw,tile):
            a,b=min(sw,x+tile),min(sh,y+tile)
            outer=(max(0,x-pad),max(0,y-pad),min(sw,a+pad),min(sh,b+pad))
            tiles.append(((x,y,a,b),outer))
    if len(tiles)>256:raise ValueError("Trop de tuiles : choisissez une taille supérieure.")
    return target,(sw,sh),tiles
def self_test():
    assert tag("portrait_v1",.75)=="<lora:portrait_v1:0.75>"
    try:tag("x:1",.5)
    except ValueError:pass
    else:raise AssertionError("Invalid LoRA tag accepted")
    assert guide("Contours / Canny","SDXL",["canny.safetensors","depth.safetensors"])["candidates"]==["canny.safetensors"]
    target,source,tiles=tile_plan(1024,576,"8K",4,256,24)
    assert target==(7680,4320) and source==(1024,576)
    assert sum((a[2]-a[0])*(a[3]-a[1]) for a,b in tiles)==source[0]*source[1]
    assert all(b[0]<=a[0]<a[2]<=b[2] and b[1]<=a[1]<a[3]<=b[3] for a,b in tiles)
    assert tile_plan(3840,2160,"4K",4,256,24)[2]==[]
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/"test.safetensors"
        header=json.dumps({"x":{"dtype":"U8","shape":[2],"data_offsets":[0,2]}}).encode()
        path.write_bytes(struct.pack("<Q",len(header))+header+b"\x01\x02")
        dest=Path(d)/"models"
        assert import_model(path,dest)[0]==path.name
        assert inventory(dest)==[(path.name,path.stat().st_size)]
        try:import_model(path,dest)
        except FileExistsError:pass
        else:raise AssertionError("Model overwritten")
        path.write_bytes(b"bad")
        try:validate_safetensors(path)
        except ValueError:pass
        else:raise AssertionError("Invalid file accepted")
    print("Creative Studio inventory, safetensors and tile plan tests passed")
if __name__=="__main__":self_test()
