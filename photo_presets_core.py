"""Photo presets for SDXL and SD 1.5, without Forge dependencies."""
BASE = "RAW photograph, realistic textures, natural colors, accurate exposure"
NEGATIVE = "cartoon, illustration, painting, anime, CGI, 3d render, plastic texture, oversaturated, blurry, watermark"
PRESETS = {
    "Général": (768, 768, 30, 5.5, "natural lighting, documentary photography, 35mm lens", ""),
    "Portrait": (832, 1216, 32, 5.5, "portrait photography, 85mm lens, natural skin texture, soft light", "plastic skin, distorted anatomy, extra fingers"),
    "Paysage": (1216, 832, 30, 5.0, "landscape photography, 24mm lens, atmospheric perspective, natural light", "artificial landscape"),
    "Nuit / Ville": (1216, 832, 34, 5.5, "night street photography, tripod, realistic street lights and reflections, natural shadows", "unrealistic reflections, excessive glow"),
    "Intérieur": (1024, 768, 30, 5.5, "architectural photography, realistic materials, straight vertical lines, natural shadows", "distorted perspective"),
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
    print("Photo presets: all families, dimensions, prompt preservation and idempotence passed")
if __name__=="__main__": self_test()
