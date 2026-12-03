"""Pure benchmark plan: known SDXL/SD1.5 families only, no automatic changes."""
from statistics import median
import math
def plan(family,quality,free_mib):
    if family not in ("SDXL","SD 1.5"):raise ValueError("Choisissez la famille réelle du checkpoint.")
    if quality not in ("Rapide","Équilibré"):raise ValueError("Profil inconnu.")
    if free_mib is None or free_mib<1024:raise ValueError("VRAM libre insuffisante ou non mesurée : fermez les autres applications puis réessayez.")
    if family=="SDXL":
        size=768 if quality=="Rapide" or free_mib<4096 else 896
        return dict(width=size,height=size,steps=20 if quality=="Rapide" else 28,cfg_scale=5.5)
    size=512 if quality=="Rapide" or free_mib<4096 else 640
    return dict(width=size,height=size,steps=20 if quality=="Rapide" else 28,cfg_scale=6.5)
def summarize(times):
    if not times or any(not math.isfinite(t) or t<=0 for t in times):raise ValueError("Mesures invalides.")
    return {"runs":len(times),"median_seconds":round(median(times),2),"seconds": [round(t,2) for t in times]}
def self_test():
    assert plan("SDXL","Rapide",2048)["width"]==768
    assert plan("SDXL","Équilibré",8192)["width"]==896
    assert plan("SD 1.5","Rapide",2048)["width"]==512
    assert summarize([3,5,4])["median_seconds"]==4
    try:plan("SDXL","Rapide",512)
    except ValueError:pass
    else:raise AssertionError("Low VRAM allowed")
    print("Benchmark plan and metrics passed")
if __name__=="__main__":self_test()
