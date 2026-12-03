"""Intelligence+ : assistant structuré et catalogue borné, sans réseau."""
from pathlib import Path
import math
import os
import heapq
import stat
import tempfile
LIGHT={"Naturelle":"natural daylight, realistic shadows","Studio":"soft studio lighting, controlled highlights","Heure dorée":"golden hour sunlight, balanced exposure","Nuit":"natural low light, controlled highlights","Ciel couvert":"diffuse overcast light"}
SHOT={"Automatique":"","Plan large":"wide shot, natural perspective","Plan moyen":"medium shot","Portrait":"close-up portrait, natural facial details","Macro":"macro photography, fine texture"}
MOOD={"Documentaire":"documentary photography, authentic detail","Cinéma":"cinematic composition, restrained color grading","Éditorial":"editorial photography, accurate materials","Naturel":"unretouched photograph, natural colors"}
EXTS={".png",".jpg",".jpeg",".webp"}
def brief(subject,light,shot,mood,detail):
    subject=str(subject or "").strip()
    if not subject or len(subject)>2000:raise ValueError("Description requise (2 000 caractères maximum).")
    # Prevent Forge infotext field injection: a single-line prompt is required.
    subject=" ".join(subject.split())
    if "Negative prompt:" in subject or "Steps:" in subject:raise ValueError("Saisissez uniquement le sujet, sans paramètres Forge.")
    detail=" ".join(str(detail or "").split())
    if len(detail)>500 or "Negative prompt:" in detail or "Steps:" in detail:raise ValueError("Détails invalides.")
    return ", ".join(dict.fromkeys(filter(None,(subject,SHOT[shot],LIGHT[light],MOOD[mood],detail))))
def infotext(values,seed):
    if not math.isfinite(float(seed)) or int(seed)!=seed or not -1<=seed<=4294967295:raise ValueError("Graine invalide.")
    for key in ("prompt","negative"):
        if "\n" in values[key] or "\r" in values[key] or "Negative prompt:" in values[key] or "Steps:" in values[key]:raise ValueError("Prompt invalide pour le transfert.")
    return (f"{values['prompt']}\nNegative prompt: {values['negative']}\n"
            f"Steps: {values['steps']}, Sampler: {values['sampler']}, Schedule type: {values['scheduler']}, CFG scale: {values['cfg']:g}, Seed: {int(seed)}, Size: {values['width']}x{values['height']}, Batch size: 1")
def is_link(path):
    try:
        s=path.lstat()
        return stat.S_ISLNK(s.st_mode) or bool(getattr(s,"st_file_attributes",0)&0x400)
    except OSError:return True
def scan(roots,query="",limit=100,cap=20000):
    """Newest files among a bounded scan. Never traverse junctions/symlinks."""
    limit=max(1,min(200,int(limit)))
    query=str(query or "").casefold().strip()[:200]
    heap=[];seen=set();count=0;truncated=False
    for root in roots:
        root=Path(root)
        if not root.is_dir() or is_link(root):continue
        for parent,dirs,files in os.walk(root,followlinks=False):
            dirs[:]=[d for d in dirs if not is_link(Path(parent,d))]
            for name in files:
                count+=1
                if count>cap:truncated=True;break
                p=Path(parent,name)
                if p.suffix.lower() not in EXTS or query not in name.casefold() or is_link(p):continue
                try:
                    s=p.stat()
                    if not stat.S_ISREG(s.st_mode) or s.st_size>100*1024**2:continue
                    canonical=str(p.resolve())
                    if canonical in seen:continue
                    seen.add(canonical)
                    entry=(s.st_mtime_ns,canonical,s.st_size)
                    if len(heap)<limit:heapq.heappush(heap,entry)
                    elif entry>heap[0]:heapq.heapreplace(heap,entry)
                except OSError:continue
            if truncated:break
        if truncated:break
    return sorted(heap,reverse=True),truncated
def approved_path(path,roots):
    p=Path(path)
    if p.suffix.lower() not in EXTS or not p.is_file():raise ValueError("Image introuvable.")
    resolved=p.resolve()
    for root in roots:
        root=Path(root)
        if is_link(root):continue
        try:rel=resolved.relative_to(root.resolve())
        except ValueError:continue
        current=root
        ok=True
        for part in rel.parts:
            current=current/part
            if is_link(current):ok=False;break
        if ok and not is_link(p) and p.stat().st_size<=100*1024**2:return resolved
    raise ValueError("Image hors des dossiers autorisés.")
def self_test():
    assert brief("un arbre\nrouge","Naturelle","Automatique","Naturel","").startswith("un arbre rouge, ")
    try:brief("x\nSteps: 30","Naturelle","Automatique","Naturel","")
    except ValueError:pass
    else:raise AssertionError("Parameter injection accepted")
    v=dict(prompt="a tree",negative="blur",steps=30,sampler="DPM++ 2M",scheduler="Karras",cfg=5.5,width=768,height=768)
    assert "Schedule type: Karras" in infotext(v,42)
    with tempfile.TemporaryDirectory() as d:
        r=Path(d)/"outputs";r.mkdir()
        (r/"first.png").write_bytes(b"a")
        (r/"second.jpg").write_bytes(b"b")
        (r/"ignored.txt").write_text("x")
        rows,truncated=scan([r,r],"first")
        assert len(rows)==1 and not truncated
        assert approved_path(rows[0][1],[r])== (r/"first.png").resolve()
        outside=Path(d)/"private.png";outside.write_bytes(b"x")
        try:approved_path(outside,[r])
        except ValueError:pass
        else:raise AssertionError("Outside path accepted")
        assert scan([r],cap=1)[1]
    print("Intelligence+ brief, infotext and bounded gallery tests passed")
if __name__=="__main__":self_test()
