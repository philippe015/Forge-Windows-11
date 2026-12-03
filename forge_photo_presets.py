"""Native Forge txt2img controls. No network calls or model changes."""
from pathlib import Path
import importlib.util
import gradio as gr
from modules import scripts, shared
import threading
CUSTOM_FILE=Path(__file__).resolve().parent.parent/'custom_presets.json'
CUSTOM_LOCK=threading.Lock()
spec=importlib.util.spec_from_file_location("forge_photo_core",Path(__file__).resolve().parent.parent/"photo_presets_core.py")
core=importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)
studio_spec=importlib.util.spec_from_file_location('forge_studio_core',Path(__file__).resolve().parent.parent/'studio_core.py')
studio_core=importlib.util.module_from_spec(studio_spec)
studio_spec.loader.exec_module(studio_core)
IDS={
    "txt2img_prompt":"prompt","txt2img_neg_prompt":"negative",
    "txt2img_width":"width","txt2img_height":"height",
    "txt2img_steps":"steps","txt2img_cfg_scale":"cfg",
    "txt2img_sampling":"sampler","txt2img_scheduler":"scheduler",
    "txt2img_batch_count":"batch_count","txt2img_batch_size":"batch_size",
    "txt2img_hr-checkbox":"hires","txt2img_hr_scale":"scale",
    "txt2img_denoising_strength":"denoise","txt2img_hires_steps":"hires_steps",
    "txt2img_hr_upscaler":"upscaler",
}
KEYS=list(IDS.values())
OPTIONAL_IDS={"txt2img_hr_resize_x":"hr_x","txt2img_hr_resize_y":"hr_y","txt2img_hr_cfg":"hr_cfg","hr_sampler":"hr_sampler","hr_scheduler":"hr_scheduler"}
def resolve_model(model):
    detected=""
    if model=="Automatique":
        try:
            import torch
            memory=int(torch.cuda.get_device_properties(torch.cuda.current_device()).total_memory/1048576) if torch.cuda.is_available() else None
        except Exception: memory=None
        model,detected=core.detect_family(shared.opts.sd_model_checkpoint,memory)
    return model,detected
def calculate(name,model,high,quality,fmt,enrich,prompt="",negative=""):
    model,detected=resolve_model(model)
    if high and model=="SDXL - VRAM limitée":
        raise ValueError("VRAM limitée : utilisez le Studio photo pour agrandir séparément.")
    values=core.settings(name,model,prompt,negative,high,quality,fmt,enrich,detected)
    return values,core.describe(name,model,values,quality,high,detected)
def choices(component):
    return [x[1] if isinstance(x,(tuple,list)) else x for x in getattr(component,"choices",[])]
class Script(scripts.Script):
    section=None
    def __init__(self):
        self.components={}
        self.controls=None
        self.bound=False
    def title(self): return "Presets photo FR"
    def show(self,is_img2img):
        if is_img2img: return False
        self.components={}
        self.controls=None
        self.bound=False
        return scripts.AlwaysVisible
    def after_component(self,component,**kwargs):
        if getattr(self,"is_img2img",False): return
        key=IDS.get(getattr(component,"elem_id",None)) or OPTIONAL_IDS.get(getattr(component,"elem_id",None))
        if key:
            self.components[key]=component
            self.try_bind()
    def ui(self,is_img2img):
        if is_img2img:return []
        with gr.Accordion("Presets photo réaliste",open=True):
            gr.Markdown("Choisissez un preset et appliquez-le. Votre description reste en place. SDXL Base officiel, RealVisXL, Juggernaut XL et Realistic Vision disposent de profils distincts en mode Automatique. Le modèle actif ne change pas.")
            preset=gr.Dropdown(list(core.PRESETS),value="Général",label="Preset photo")
            family=gr.Dropdown(["Automatique","SDXL","SDXL - VRAM limitée","SD 1.5"],value="Automatique",label="Famille du modèle actif")
            with gr.Row():
                quality=gr.Radio(list(core.QUALITY),value="Équilibré",label="Qualité / vitesse")
                fmt=gr.Dropdown(list(core.FORMATS),value="Selon le preset",label="Format de photo")
            enrich=gr.Checkbox(value=True,label="Enrichir les prompts (décocher pour appliquer uniquement les réglages)")
            hires=gr.Checkbox(value=False,label="Amélioration haute résolution 1,5× (facultative)")
            with gr.Row():
                preview=gr.Button("Prévisualiser les réglages",interactive=False)
                apply=gr.Button("Appliquer le preset photo",interactive=False)
                undo=gr.Button("Annuler le dernier preset",interactive=False)
            undo_state=gr.State(None)
            status=gr.Textbox(value="Connexion aux réglages Forge…",label="État du preset",lines=4,interactive=False)
            with gr.Accordion("Studio photo — objectif et lumière",open=False):
                lens=gr.Dropdown(list(studio_core.LENSES),value="Aucun",label="Objectif")
                aperture=gr.Dropdown(list(studio_core.APERTURES),value="Aucune",label="Ouverture")
                light=gr.Dropdown(list(studio_core.LIGHTS),value="Aucun",label="Éclairage")
                detail=gr.Dropdown(list(studio_core.DETAILS),value="Aucun",label="Détails à privilégier")
                studio_button=gr.Button("Appliquer les réglages photographiques",interactive=False)
                studio_state=gr.State(("", ""))
                gr.Markdown("Ces choix enrichissent la description ; ils simulent une intention photographique, pas une vraie optique.")
            with gr.Accordion("Mes presets personnalisés",open=False):
                name=gr.Textbox(label="Nom du nouveau preset")
                save=gr.Button("Sauvegarder les réglages actuels",interactive=False)
                try: names=list(core.read_custom(CUSTOM_FILE))
                except Exception: names=[]
                personal=gr.Dropdown(names,label="Mes presets")
                load=gr.Button("Charger mon preset",interactive=False)
                gr.Markdown("Les réglages sont stockés localement. Les descriptions, images et graines ne sont pas enregistrées.")
            for component in (preset,family,hires,status,name,personal,lens,aperture,light,detail,quality,fmt,enrich):
                component.do_not_save_to_config=True
        self.controls=(preset,family,hires,apply,status,name,save,personal,load,lens,aperture,light,detail,studio_button,studio_state,quality,fmt,enrich,preview,undo,undo_state)
        self.try_bind()
        return []
    def try_bind(self):
        if self.bound or self.controls is None or not all(k in self.components for k in KEYS): return
        preset,family,hires,button,status,namebox,save,personal,load,lens,aperture,light,detail,studio_button,studio_state,quality,fmt,enrich,preview,undo,undo_state=self.controls
        components=self.components.copy()
        # All optional Hires controls are captured when present; reset stale custom sizes.
        keys=KEYS+[k for k in OPTIONAL_IDS.values() if k in components]
        outputs=[components[k] for k in keys]
        def apply_settings(name,model,high,quality,fmt,enrich,*current):
            try:
                old=dict(zip(keys,current))
                values,message=calculate(name,model,high,quality,fmt,enrich,old["prompt"],old["negative"])
                if values["sampler"] not in choices(components["sampler"]) or values["scheduler"] not in choices(components["scheduler"]):
                    raise ValueError("Échantillonneur ou planificateur indisponible.")
                if high:
                    available=choices(components["upscaler"])
                    up=next((x for x in ("R-ESRGAN 4x+","4x-UltraSharp") if x in available),None)
                    if not up:raise ValueError("Aucun agrandisseur compatible.")
                    values.update(upscaler=up,hr_x=0,hr_y=0,hr_cfg=values["cfg"],hr_sampler="Use same sampler",hr_scheduler="Use same scheduler")
                result=[gr.update(value=values[k]) if k in values else gr.update() for k in keys]
                return result+[message,old]
            except Exception as exc:
                return [gr.update() for _ in keys]+[str(exc),gr.update()]
        def preview_settings(name,model,high,quality,fmt,enrich):
            try:return calculate(name,model,high,quality,fmt,enrich)[1]
            except Exception as exc:return str(exc)
        def undo_settings(previous):
            if not previous:return [gr.update() for _ in keys]+["Aucun preset à annuler.",None]
            return [gr.update(value=previous[k]) for k in keys]+["Réglages précédents restaurés.",None]
        controls=[preset,family,hires,quality,fmt,enrich]
        preview.click(preview_settings,inputs=controls,outputs=status,show_progress=False)
        button.click(apply_settings,inputs=controls+outputs,outputs=outputs+[status,undo_state],show_progress=False)
        undo.click(undo_settings,inputs=undo_state,outputs=outputs+[status,undo_state],show_progress=False)
        preview.interactive=True
        undo.interactive=True
        def save_current(name,*values):
            try:
                with CUSTOM_LOCK: data=core.save_custom(CUSTOM_FILE,name,dict(zip(core.CUSTOM_KEYS,values)))
                return gr.update(choices=list(data),value=name.strip()),"Preset personnel enregistré."
            except Exception as exc: return gr.update(),str(exc)
        def load_current(name):
            try:
                with CUSTOM_LOCK: values=core.read_custom(CUSTOM_FILE)[name]
                for key in ("sampler","scheduler","upscaler"):
                    if values[key] not in choices(components[key]): raise ValueError("Choix indisponible : "+key)
                return [gr.update(value=values[k]) if k in values else gr.update() for k in KEYS]+["Preset personnel chargé. Descriptions conservées."]
            except Exception as exc: return [gr.update() for _ in KEYS]+[str(exc)]
        save.click(save_current,inputs=[namebox]+[components[k] for k in core.CUSTOM_KEYS],outputs=[personal,status],show_progress=False)
        load.click(load_current,inputs=[personal],outputs=[components[k] for k in KEYS]+[status],show_progress=False)
        def apply_studio(prompt,negative,lens,aperture,light,detail,previous):
            try:
                p,n,state=studio_core.studio(prompt,negative,lens,aperture,light,detail,previous)
                return p,n,state,"Studio photo appliqué ; sujet conservé."
            except Exception as exc:return gr.update(),gr.update(),previous,str(exc)
        studio_button.click(apply_studio,[components["prompt"],components["negative"],lens,aperture,light,detail,studio_state],[components["prompt"],components["negative"],studio_state,status],show_progress=False)
        studio_button.interactive=True
        save.interactive=True
        load.interactive=True
        button.interactive=True
        status.value="Prêt. Sélectionnez un preset, puis cliquez sur Appliquer."
        self.bound=True
