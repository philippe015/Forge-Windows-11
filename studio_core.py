"""Studio photo: deterministic prompt assembly and safe output sizing."""
import math
LENSES={"Aucun":"","24 mm grand-angle":"24mm wide-angle lens","35 mm reportage":"35mm documentary photography","50 mm naturel":"50mm prime lens, natural perspective","85 mm portrait":"85mm portrait lens","100 mm macro":"100mm macro lens","200 mm téléobjectif":"200mm telephoto lens"}
APERTURES={"Aucune":"","f/1.4":"f/1.4, very shallow depth of field","f/2.8":"f/2.8, shallow depth of field","f/5.6":"f/5.6, balanced depth of field","f/8":"f/8, broad depth of field","f/11":"f/11, deep focus"}
LIGHTS={"Aucun":"","Lumière naturelle":"natural daylight, soft realistic shadows","Heure dorée":"golden hour sunlight, warm realistic shadows","Studio softbox":"large softbox, soft directional studio lighting","Nuit / illuminations":"night photography, controlled highlights, natural light falloff","Ciel couvert":"overcast daylight, diffuse light","Contre-jour":"natural backlighting, balanced exposure"}
DETAILS={"Aucun":"","Peau et yeux":"natural skin pores, realistic eye reflections, subtle skin texture","Mains":"natural hand anatomy, realistic fingers, relaxed pose","Textures":"fine material textures, realistic surface imperfections"}
DETAIL_NEG={"Aucun":"","Peau et yeux":"waxy skin, plastic skin, artificial eyes, excessive smoothing","Mains":"extra fingers, fused fingers, distorted hands","Textures":"plastic texture, oversharpening"}
def merge_suffix(text,part,old):
    text=(text or "").strip()
    if old and text==old: text=""
    elif old and text.endswith(", "+old): text=text[:-len(old)-2].rstrip()
    return ", ".join(x for x in (text,part) if x)
def studio(prompt,negative,lens,aperture,light,detail,previous=None):
    oldp,oldn=previous or ("","")
    p=", ".join(filter(None,(LENSES[lens],APERTURES[aperture],LIGHTS[light],DETAILS[detail])))
    n=DETAIL_NEG[detail]
    return merge_suffix(prompt,p,oldp),merge_suffix(negative,n,oldn),(p,n)
def target_size(w,h,mode):
    if min(w,h)<8 or w*h>36_000_000: raise ValueError("Image source hors limites.")
    long,short={"4K":(3840,2160),"8K":(7680,4320)}[mode]
    mw,mh=(long,short) if w>=h else (short,long)
    ratio=min(mw/w,mh/h)
    return max(1,round(w*ratio)),max(1,round(h*ratio))
def scale_plan(w,h,mode,native_scale):
    target=target_size(w,h,mode)
    if not 1<native_scale<=4: raise ValueError("Agrandisseur IA 2x à 4x requis.")
    ratio=max(target[0]/w,target[1]/h)
    if ratio<=1:return target,0
    # One native neural pass, capped at 40 MP; excess resolution is interpolated.
    if w*h*native_scale*native_scale>40_000_000:
        raise ValueError("Image source trop grande pour cet agrandisseur : utilisez un modèle 2x ou réduisez la source.")
    return target,native_scale
def self_test():
    p,n,state=studio("a tree","blur","35 mm reportage","f/8","Nuit / illuminations","Textures")
    assert p.startswith("a tree, ") and n.startswith("blur, ")
    assert studio(p,n,"35 mm reportage","f/8","Nuit / illuminations","Textures",state)==(p,n,state)
    q,m,_=studio(p,n,"85 mm portrait","f/2.8","Studio softbox","Peau et yeux",state)
    assert "35mm" not in q and "85mm" in q and "blur" in m
    assert target_size(1920,1080,"8K")== (7680,4320)
    assert target_size(1080,1920,"4K")== (2160,3840)
    assert target_size(1024,1024,"8K")== (4320,4320)
    assert scale_plan(1024,576,"8K",4)==((7680,4320),4)
    try: scale_plan(3840,2160,"8K",4)
    except ValueError: pass
    else: raise AssertionError("Oversize intermediate allowed")
    print("Studio prompt and UHD sizing tests passed")
if __name__=="__main__":self_test()
