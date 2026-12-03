"""Photo Intelligence: deterministic profiles and safe mask geometry."""
import math
PROFILES={
    "SDXL Base 1.0": (32,5.5,"DPM++ 2M","Karras"),
    "RealVisXL": (30,4.8,"DPM++ 2M","Karras"),
    "Juggernaut XL": (32,5.0,"DPM++ 2M","Karras"),
    "Realistic Vision": (28,6.5,"DPM++ 2M","Karras"),
}
def profile(name,quality,portrait=False):
    steps,cfg,sampler,scheduler=PROFILES[name]
    if quality=="Rapide":steps=max(20,steps-8)
    elif quality=="Détails":steps=min(40,steps+6)
    elif quality!="Équilibré":raise ValueError("Qualité inconnue")
    if portrait and name in ("RealVisXL","SDXL Base 1.0"):cfg-=.3
    return steps,round(cfg,1),sampler,scheduler
def model_profile(checkpoint):
    name=str(checkpoint or "").lower().replace("_"," ").replace("-"," ")
    if any(x in name for x in ("refiner","turbo","lightning","lcm","flux","sd3","sd 3")):return None
    if "realvisxl" in name:return "RealVisXL"
    if "juggernaut" in name:return "Juggernaut XL"
    if "realistic vision" in name or "realisticvision" in name:return "Realistic Vision"
    if "sd xl base 1.0" in name or "sdxl base 1.0" in name:return "SDXL Base 1.0"
    return None
def box(width,height,x0,y0,x1,y1,padding=0):
    if not 1<=width or not 1<=height or width*height>12_000_000:raise ValueError("Image limitée à 12 MP.")
    if not all(math.isfinite(v) for v in (x0,y0,x1,y1,padding)):raise ValueError("Coordonnées invalides.")
    if not (0<=x0<x1<=1 and 0<=y0<y1<=1 and 0<=padding<=.4):raise ValueError("Zone invalide.")
    dx=(x1-x0)*padding;dy=(y1-y0)*padding
    return (max(0,math.floor((x0-dx)*width)),max(0,math.floor((y0-dy)*height)),min(width,math.ceil((x1+dx)*width)),min(height,math.ceil((y1+dy)*height)))
def valid_region(width,height,rect):
    x0,y0,x1,y1=rect
    if not 0<=x0<x1<=width or not 0<=y0<y1<=height:raise ValueError("Masque hors image.")
    if min(x1-x0,y1-y0)<12:raise ValueError("Zone trop petite.")
    if (x1-x0)*(y1-y0)>.55*width*height:raise ValueError("Zone trop grande : sélectionnez seulement le défaut.")
    return rect
def repair_plan(family,kind,strength):
    if family not in ("SDXL","SD 1.5") or kind not in ("Visage","Main"):raise ValueError("Choix invalide.")
    if not math.isfinite(strength) or not .15<=strength<=.6:raise ValueError("Débruitage invalide.")
    return dict(width=768 if family=="SDXL" else 512,height=768 if family=="SDXL" else 512,steps=28 if family=="SDXL" else 24,cfg_scale=5.0 if family=="SDXL" else 6.0,denoising_strength=strength)
def self_test():
    assert model_profile("sd_xl_base_1.0.safetensors [31e35c80fc]")=="SDXL Base 1.0"
    assert model_profile("Juggernaut-XL-v9")== "Juggernaut XL"
    assert model_profile("SDXL turbo") is None
    assert profile("RealVisXL","Équilibré",True)[1]==4.5
    assert profile("SDXL Base 1.0","Détails")[0]==38
    assert box(100,100,.1,.2,.4,.5)==(10,20,40,50)
    assert valid_region(100,100,box(100,100,.2,.2,.5,.5))==(20,20,50,50)
    assert repair_plan("SDXL","Main",.35)["width"]==768
    for rect in [(0,0,100,100),(0,0,2,2)]:
        try:valid_region(100,100,rect)
        except ValueError:pass
        else:raise AssertionError("Unsafe region accepted")
    print("Photo Intelligence profiles and mask geometry passed")
if __name__=="__main__":self_test()
