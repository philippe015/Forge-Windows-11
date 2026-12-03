"""Creative Studio PRO — native Forge integration, no extra runtime dependencies."""
import importlib.util
from pathlib import Path
import gradio as gr
from PIL import Image
from modules import script_callbacks, shared, call_queue, devices
from modules_forge.shared import controlnet_dir
root=Path(__file__).resolve().parent.parent
spec=importlib.util.spec_from_file_location("philou_creative_core",root/"creative_studio_core.py")
core=importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)
def model_root(kind):
    if kind=="LoRA":return Path(shared.cmd_opts.lora_dir)
    if kind=="ControlNet":return Path(controlnet_dir)
    raise ValueError("Type inconnu.")
def inventory(kind):
    rows=core.inventory(model_root(kind))
    if kind=="LoRA":
        rows=[(n,s) for n,s in rows if Path(n).suffix.lower() in (".safetensors",".pt",".ckpt")]
    counts={}
    for n,_ in rows:counts[Path(n).stem]=counts.get(Path(n).stem,0)+1
    choices=[n for n,_ in rows if counts[Path(n).stem]==1]
    report="\n".join(f"{n}  |  {s/1048576:.1f} Mio"+(" | nom en double" if counts[Path(n).stem]>1 else "") for n,s in rows)
    return gr.update(choices=choices,value=None),report or "Aucun modèle local trouvé."
def import_file(path,kind):
    try:
        if not path:raise ValueError("Choisissez un fichier local.")
        name,size=core.import_model(path,model_root(kind))
        choice,report=inventory(kind)
        return choice,report,f"{name} importé ({size/1048576:.1f} Mio). Actualisez la liste native LoRA ou ControlNet de Forge. Provenance et compatibilité restent à vérifier."
    except Exception as e:return gr.update(),gr.update(),str(e)
def make_tag(name,weight):
    try:
        if not name:raise ValueError("Sélectionnez un LoRA.")
        rows=core.inventory(model_root("LoRA"))
        stem=Path(name).stem
        if name not in [n for n,s in rows] or sum(Path(n).stem==stem for n,s in rows)!=1:raise ValueError("Modèle absent ou nom ambigu.")
        return core.tag(stem,float(weight))
    except Exception as e:return "Erreur : "+str(e)
def make_guide(kind,family):
    try:
        roots=[model_root("ControlNet")]
        extra=shared.opts.data.get("control_net_models_path")
        if extra and Path(extra).is_dir():roots.append(Path(extra))
        names=[n for r in roots for n,s in core.inventory(r)]
        data=core.guide(kind,family,names)
        candidates="\n".join(data["candidates"][:30]) or "Aucun candidat identifié par son nom."
        return f"1. Texte vers image ou Image vers image > ControlNet Integrated.\n2. Ouvrir Unit 0, charger votre image de référence et activer Enable.\n3. Choisir le type {data['type']} et un préprocesseur approprié, puis vérifier son aperçu.\n4. Sélectionner un modèle ControlNet conçu pour {family} (la famille ne peut pas être certifiée par le nom).\n5. Poids {data['weight']:.2f}, début {data['start']:.2f}, fin {data['end']:.2f}. Pixel Perfect conseillé si disponible.\n6. Générer dans Forge et ajuster le poids.\n\nCandidats locaux (filtrage indicatif) :\n{candidates}"
    except Exception as e:return str(e)
def upscalers():
    return [x for x in shared.sd_upscalers if getattr(x,"scale",0) in (2,3,4) and x.name.lower() not in ("none","lanczos","nearest")]
def tiled(image,name,mode,tile,pad,progress=gr.Progress()):
    started=False
    try:
        if image is None:raise ValueError("Importez une image.")
        image=image.convert("RGB")
        model=next((x for x in upscalers() if x.name==name),None)
        if model is None:raise ValueError("Agrandisseur IA indisponible.")
        scale=int(model.scale)
        target,source,tiles=core.tile_plan(*image.size,mode,scale,int(tile),int(pad))
        if not tiles:return image.resize(target,Image.Resampling.LANCZOS),"Image déjà assez grande : redimensionnement simple."
        original=image.size
        if source!=image.size:image=image.resize(source,Image.Resampling.LANCZOS)
        canvas=Image.new("RGB",(source[0]*scale,source[1]*scale))
        shared.state.begin(job="Creative Studio PRO")
        started=True
        for i,(inner,outer) in enumerate(tiles):
            if shared.state.interrupted or shared.state.stopping_generation:raise RuntimeError("Agrandissement interrompu.")
            progress(i/len(tiles),desc=f"Tuile {i+1}/{len(tiles)}")
            patch=image.crop(outer)
            result=model.scaler.do_upscale(patch,model.data_path)
            if result is None or result.size!=(patch.width*scale,patch.height*scale):raise RuntimeError("Le modèle ne fournit pas son facteur natif annoncé.")
            crop=tuple((inner[j]-outer[j%2])*scale for j in range(4))
            canvas.paste(result.convert("RGB").crop(crop),(inner[0]*scale,inner[1]*scale))
            del patch,result
        native=canvas.size
        out=canvas.resize(target,Image.Resampling.LANCZOS) if native!=target else canvas
        progress(1.,desc="Terminé")
        note=f"{len(tiles)} tuiles | IA native {native[0]} × {native[1]} | sortie {target[0]} × {target[1]}."
        if original!=source:note+=" Source réduite pour plafonner la mémoire CPU."
        if native!=target:note+=" Ajustement Lanczos final."
        return out,note+" Le recouvrement réduit les raccords sans garantir leur absence."
    except Exception as e:
        msg=str(e)
        if "out of memory" in msg.lower():msg="Mémoire insuffisante : utilisez des tuiles de 128 ou 256 px, ou une source plus petite."
        return None,msg
    finally:
        if started:shared.state.end()
        devices.torch_gc()
def tab():
    with gr.Blocks() as panel:
        gr.Markdown("## Creative Studio PRO — by Philou Cyberpunk\nBibliothèque locale, assistant ControlNet natif et agrandissement par tuiles. Aucun téléchargement automatique de checkpoints tiers.")
        with gr.Accordion("Bibliothèque LoRA / ControlNet",open=True):
            kind=gr.Radio(["LoRA","ControlNet"],value="LoRA",label="Bibliothèque")
            choice=gr.Dropdown([],label="Modèle local (noms uniques)")
            refresh=gr.Button("Actualiser la bibliothèque")
            report=gr.Textbox(label="Inventaire local",lines=6,interactive=False)
            status=gr.Textbox(label="État",interactive=False)
            kind.change(inventory,kind,[choice,report])
            refresh.click(inventory,kind,[choice,report])
            file=gr.File(label="Importer un modèle de confiance (.safetensors)",file_types=[".safetensors"],type="filepath")
            add=gr.Button("Importer sans écraser")
            add.click(call_queue.wrap_queued_call(import_file),[file,kind],[choice,report,status])
            weight=gr.Slider(0,1.5,value=.7,step=.05,label="Poids LoRA")
            get_tag=gr.Button("Préparer le tag LoRA")
            token=gr.Textbox(label="Tag à copier dans le prompt natif",interactive=False)
            def selected_tag(k,n,w):
                return make_tag(n,w) if k=="LoRA" else "Choisissez la bibliothèque LoRA."
            get_tag.click(selected_tag,[kind,choice,weight],token)
            gr.Markdown("Import safetensors : contrôle structurel, pas de certification de provenance ni de compatibilité. Actualiser ensuite les menus natifs. Les anciens formats sont listés mais non importés par cet outil.")
        with gr.Accordion("Assistant ControlNet",open=True):
            control=gr.Dropdown(list(core.CONTROL),value="Contours / Canny",label="Objectif")
            family=gr.Radio(["SDXL","SD 1.5"],value="SDXL",label="Famille du checkpoint")
            advice=gr.Textbox(label="Réglages conseillés et candidats",lines=12,interactive=False)
            gr.Button("Préparer le guide ControlNet").click(make_guide,[control,family],advice)
            gr.Markdown("L'assistant ne modifie pas les paramètres natifs et n'active pas ControlNet à votre place. Utilisez un modèle compatible avec le checkpoint.")
        with gr.Accordion("Ultra HD / IA par tuiles",open=True):
            source=gr.Image(type="pil",label="Image source")
            choices=[x.name for x in upscalers()]
            model=gr.Dropdown(choices,value=next((x for x in choices if x=="R-ESRGAN 4x+"),choices[0] if choices else None),label="Agrandisseur IA")
            mode=gr.Radio(["4K","8K"],value="4K",label="Enveloppe UHD")
            tile=gr.Radio([128,256,384,512],value=256,label="Taille de tuile (pixels source)")
            overlap=gr.Slider(8,64,value=24,step=8,label="Marge de contexte (pixels)")
            result=gr.Image(type="pil",label="Résultat",interactive=False)
            detail=gr.Textbox(label="Rapport",interactive=False)
            gr.Button("Agrandir par tuiles").click(call_queue.wrap_queued_call(tiled),[source,model,mode,tile,overlap],[result,detail])
            gr.Markdown("Tuiles avec marge de contexte et recadrage des bordures. Taille intermédiaire limitée à 40 MP ; 8K peut nécessiter un ajustement Lanczos. Les poids de l'agrandisseur natif peuvent être téléchargés au premier usage. L'original est conservé.")
    return [(panel,"Creative Studio PRO","philou_creative_studio")]
script_callbacks.on_ui_tabs(tab)
