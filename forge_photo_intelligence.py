"""Native Forge localized repair with reviewed masks, no automatic edits."""
from pathlib import Path
import importlib.util
import hashlib
from contextlib import closing
import gradio as gr
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from modules import script_callbacks, shared, call_queue, processing, devices, sd_models
root=Path(__file__).resolve().parent.parent
spec=importlib.util.spec_from_file_location("philou_photo_intelligence_core",root/"photo_intelligence_core.py")
core=importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)
def normalized(image):
    if image is None:raise ValueError("Importez une photo.")
    if image.width*image.height>12_000_000:raise ValueError("Photo limitée à 12 MP.")
    return image.convert("RGB")
def signature(image):
    return hashlib.sha256(str(image.size).encode()+image.tobytes()).hexdigest()
def detect(image,kind):
    # Optional existing dependencies only. No package installation or network requests.
    scale=min(1.,1280/max(image.size))
    small=image.resize(tuple(max(1,round(v*scale)) for v in image.size))
    arr=np.asarray(small)
    try:
        if kind=="Main":
            import mediapipe as mp
            if not hasattr(mp,"solutions"):raise RuntimeError("API MediaPipe historique absente.")
            with mp.solutions.hands.Hands(static_image_mode=True,max_num_hands=4,min_detection_confidence=.6) as detector:
                result=detector.process(arr)
            found=[]
            for hand in result.multi_hand_landmarks or []:
                xs=[p.x for p in hand.landmark];ys=[p.y for p in hand.landmark]
                found.append((max(0,min(xs)),max(0,min(ys)),min(1,max(xs)),min(1,max(ys))))
            return found
        import cv2
        cascade=cv2.CascadeClassifier(str(Path(cv2.data.haarcascades)/"haarcascade_frontalface_default.xml"))
        if cascade.empty():raise RuntimeError("Cascade OpenCV absente.")
        gray=cv2.cvtColor(arr,cv2.COLOR_RGB2GRAY)
        return [(x/small.width,y/small.height,(x+w)/small.width,(y+h)/small.height) for x,y,w,h in cascade.detectMultiScale(gray,scaleFactor=1.1,minNeighbors=5,minSize=(24,24))]
    except Exception as e:
        raise RuntimeError("Détecteur local indisponible : utilisez la zone manuelle. "+str(e))
def make_preview(image,kind,mode,index,x0,y0,x1,y1):
    try:
        image=normalized(image)
        if mode=="Détection locale":
            boxes=detect(image,kind)
            if not boxes:raise ValueError("Aucune zone détectée. Utilisez les coordonnées manuelles.")
            boxes=sorted(boxes,key=lambda r:(r[1],r[0]))
            n=int(index)-1
            if not 0<=n<len(boxes):raise ValueError(f"{len(boxes)} zone(s) détectée(s). Sélectionnez un numéro valide.")
            rect=core.box(*image.size,*boxes[n],padding=.15)
            note=f"{len(boxes)} zone(s) détectée(s), zone {n+1}."
        else:
            rect=core.box(*image.size,x0/100,y0/100,x1/100,y1/100)
            note="Zone manuelle."
        rect=core.valid_region(*image.size,rect)
        mask=Image.new("L",image.size,0)
        ImageDraw.Draw(mask).rectangle((rect[0],rect[1],rect[2]-1,rect[3]-1),fill=255)
        preview=Image.composite(Image.blend(image,Image.new("RGB",image.size,(255,30,120)),.35),image,mask)
        return preview,{"signature":signature(image),"rect":rect,"kind":kind},note+" Vérifiez la zone rose avant de lancer la retouche."
    except Exception as e:return None,None,str(e)
def repair(image,state,kind,family,strength,description,seed):
    started=False
    try:
        image=normalized(image)
        if not state or state["signature"]!=signature(image) or state["kind"]!=kind:raise ValueError("Prévisualisez de nouveau le masque pour cette photo et ce type de zone.")
        rect=core.valid_region(*image.size,state["rect"])
        model=sd_models.get_closet_checkpoint_match(shared.opts.sd_model_checkpoint)
        if model is None:raise ValueError("Sélectionnez un checkpoint dans Forge.")
        name=model.name.lower()
        if any(s in name for s in ("refiner","turbo","lightning","lcm","flux","sd3","sd 3")):raise ValueError("Utilisez un modèle SDXL ou SD 1.5 standard.")
        known=core.model_profile(name)
        if known and (known=="Realistic Vision")!=(family=="SD 1.5"):raise ValueError("Famille incompatible avec le checkpoint actif.")
        params=core.repair_plan(family,kind,float(strength))
        mask=Image.new("L",image.size,0)
        ImageDraw.Draw(mask).rectangle((rect[0],rect[1],rect[2]-1,rect[3]-1),fill=255)
        positive="natural human face, realistic skin texture, natural eyes, preserve expression" if kind=="Visage" else "natural human hand, plausible finger anatomy, realistic joints and skin texture"
        prompt=", ".join(filter(None,(str(description or "").strip()[:1000],positive,"photorealistic photograph, consistent lighting")))
        negative="distorted anatomy, extra fingers, fused fingers, plastic skin, illustration, CGI"
        shared.state.begin(job="Photo Intelligence")
        started=True
        with closing(processing.StableDiffusionProcessingImg2Img(
            init_images=[image],mask=mask,inpaint_full_res=True,inpaint_full_res_padding=64,
            inpainting_fill=1,inpainting_mask_invert=0,mask_blur=4,
            prompt=prompt,negative_prompt=negative,seed=int(seed),sampler_name="DPM++ 2M",scheduler="Karras",
            batch_size=1,n_iter=1,restore_faces=False,tiling=False,do_not_save_samples=True,do_not_save_grid=True,
            **params)) as p:
            result=processing.process_images(p)
        if shared.state.interrupted or shared.state.stopping_generation or not result.images:raise RuntimeError("Retouche interrompue.")
        corrected=result.images[-1].convert("RGB")
        if corrected.size!=image.size:raise RuntimeError("Taille de sortie inattendue : original conservé.")
        # Explicit composite prevents any pixel changes outside the reviewed rectangle.
        alpha=ImageChops.multiply(mask,mask.filter(ImageFilter.GaussianBlur(4)))
        corrected=Image.composite(corrected,image,alpha)
        return corrected,"Retouche proposée. Comparez au modèle original : la correction peut modifier les traits ou les doigts."
    except Exception as e:
        msg=str(e)
        if "out of memory" in msg.lower():msg="VRAM insuffisante : utilisez un modèle SD 1.5 ou fermez les autres applications."
        return None,msg
    finally:
        if started:
            shared.state.end()
            shared.total_tqdm.clear()
        devices.torch_gc()
def tab():
    with gr.Blocks() as panel:
        gr.Markdown("## Photo Intelligence — by Philou Cyberpunk\nCorrection locale assistée. Le visage est détecté via OpenCV si disponible ; les mains via MediaPipe seulement si déjà installé et compatible. Sinon sélectionnez une zone manuellement. Aucun modèle de détection supplémentaire téléchargé. La photo originale reste intacte.")
        source=gr.Image(type="pil",label="Photo originale")
        kind=gr.Radio(["Visage","Main"],value="Visage",label="Zone à corriger")
        mode=gr.Radio(["Détection locale","Zone manuelle"],value="Détection locale",label="Sélection")
        index=gr.Slider(1,12,value=1,step=1,label="Numéro de zone détectée (haut vers bas)")
        with gr.Row():
            x0=gr.Slider(0,100,value=30,step=1,label="Gauche (%)")
            y0=gr.Slider(0,100,value=20,step=1,label="Haut (%)")
            x1=gr.Slider(0,100,value=65,step=1,label="Droite (%)")
            y1=gr.Slider(0,100,value=65,step=1,label="Bas (%)")
        preview=gr.Image(type="pil",label="Masque proposé",interactive=False)
        state=gr.State(None)
        status=gr.Textbox(label="État",interactive=False)
        check=gr.Button("Prévisualiser la zone")
        check.click(make_preview,[source,kind,mode,index,x0,y0,x1,y1],[preview,state,status])
        def reset():
            return None,None,"Zone modifiée : prévisualisez à nouveau."
        for control in (source,kind,mode,index,x0,y0,x1,y1):
            control.change(reset,outputs=[preview,state,status])
        family=gr.Radio(["SDXL","SD 1.5"],value="SDXL",label="Famille du checkpoint actif")
        strength=gr.Slider(.15,.6,value=.35,step=.05,label="Intensité de retouche")
        desc=gr.Textbox(label="Description complémentaire (anglais conseillé)")
        seed=gr.Number(value=123456,precision=0,label="Graine")
        go=gr.Button("Retoucher la zone validée")
        out=gr.Image(type="pil",label="Résultat à comparer et télécharger",interactive=False)
        go.click(call_queue.wrap_queued_call(repair),[source,state,kind,family,strength,desc,seed],[out,status])
        gr.Markdown("Un seul masque par passage. Détection imparfaite, pas de garantie de correction anatomique ni de conservation de l'identité. Le résultat conserve les pixels hors du masque. Pour les mains, le mode manuel reste disponible même sans MediaPipe.")
    return [(panel,"Photo Intelligence","philou_photo_intelligence")]
script_callbacks.on_ui_tabs(tab)
