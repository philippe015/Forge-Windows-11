"""Forge native extension: French assistant. No network except explicit downloads."""
import importlib.util
from pathlib import Path
import threading
import gradio as gr
from modules import script_callbacks, infotext_utils, shared, call_queue
from PIL import Image
root=Path(__file__).resolve().parent.parent
spec=importlib.util.spec_from_file_location("forge_fr_core",root/"creation_core.py")
core=importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)
MODEL="Helsinki-NLP/opus-mt-fr-en"
REV="25dae73a7f59379147b2da71deeab6462132e7b8"
FILES=["config.json","generation_config.json","model.safetensors","source.spm","target.spm","tokenizer_config.json","vocab.json"]
model_dir=root/"translator"
lock=threading.Lock()
translator=None
def download_model():
    try:
        import sentencepiece
        from huggingface_hub import snapshot_download
        snapshot_download(MODEL,revision=REV,allow_patterns=FILES,local_dir=str(model_dir))
        if not all((model_dir/f).is_file() for f in FILES): raise RuntimeError("Fichiers incomplets")
        return "Modèle local prêt. La traduction ne nécessite plus Internet."
    except Exception as e:
        return "Installation du traducteur : "+str(e)
def translate(text,negative):
    global translator
    try:
        from transformers import MarianMTModel, MarianTokenizer
        import torch
        if not all((model_dir/f).is_file() for f in FILES): raise RuntimeError("Téléchargez d’abord le modèle de traduction.")
        with lock:
            if translator is None:
                tokenizer=MarianTokenizer.from_pretrained(str(model_dir),local_files_only=True)
                model=MarianMTModel.from_pretrained(str(model_dir),local_files_only=True,use_safetensors=True).to("cpu").eval()
                translator=(tokenizer,model)
            tokenizer,model=translator
            def one(t):
                if not t.strip(): return ""
                batch=tokenizer(t,return_tensors="pt",truncation=False)
                if batch["input_ids"].shape[-1]>512: raise ValueError("Description trop longue (512 jetons maximum).")
                with torch.inference_mode(): result=model.generate(**batch,max_new_tokens=512,num_beams=4)
                return tokenizer.decode(result[0],skip_special_tokens=True)
            return one(text),one(negative),"Traduction locale terminée. Vérifiez le résultat avant génération."
    except Exception as e: return gr.update(),gr.update(),str(e)
def prepare(*args):
    try: return core.make_parameters(*args),"Réglages prêts : cliquez sur Envoyer vers Texte vers image."
    except Exception as e: return gr.update(),str(e)
def upscalers():
    return [x.name for x in shared.sd_upscalers if x.name.lower() not in ("none","lanczos","nearest")]
def enlarge(image,name):
    try:
        if image is None: raise ValueError("Sélectionnez une image.")
        if image.width*image.height>20_000_000: raise ValueError("Image source trop grande.")
        target=core.target_size(*image.size)
        scale=max(target[0]/image.width,target[1]/image.height)
        if scale<=1: return image.resize(target,Image.Resampling.LANCZOS),"Image déjà haute définition, redimensionnée."
        if scale>8: raise ValueError("Utilisez une image source plus grande (facteur maximal 8).")
        selected=next((x for x in shared.sd_upscalers if x.name==name and name in upscalers()),None)
        if selected is None: raise ValueError("Choisissez un agrandisseur IA disponible.")
        result=selected.scaler.upscale(image.convert("RGB"),scale,selected.data_path)
        if result.size==image.size: raise RuntimeError("L’agrandisseur n’a pas produit de résultat.")
        result=result.resize(target,Image.Resampling.LANCZOS)
        return result,f"Résultat : {target[0]} × {target[1]} pixels, proportions conservées."
    except Exception as e: return gr.update(),str(e)
def tab():
    with gr.Blocks() as panel:
        gr.Markdown("## Assistant de création FR\nLe modèle actif reste celui sélectionné dans Forge. La traduction fonctionne sur CPU, sans envoyer vos descriptions sur Internet.")
        with gr.Row():
            download=gr.Button("Télécharger le traducteur local (301 Mo environ)")
            state=gr.Textbox(label="État",interactive=False)
        gr.Markdown("Premier téléchargement uniquement : [OPUS-MT, licence Apache 2.0](https://huggingface.co/Helsinki-NLP/opus-mt-fr-en).")
        source=gr.Textbox(label="Description en français",lines=4)
        neg=gr.Textbox(label="Description négative en français",lines=2)
        btn=gr.Button("Traduire localement")
        en=gr.Textbox(label="Description anglaise (modifiable)",lines=4)
        enneg=gr.Textbox(label="Description négative anglaise (modifiable)",lines=2)
        style=gr.Dropdown(list(core.STYLES),value="Photoréalisme",label="Style")
        profile=gr.Dropdown(list(core.PROFILES),value="8 Go / SDXL",label="Profil GPU indicatif")
        expert=gr.Checkbox(label="Mode expert",value=False)
        with gr.Row(visible=False) as expert_row:
            w=gr.Slider(256,1536,768,step=8,label="Largeur")
            h=gr.Slider(256,1536,768,step=8,label="Hauteur")
            steps=gr.Slider(1,80,25,step=1,label="Étapes")
            cfg=gr.Slider(1,20,7,step=.5,label="CFG")
            seed=gr.Number(value=-1,precision=0,label="Graine")
        expert.change(lambda x:gr.update(visible=x),expert,expert_row)
        ready=gr.Button("Préparer les réglages")
        params=gr.Textbox(label="Paramètres Forge",lines=5)
        send=gr.Button("Envoyer vers Texte vers image")
        infotext_utils.register_paste_params_button(infotext_utils.ParamBinding(paste_button=send,tabname="txt2img",source_text_component=params))
        download.click(download_model,outputs=state)
        btn.click(translate,[source,neg],[en,enneg,state])
        ready.click(prepare,[en,enneg,style,profile,expert,w,h,steps,cfg,seed],[params,state])
        gr.Markdown("## Agrandissement jusqu’en 4K\nChoisissez un modèle IA. Forge peut télécharger ses poids lors de la première utilisation. Le résultat conserve les proportions, dans une enveloppe UHD.")
        with gr.Row():
            img=gr.Image(type="pil",label="Image source")
            out=gr.Image(type="pil",label="Image agrandie",interactive=False)
        choices=upscalers()
        up=gr.Dropdown(choices,value=next((x for x in choices if x=="R-ESRGAN 4x+"),choices[0] if choices else None),label="Agrandisseur IA")
        refresh=gr.Button("Actualiser les agrandisseurs")
        refresh.click(lambda:gr.update(choices=upscalers()),outputs=up)
        go=gr.Button("Agrandir jusqu’en 4K")
        msg=gr.Textbox(label="Résultat",interactive=False)
        go.click(call_queue.wrap_queued_call(enlarge),[img,up],[out,msg])
    return [(panel,"Assistant FR","forge_windows_fr")]
script_callbacks.on_ui_tabs(tab)
