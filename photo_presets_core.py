"""Photo presets for SDXL and SD 1.5, without Forge dependencies."""
import json
import math
import os
import tempfile
from pathlib import Path

BASE = "RAW photograph, realistic textures, natural colors, accurate exposure"
NEGATIVE = "cartoon, illustration, painting, anime, CGI, 3d render, plastic texture, oversaturated, blurry, watermark"
PRESETS = {
    "Général": (768, 768, 30, 5.5, "natural lighting, documentary photography, 35mm lens", ""),
    "Portrait": (832, 1216, 32, 5.5, "portrait photography, 85mm lens, natural skin texture, soft light", "plastic skin, distorted anatomy, extra fingers"),
    "Paysage": (1216, 832, 30, 5.0, "landscape photography, 24mm lens, atmospheric perspective, natural light", "artificial landscape"),
    "Nuit / Ville": (1216, 832, 34, 5.5, "night street photography, tripod, realistic street lights and reflections, natural shadows", "unrealistic reflections, excessive glow"),
    "Intérieur": (1024, 768, 30, 5.5, "architectural photography, realistic materials, straight vertical lines, natural shadows", "distorted perspective"),
    "Macro": (1024, 768, 32, 5.5, "macro photography, 100mm macro lens, fine surface details, natural depth of field", "artificial texture"),
    "Animaux": (1216, 832, 32, 5.5, "wildlife photography, telephoto lens, natural fur and feather detail, natural habitat", "distorted anatomy"),
    "Architecture": (1216, 832, 32, 5, "architectural photography, straight verticals, realistic building materials, balanced exposure", "warped buildings"),
    "Automobile": (1216, 832, 32, 5.5, "automotive photography, realistic paint reflections, accurate wheels, natural environment", "distorted wheels"),
    "Studio professionnel": (832, 1216, 32, 5.5, "professional studio photography, softbox lighting, natural skin texture, accurate colors", "waxy skin"),
    "Noël / Illuminations": (832, 1216, 34, 5.5, "documentary night photography, real evergreen pine needles, warm white Christmas lights, glass ornaments, realistic reflections, balanced highlights, 35mm lens", "fake tree, plastic branches, excessive glow"),
}
def suffixes(name):
    *_, positive, negative = PRESETS[name]
    return ", ".join((BASE,positive)), ", ".join(filter(None,(NEGATIVE,negative)))

def merge(text, addition, old_additions):
    text = (text or "").strip()
    for old in old_additions:
        if text == old: text = ""; break
        if text.endswith(", "+old): text = text[:-len(old)-2].rstrip(); break
    return ", ".join(filter(None,(text,addition)))

def settings(name, family, prompt="", negative="", hires=False):
    w,h,steps,cfg,_,_=PRESETS[name]
    if family=="SD 1.5":
        w,h = (512,768) if h>w else (768,512) if w>h else (512,512)
        steps=min(steps,30); cfg=6.5
    elif family=="SDXL - VRAM limitée":
        factor=min(1,768/max(w,h))
        w,h=max(256,round(w*factor/8)*8),max(256,round(h*factor/8)*8)
    elif family!="SDXL":
        raise ValueError("Famille de modèles inconnue")
    p,n=suffixes(name)
    old=[suffixes(x) for x in PRESETS]
    return dict(prompt=merge(prompt,p,[x[0] for x in old]),
                negative=merge(negative,n,[x[1] for x in old]),width=w,height=h,
                steps=steps,cfg=cfg,sampler="DPM++ 2M SDE",scheduler="Karras",
                batch_size=1,batch_count=1,hires=bool(hires),scale=1.5,denoise=.25,hires_steps=12)
def detect_family(checkpoint, vram_mib):
    name=str(checkpoint or "").lower().replace("_"," ")
    if any(x in name for x in ("flux","sd3","sd 3","lightning","turbo","lcm","refiner")):
        raise ValueError("Modèle spécial ou Refiner : utilisez ses réglages propres.")
    if "realistic vision" in name or "realisticvision" in name or "v1-5" in name or "sd15" in name:
        return "SD 1.5","Realistic Vision" if "vision" in name else "SD 1.5"
    if any(x in name for x in ("realvisxl","juggernaut","sdxl","sd xl","sd-xl")):
        family="SDXL - VRAM limitée" if vram_mib is None or vram_mib<10000 else "SDXL"
        model="Juggernaut XL" if "juggernaut" in name else "RealVisXL" if "realvisxl" in name else "SDXL"
        return family,model
    raise ValueError("Modèle non reconnu : choisissez manuellement SDXL ou SD 1.5.")

CUSTOM_KEYS=("width","height","steps","cfg","sampler","scheduler","batch_size","batch_count","hires","scale","denoise","hires_steps","upscaler")
def validate_custom(values):
    if set(values)!=set(CUSTOM_KEYS): raise ValueError("Preset incomplet.")
    result=dict(values)
    for k,lo,hi in (("width",64,2048),("height",64,2048),("steps",1,150),("cfg",1,30),("batch_size",1,8),("batch_count",1,100),("scale",1,4),("denoise",0,1),("hires_steps",0,150)):
        v=result[k]
        if type(v) not in (int,float) or not math.isfinite(v) or not lo<=v<=hi: raise ValueError("Valeur invalide : "+k)
        if k in ("width","height","steps","batch_size","batch_count","hires_steps") and int(v)!=v: raise ValueError("Entier requis : "+k)
    if result["width"]%8 or result["height"]%8: raise ValueError("Dimensions multiples de 8 requises.")
    if type(result["hires"]) is not bool: raise ValueError("Haute résolution invalide.")
    for k in ("sampler","scheduler","upscaler"):
        if not isinstance(result[k],str) or not result[k] or len(result[k])>150: raise ValueError("Choix invalide : "+k)
    return result

def read_custom(path):
    path=Path(path)
    if not path.exists(): return {}
    data=json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data,dict) or len(data)>100: raise ValueError("Fichier de presets invalide.")
    return {name:validate_custom(values) for name,values in data.items()}

def save_custom(path,name,values):
    name=str(name or "").strip()
    if not name or len(name)>60 or any(ord(c)<32 for c in name): raise ValueError("Nom de preset invalide (1 à 60 caractères).")
    path=Path(path)
    data=read_custom(path)
    if name in data: raise ValueError("Ce nom existe déjà. Choisissez un nouveau nom.")
    if len(data)>=100: raise ValueError("Limite de 100 presets.")
    data[name]=validate_custom(values)
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(dir=path.parent,prefix=".presets-")
    try:
        with os.fdopen(fd,"w",encoding="utf-8") as out: json.dump(data,out,ensure_ascii=False,indent=2)
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
    return data

def self_test():
    for name in PRESETS:
        for family in ("SDXL","SDXL - VRAM limitée","SD 1.5"):
            s=settings(name,family,"a giant Christmas tree","my negative")
            assert s["prompt"].startswith("a giant Christmas tree, ")
            assert s["negative"].startswith("my negative, ")
            assert s["width"]%8==s["height"]%8==0 and s["batch_size"]==1
            assert not s["hires"] and s["sampler"]=="DPM++ 2M SDE"
            if family=="SDXL - VRAM limitée": assert max(s["width"],s["height"])<=768
            t=settings(name,family,s["prompt"],s["negative"])
            assert t==s
            t=settings("Portrait",family,s["prompt"],s["negative"],True)
            assert t["prompt"].count(BASE)==1 and t["hires"] and t["denoise"]==.25
    assert settings("Portrait","SDXL")["height"]==1216
    assert settings("Paysage","SDXL")["width"]==1216
    assert detect_family("RealVisXL_V5.0_fp16.safetensors",8192)==("SDXL - VRAM limitée","RealVisXL")
    assert detect_family("Juggernaut-XL_v9",12288)==("SDXL","Juggernaut XL")
    assert detect_family("Realistic_Vision_V6.0_NV_B1_fp16",8192)[0]=="SD 1.5"
    try: detect_family("FLUX.1",8192)
    except ValueError: pass
    else: raise AssertionError("Unsupported family accepted")
    with tempfile.TemporaryDirectory() as td:
        file=Path(td)/"custom.json"
        sample=settings("Portrait","SDXL")
        sample["upscaler"]="R-ESRGAN 4x+"
        sample={k:sample[k] for k in CUSTOM_KEYS}
        assert save_custom(file,"Mon portrait",sample)["Mon portrait"]==sample
        assert read_custom(file)["Mon portrait"]==sample
        try: save_custom(file,"Mon portrait",sample)
        except ValueError: pass
        else: raise AssertionError("Overwriting preset accepted")
    print("Photo presets: all families, dimensions, prompt preservation and idempotence passed")
if __name__=="__main__": self_test()
