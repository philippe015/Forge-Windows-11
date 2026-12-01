"""Optional native Forge studio tab, with local image tools."""
from pathlib import Path
import importlib.util
import gradio as gr
from PIL import Image, ImageOps
import numpy as np
from modules import script_callbacks, infotext_utils, shared, call_queue, images, devices
spec=importlib.util.spec_from_file_location("forge_studio_core",Path(__file__).resolve().parent.parent/"studio_core.py")
core=importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)
def models():
    return [x.name for x in shared.sd_upscalers if 1 < getattr(x,"scale",1) <= 4 and x.name.lower() not in ("none","lanczos","nearest")]
def open_image(path):
    if not path:return None,"",gr.update(interactive=False),"Choisissez une photo."
    try:
        with Image.open(path) as image:
            if image.width*image.height>36_000_000: raise ValueError("Image supérieure à 36 mégapixels.")
            info,_=images.read_info_from_image(image)
            info=info or ""
            valid=bool(info and "Steps:" in info and "Size:" in info and len(info)<100000)
            preview=ImageOps.exif_transpose(image).convert("RGB")
        return preview,info if valid else "",gr.update(interactive=valid),"Paramètres Forge trouvés." if valid else "Aucun paramètre Forge exploitable."
    except Exception as e:return None,"",gr.update(interactive=False),str(e)
def restore(image,method,strength):
    try:
        if image is None:raise ValueError("Importez une photo.")
        if image.width*image.height>12_000_000:raise ValueError("Retouche visage limitée à 12 MP.")
        restorer=next((x for x in shared.face_restorers if x.name()==method),None)
        if restorer is None:raise ValueError("Restaurateur indisponible.")
        original=image.convert("RGB")
        data=np.array(original)
        result=restorer.restore(data.copy(),w=.7) if method.lower()=="codeformer" else restorer.restore(data.copy())
        if result is None or result.shape!=data.shape:raise RuntimeError("Résultat de restauration invalide.")
        restored=Image.fromarray(np.uint8(np.clip(result,0,255)))
        return Image.blend(original,restored,float(strength)),"Retouche appliquée. Comparez avec l’original ; le visage peut changer."
    except Exception as e:return gr.update(),str(e)
    finally:devices.torch_gc()
def enlarge(image,name,mode):
    try:
        if image is None:raise ValueError("Importez une photo.")
        selected=next((x for x in shared.sd_upscalers if x.name==name and name in models()),None)
        if selected is None:raise ValueError("Choisissez un agrandisseur IA disponible.")
        image=image.convert("RGB")
        target,scale=core.scale_plan(*image.size,mode,selected.scale)
        if not scale:return image.resize(target,Image.Resampling.LANCZOS),"Image déjà assez grande ; redimensionnement simple."
        # Native single pass; unlike upscale(), do_upscale does not silently resize a failed result.
        result=selected.scaler.do_upscale(image,selected.data_path)
        if result is None or result.width<=image.width or result.height<=image.height:raise RuntimeError("Le modèle IA n’a pas agrandi l’image.")
        if result.width*result.height>45_000_000:raise RuntimeError("Résultat intermédiaire trop grand.")
        native=result.size
        result=result.resize(target,Image.Resampling.LANCZOS)
        msg=f"Résultat : {target[0]} × {target[1]}. Passage IA : {native[0]} × {native[1]}."
        if target[0]>native[0] or target[1]>native[1]:msg+=" Complément de résolution par interpolation Lanczos."
        return result,msg
    except Exception as e:return gr.update(),str(e)
    finally:devices.torch_gc()
def tab():
    with gr.Blocks() as panel:
        gr.Markdown("## Studio photo FR — retouche locale\nImportez une image, restaurez légèrement les visages ou envoyez-la vers Inpaint pour corriger une zone. Aucun fichier n'est envoyé sur Internet ; les modèles peuvent télécharger leurs poids au premier usage.")
        file=gr.File(label="Photo originale (PNG, JPEG, WebP)",file_types=["image"],type="filepath")
        source=gr.Image(type="pil",label="Photo source",interactive=False)
        info=gr.Textbox(label="Paramètres Forge trouvés",lines=5,interactive=False)
        send=gr.Button("Réutiliser les paramètres dans Texte vers image",interactive=False)
        status=gr.Textbox(label="État",interactive=False)
        file.change(open_image,inputs=file,outputs=[source,info,send,status])
        infotext_utils.register_paste_params_button(infotext_utils.ParamBinding(paste_button=send,tabname="txt2img",source_text_component=info))
        with gr.Row():
            paint=gr.Button("Corriger une zone : mains, yeux, visage (Inpaint)")
            img2=gr.Button("Retoucher toute la photo (Image vers image)")
        infotext_utils.register_paste_params_button(infotext_utils.ParamBinding(paste_button=paint,tabname="inpaint",source_image_component=source))
        infotext_utils.register_paste_params_button(infotext_utils.ParamBinding(paste_button=img2,tabname="img2img",source_image_component=source))
        gr.Markdown("Dans Inpaint, peignez uniquement la zone à corriger. Utilisez un débruitage modéré (0,35–0,5), zone masquée uniquement et une description anatomique simple. Ne modifiez pas les régions correctes.")
        gr.Markdown("### Visages — restauration facultative")
        names=[x.name() for x in shared.face_restorers]
        method=gr.Dropdown(names,value=next((x for x in names if x.lower()=="codeformer"),names[0] if names else None),label="Restaurateur disponible")
        strength=gr.Slider(0,1,.25,step=.05,label="Intensité de mélange (0 = original)")
        face=gr.Button("Améliorer les visages")
        restored=gr.Image(type="pil",label="Résultat visage",interactive=False)
        face.click(call_queue.wrap_queued_call(restore),[source,method,strength],[restored,status])
        gr.Markdown("### Haute définition 4K / 8K\nUn passage IA puis un redimensionnement éventuel. La taille est une enveloppe UHD, proportions conservées. 8K peut demander beaucoup de RAM ; une image carrée n’atteint pas 7680 × 4320.")
        mode=gr.Radio(["4K","8K"],value="4K",label="Définition")
        choices=models()
        up=gr.Dropdown(choices,value=next((x for x in choices if x=="R-ESRGAN 4x+"),choices[0] if choices else None),label="Agrandisseur IA")
        use=gr.Radio(["Original","Visage retouché"],value="Original",label="Source à agrandir")
        go=gr.Button("Agrandir")
        out=gr.Image(type="pil",label="Photo haute définition",interactive=False)
        def run(a,b,which,name,mode):
            return enlarge(a if which=="Original" else b,name,mode)
        go.click(call_queue.wrap_queued_call(run),[source,restored,use,up,mode],[out,status])
    return [(panel,"Studio photo FR","forge_studio_fr")]
script_callbacks.on_ui_tabs(tab)
