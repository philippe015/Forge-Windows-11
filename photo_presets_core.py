"""Photo presets for SDXL and SD 1.5, without Forge dependencies."""
import json
import math
import os
import tempfile
from pathlib import Path
import importlib.util
_spec=importlib.util.spec_from_file_location('philou_photo_profiles',Path(__file__).resolve().parent/'photo_intelligence_core.py')
_profiles=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_profiles)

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
    "Reportage / photo de rue": (1216,832,28,5.0,"candid street photography, ordinary everyday scene, available light, authentic imperfections, 35mm lens","staged scene, artificial bokeh"),
    "Portrait naturel": (832,1216,32,5.0,"unretouched portrait photograph, subtle skin pores, fine facial hair, natural asymmetry, diffuse window light, 85mm lens","beauty filter, waxy skin, airbrushed skin, artificial eyes"),
    "Portrait en pied": (832,1216,34,5.5,"full body portrait, realistic proportions, relaxed pose, natural perspective, entire subject in frame","cropped feet, fused fingers, extra limbs"),
    "Mode / éditorial": (832,1216,32,5.5,"editorial fashion photography, realistic fabric drape, accurate textile weave, soft directional light","plastic fabric, distorted anatomy"),
    "Nature / forêt": (1216,832,32,5.0,"outdoor nature photography, botanical detail, natural foliage, realistic atmospheric scattering, diffuse daylight","repeated foliage, neon colors"),
    "Mer / plage": (1216,832,30,5.0,"coastal photography, natural water movement, fine sand detail, realistic horizon, balanced highlights","artificial waves, tilted horizon"),
    "Montagne": (1216,832,32,5.0,"mountain landscape photograph, geological detail, natural atmospheric perspective, realistic snow and rock texture","impossible rock formations, excessive HDR"),
    "Neige / hiver": (1216,832,32,5.0,"winter documentary photograph, delicate snow texture, neutral white balance, retained highlight detail","blue snow cast, blown highlights"),
    "Coucher de soleil": (1216,832,30,5.0,"natural golden hour photograph, realistic warm sunlight, soft shadows, preserved sky highlights","neon sky, excessive saturation"),
    "Ciel étoilé": (1216,832,34,5.0,"night sky landscape photograph, realistic star field, natural low light, subtle sensor grain, long exposure","oversized stars, artificial nebula, fantasy sky"),
    "Sport / action": (1216,832,32,5.5,"sports photography, decisive moment, fast shutter, anatomically plausible movement, realistic motion","impossible pose, duplicated limbs"),
    "Produit / objet": (1024,1024,30,5.0,"commercial product photography, accurate materials, clean controlled lighting, realistic contact shadows, sharp detail","floating object, distorted shape, fake reflections"),
    "Cuisine / gastronomie": (1024,1024,30,5.0,"editorial food photography, natural food texture, realistic portions, diffuse side light, accurate colors","plastic food, artificial shine"),
    "Bijoux / détail": (1024,1024,34,5.5,"macro jewelry photography, accurate metal and gemstone reflections, controlled specular highlights","melted metal, impossible reflections"),
    "Immobilier": (1216,832,32,5.0,"real estate photography, level camera, straight verticals, natural window light, realistic room proportions","warped walls, extreme fisheye"),
    "Fêtes / feu d’artifice": (1216,832,34,5.5,"documentary night photograph, realistic festive lighting, balanced exposure, natural light falloff, tripod","oversized lights, excessive bloom, fake reflections"),
    "Noël / Illuminations": (832, 1216, 34, 5.5, "documentary night photography, real evergreen pine needles, warm white Christmas lights, glass ornaments, realistic reflections, balanced highlights, 35mm lens", "fake tree, plastic branches, excessive glow"),
}
# Keep legacy suffixes recognizable for users upgrading from 0.7.
ENHANCE={
 "Général":("unretouched everyday photograph, realistic tonal range","overprocessed HDR, excessive sharpening"),
 "Portrait":("subtle skin imperfections, natural facial asymmetry, realistic catchlights","beauty filter, airbrushed skin, glassy eyes"),
 "Paysage":("realistic atmospheric haze, retained highlights, fine landscape detail","extreme HDR, fantasy terrain"),
 "Nuit / Ville":("realistic exposure, subtle sensor grain, preserved shadows","neon oversaturation, excessive bloom"),
 "Intérieur":("balanced window exposure, realistic contact shadows","warped furniture, extreme wide angle"),
 "Macro":("fine microtexture, plausible optical depth of field","synthetic texture, excessive sharpening"),
 "Animaux":("species-appropriate anatomy, individual fur strands","human-like eyes, duplicate limbs"),
 "Architecture":("level camera, accurate vanishing points","impossible structure, fisheye distortion"),
 "Automobile":("realistic tire tread, accurate body panel gaps","duplicate wheels, melted bodywork"),
 "Studio professionnel":("subtle skin pores, restrained retouching, realistic catchlights","beauty filter, overprocessed skin"),
 "Noël / Illuminations":("full tree in frame, individual evergreen needles, subtle winter shadows, realistic exposure, small specular highlights","synthetic tree, glowing plastic, excessive bloom"),
}
QUALITY=("Rapide","Équilibré","Détails")
FORMATS={"Selon le preset":None,"Carré 1:1":(1024,1024),"Portrait 2:3":(832,1216),"Paysage 3:2":(1216,832),"Panoramique 16:9":(1344,768),"Vertical 9:16":(768,1344),"Classique 4:3":(1152,864)}
def legacy_suffixes(name):
    *_, positive, negative=PRESETS[name]
    return ", ".join((BASE,positive)), ", ".join(filter(None,(NEGATIVE,negative)))
def suffixes(name):
    p,n=legacy_suffixes(name)
    a,b=ENHANCE.get(name,("",""))
    return ", ".join(filter(None,(p,a))),", ".join(filter(None,(n,b)))
def merge(text,addition,old_additions):
    text=(text or "").strip()
    # Remove only complete, known preset phrases; retain surrounding studio/user text.
    padded=", "+text+", "
    for old in sorted(set(old_additions),key=len,reverse=True):
        token=", "+old+", "
        while old and token in padded:
            padded=padded.replace(token,", ",1)
    text=padded[2:-2].strip() if len(padded)>=4 else ""
    return ", ".join(filter(None,(text,addition)))
def dimensions(name,family,quality,format_name):
    w,h=FORMATS[format_name] or PRESETS[name][:2]
    if format_name=="Selon le preset" and name=="Général" and family!="SD 1.5": w=h=1024
    if family=="SD 1.5":
        if format_name=="Selon le preset":
            w,h=(512,768) if h>w else (768,512) if w>h else (512,512)
        budget={"Rapide":262144,"Équilibré":393216,"Détails":491520}[quality]
        max_side=896
    elif family=="SDXL - VRAM limitée":
        budget={"Rapide":589824,"Équilibré":786432,"Détails":1048576}[quality]
        max_side=1344
    elif family=="SDXL":
        budget={"Rapide":786432,"Équilibré":1048576,"Détails":1310720}[quality]
        max_side=1536
    else:raise ValueError("Famille de modèles inconnue.")
    factor=min(math.sqrt(budget/(w*h)),max_side/max(w,h))
    # Do not needlessly enlarge small SD 1.5 defaults, or standard landscape buckets.
    if quality!="Détails" or family=="SD 1.5":factor=min(1,factor)
    w=max(256,int(w*factor//8)*8)
    h=max(256,int(h*factor//8)*8)
    return w,h
def settings(name,family,prompt="",negative="",hires=False,quality="Équilibré",format_name="Selon le preset",enrich=True,detected=""):
    _,_,steps,cfg,_,_=PRESETS[name]
    w,h=dimensions(name,family,quality,format_name)
    sampler="DPM++ 2M SDE"
    if family=="SD 1.5":
        steps=min(steps,30);cfg=6.5;sampler="DPM++ 2M"
    if detected=="Juggernaut XL":
        cfg=min(cfg,5);sampler="DPM++ 2M";steps=max(steps,30)
    if detected=="Realistic Vision":sampler="DPM++ 2M"
    if quality=="Rapide":steps=max(20,steps-8)
    elif quality=="Détails":steps=min(42,steps+6)
    # Model-specific baseline; preserve existing scene and resolution logic.
    profile_name="SDXL Base 1.0" if detected=="SDXL Base 1.0" else detected
    if profile_name in _profiles.PROFILES and ((profile_name=="Realistic Vision")== (family=="SD 1.5")):
        steps,cfg,sampler,_=_profiles.profile(profile_name,quality,"Portrait" in name or name=="Studio professionnel")
    p,n=suffixes(name)
    old=[fn(x) for x in PRESETS for fn in (suffixes,legacy_suffixes)]
    # Stronger restraint for portraits, weaker denoise for faces/textures.
    denoise=.20 if name in ("Portrait","Portrait naturel","Portrait en pied","Studio professionnel","Macro","Bijoux / détail") else .25
    return dict(prompt=merge(prompt,p,[x[0] for x in old]) if enrich else prompt,
                negative=merge(negative,n,[x[1] for x in old]) if enrich else negative,
                width=w,height=h,steps=steps,cfg=cfg,sampler=sampler,scheduler="Karras",
                batch_size=1,batch_count=1,hires=bool(hires),scale=1.5,denoise=denoise,hires_steps=12 if quality!="Détails" else 16)
def describe(name,model,values,quality,high,detected=""):
    msg=f"{name} | {quality} | {detected or model}\n{values['width']} × {values['height']} | {values['steps']} étapes | CFG {values['cfg']:g}\n{values['sampler']} / {values['scheduler']} | 1 image"
    if high:msg+=f"\nHaute résolution ×{values['scale']:g}, débruitage {values['denoise']:g}, {values['hires_steps']} étapes."
    if model=="SDXL - VRAM limitée" and quality=="Détails":msg+="\nAttention : proche de 1 MP, plus lent sur 8 Go. Réduisez si nécessaire."
    return msg
def detect_family(checkpoint, vram_mib):
    name=str(checkpoint or "").lower().replace("_"," ")
    if any(x in name for x in ("flux","sd3","sd 3","lightning","turbo","lcm","refiner")):
        raise ValueError("Modèle spécial ou Refiner : utilisez ses réglages propres.")
    if "realistic vision" in name or "realisticvision" in name or "v1-5" in name or "sd15" in name:
        return "SD 1.5","Realistic Vision" if "vision" in name else "SD 1.5"
    if any(x in name for x in ("realvisxl","juggernaut","sdxl","sd xl","sd-xl")):
        family="SDXL - VRAM limitée" if vram_mib is None or vram_mib<10000 else "SDXL"
        model="Juggernaut XL" if "juggernaut" in name else "RealVisXL" if "realvisxl" in name else "SDXL Base 1.0" if _profiles.model_profile(checkpoint)=="SDXL Base 1.0" else "SDXL"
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
    assert len(PRESETS)==27
    for name in PRESETS:
        for family in ("SDXL","SDXL - VRAM limitée","SD 1.5"):
            for quality in QUALITY:
                for fmt in FORMATS:
                    s=settings(name,family,"a giant Christmas tree","my negative",quality=quality,format_name=fmt)
                    assert s["prompt"].startswith("a giant Christmas tree, ")
                    assert s["negative"].startswith("my negative, ")
                    assert s["width"]%8==s["height"]%8==0 and s["batch_size"]==1
                    assert not s["hires"]
                    if family=="SDXL - VRAM limitée": assert s["width"]*s["height"]<=1048576
                    if family=="SD 1.5": assert s["width"]*s["height"]<=491520
                    t=settings(name,family,s["prompt"],s["negative"],quality=quality,format_name=fmt)
                    assert t==s
                    t=settings("Portrait",family,s["prompt"]+", softbox lighting",s["negative"],True)
                    assert t["prompt"].count(BASE)==1 and t["hires"] and t["denoise"]==.2
                    assert "softbox lighting" in t["prompt"]
    assert settings("Portrait","SDXL")["height"]==1216
    assert settings("Paysage","SDXL")["width"]==1216
    assert settings("Général","SDXL - VRAM limitée")["width"]==880
    oldp,oldn=legacy_suffixes("Portrait")
    upgraded=settings("Noël / Illuminations","SDXL","my scene, "+oldp,oldn)
    assert upgraded["prompt"].count(BASE)==1 and "85mm lens" not in upgraded["prompt"]
    assert settings("Portrait","SDXL","my scene","my negative",enrich=False)["prompt"]=="my scene"
    assert settings("Portrait","SDXL",detected="Juggernaut XL")["sampler"]=="DPM++ 2M"
    assert detect_family("sd_xl_base_1.0.safetensors",8192)==("SDXL - VRAM limitée","SDXL Base 1.0")
    assert settings("Portrait","SDXL",detected="SDXL Base 1.0")["cfg"]==5.2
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
