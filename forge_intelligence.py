"""Local cockpit, structured creation and read-only generation gallery."""
from pathlib import Path
import importlib.util
from datetime import datetime
import gradio as gr
from PIL import Image,ImageOps
from modules import shared,script_callbacks,infotext_utils,images,call_queue
root=Path(__file__).resolve().parent.parent
def load(name,file):
    spec=importlib.util.spec_from_file_location(name,root/file)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
core=load("philou_intelligence_core","intelligence_core.py")
presets=load("philou_intelligence_presets","photo_presets_core.py")
def cockpit():
    try:
        import torch
        if torch.cuda.is_available():
            i=torch.cuda.current_device()
            free,total=torch.cuda.mem_get_info(i)
            gpu=f"{torch.cuda.get_device_name(i)} | VRAM libre {free//1048576} / {total//1048576} Mio"
        else:gpu="CUDA indisponible."
        return f"FORGE // INTELLIGENCE+ v0.14.0\nCheckpoint : {shared.opts.sd_model_checkpoint or 'Non sélectionné'}\n{gpu}\nPyTorch : {torch.__version__} | CUDA : {torch.version.cuda}\nMesure : {datetime.now().strftime('%H:%M:%S')}\nAucune télémétrie distante."
    except Exception as e:return "Diagnostic : "+str(e)
def prepare(subject,light,shot,mood,detail,preset,family,quality,fmt,seed):
    try:
        prompt=core.brief(subject,light,shot,mood,detail)
        detected=""
        if family=="Automatique":
            import torch
            memory=int(torch.cuda.get_device_properties(torch.cuda.current_device()).total_memory/1048576) if torch.cuda.is_available() else None
            family,detected=presets.detect_family(shared.opts.sd_model_checkpoint,memory)
        values=presets.settings(preset,family,prompt,"",False,quality,fmt,True,detected)
        return core.infotext(values,seed),presets.describe(preset,family,values,quality,False,detected)
    except Exception as e:return "",str(e)
def roots():
    # Only folders configured by Forge for generated samples and grids, not source images.
    opts=shared.opts
    names=("outdir_samples","outdir_txt2img_samples","outdir_img2img_samples","outdir_extras_samples","outdir_grids","outdir_txt2img_grids","outdir_img2img_grids")
    paths=[]
    for n in names:
        val=getattr(opts,n,None)
        if val:
            p=Path(val).absolute()
            if p not in paths:paths.append(p)
    return paths
def list_gallery(query,limit):
    try:
        rows,truncated=core.scan(roots(),query,limit)
        # Store only bounded canonical paths in session state, never accept an arbitrary path field.
        choices=[];thumbs=[];paths=[]
        for stamp,path,size in rows:
            try:
                p=core.approved_path(path,roots())
                with Image.open(p) as im:
                    if im.width*im.height>40_000_000:continue
                    thumbnail=ImageOps.exif_transpose(im).convert("RGB")
                    thumbnail.thumbnail((320,320))
                label=f"{datetime.fromtimestamp(stamp/1e9):%Y-%m-%d %H:%M} | {p.name} | {len(paths)+1}"
                thumbs.append((thumbnail,label));choices.append((label,str(len(paths))));paths.append(str(p))
            except Exception:continue
        status=f"{len(paths)} image(s). Historique lu depuis les fichiers existants, sans journal supplémentaire."
        if truncated:status+=" Parcours limité à 20 000 fichiers ; résultats partiels."
        return thumbs,gr.update(choices=choices,value=None),paths,None,"",gr.update(interactive=False),status
    except Exception as e:return [],gr.update(choices=[],value=None),[],None,"",gr.update(interactive=False),str(e)
def select(choice,paths):
    try:
        if choice is None:raise ValueError("Sélectionnez une image.")
        i=int(choice)
        if not 0<=i<len(paths):raise ValueError("Sélection invalide.")
        p=core.approved_path(paths[i],roots())
        with Image.open(p) as im:
            if im.width*im.height>40_000_000:raise ValueError("Image trop grande.")
            info,_=images.read_info_from_image(im)
            preview=ImageOps.exif_transpose(im).convert("RGB")
            preview.thumbnail((1600,1600))
        info=info or ""
        valid=len(info)<=100000 and "Steps:" in info and "Size:" in info
        # The transfer is explicit, never automatically runs generation.
        return preview,info if valid else "",gr.update(interactive=valid),f"{p.name} | "+("Métadonnées Forge disponibles." if valid else "Pas de paramètres Forge exploitables.")
    except Exception as e:return None,"",gr.update(interactive=False),str(e)
def tab():
    with gr.Blocks() as panel:
        gr.Markdown("## CYBERPUNK INTELLIGENCE+ — by Philou Cyberpunk\nCockpit local • Assistant de composition • Galerie")
        state=gr.Textbox(label="Cockpit / état réel",lines=6,interactive=False)
        gr.Button("Actualiser le cockpit").click(cockpit,outputs=state)
        with gr.Accordion("Assistant de création intelligent",open=True):
            gr.Markdown("Assistant à règles photographiques, sans LLM ni API. Décrivez le sujet en anglais pour les checkpoints SDXL ; l'Assistant FR existant permet une traduction locale facultative.")
            subject=gr.Textbox(label="Sujet (anglais conseillé)",lines=3)
            detail=gr.Textbox(label="Détails libres (anglais)")
            light=gr.Dropdown(list(core.LIGHT),value="Naturelle",label="Éclairage")
            shot=gr.Dropdown(list(core.SHOT),value="Automatique",label="Cadrage")
            mood=gr.Dropdown(list(core.MOOD),value="Documentaire",label="Ambiance")
            preset=gr.Dropdown(list(presets.PRESETS),value="Général",label="Scène")
            family=gr.Dropdown(["Automatique","SDXL","SDXL - VRAM limitée","SD 1.5"],value="Automatique",label="Famille du checkpoint")
            quality=gr.Radio(list(presets.QUALITY),value="Équilibré",label="Qualité")
            fmt=gr.Dropdown(list(presets.FORMATS),value="Selon le preset",label="Format")
            seed=gr.Number(value=-1,precision=0,label="Graine (-1 = aléatoire)")
            params=gr.Textbox(label="Prompt et réglages Forge à vérifier",lines=6)
            report=gr.Textbox(label="Réglages proposés",interactive=False)
            gr.Button("Composer et optimiser").click(prepare,[subject,light,shot,mood,detail,preset,family,quality,fmt,seed],[params,report])
            send=gr.Button("Envoyer vers Texte vers image")
            infotext_utils.register_paste_params_button(infotext_utils.ParamBinding(paste_button=send,tabname="txt2img",source_text_component=params))
            gr.Markdown("Le checkpoint actif reste inchangé. Vérifiez le prompt et les réglages avant Générer.")
        with gr.Accordion("Galerie et historique local",open=False):
            gr.Markdown("Lecture des images générées déjà présentes dans les dossiers de sortie Forge. Aucun fichier supprimé, déplacé ou modifié. Ne pas activer un partage public de l'interface si les images sont privées.")
            query=gr.Textbox(label="Filtrer par nom de fichier")
            limit=gr.Radio([20,50,100],value=20,label="Nombre maximal de miniatures")
            refresh=gr.Button("Actualiser les images récentes")
            gallery=gr.Gallery(label="Créations récentes",columns=4,rows=3,height=440,object_fit="contain",allow_preview=True)
            selected=gr.Dropdown([],label="Choisir une création")
            paths=gr.State([])
            preview=gr.Image(type="pil",label="Aperçu (1600 px max)",interactive=False)
            meta=gr.Textbox(label="Paramètres d'origine",lines=7,interactive=False)
            reuse=gr.Button("Réutiliser les réglages dans Texte vers image",interactive=False)
            status=gr.Textbox(label="État galerie",interactive=False)
            refresh.click(list_gallery,[query,limit],[gallery,selected,paths,preview,meta,reuse,status])
            selected.change(select,[selected,paths],[preview,meta,reuse,status])
            infotext_utils.register_paste_params_button(infotext_utils.ParamBinding(paste_button=reuse,tabname="txt2img",source_text_component=meta))
    return [(panel,"Intelligence+","philou_intelligence_plus")]
script_callbacks.on_ui_tabs(tab)
