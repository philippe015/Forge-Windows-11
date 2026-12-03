"""Native Forge performance tab: explicit real-image benchmark, local-only."""
import importlib.util
from pathlib import Path
import json
import time
from contextlib import closing
import gradio as gr
import torch
from modules import script_callbacks, shared, call_queue, devices, processing, sd_models
root=Path(__file__).resolve().parent.parent
spec=importlib.util.spec_from_file_location("philou_benchmark_core",root/"benchmark_core.py")
core=importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)
def telemetry():
    if not torch.cuda.is_available():return "CUDA indisponible : vérifiez le pilote NVIDIA et PyTorch."
    try:
        index=torch.cuda.current_device()
        free,total=torch.cuda.mem_get_info(index)
        return f"{torch.cuda.get_device_name(index)} | VRAM libre {free//1048576} / {total//1048576} Mio | PyTorch {torch.__version__} | CUDA {torch.version.cuda}"
    except Exception as e:return str(e)
def benchmark(family,quality,repeat):
    started=False
    try:
        if not torch.cuda.is_available():raise ValueError("CUDA indisponible.")
        model=sd_models.get_closet_checkpoint_match(shared.opts.sd_model_checkpoint)
        if model is None:raise ValueError("Sélectionnez un checkpoint installé dans Forge.")
        name=model.name.lower()
        if any(s in name for s in ("flux","sd3","sd 3","turbo","lightning","lcm","refiner")):raise ValueError("Benchmark réservé aux modèles SDXL Base et SD 1.5 standards.")
        if repeat not in (1,3):raise ValueError("Nombre de mesures invalide.")
        index=torch.cuda.current_device()
        free,total=torch.cuda.mem_get_info(index)
        params=core.plan(family,quality,free//1048576)
        times=[]
        shared.state.begin(job="Benchmark Philou")
        started=True
        for i in range(repeat):
            if shared.state.interrupted or shared.state.stopping_generation:raise RuntimeError("Benchmark interrompu.")
            torch.cuda.synchronize(index)
            t=time.perf_counter()
            with closing(processing.StableDiffusionProcessingTxt2Img(
                prompt="RAW photograph of a red apple on a wooden table, natural window light, realistic texture",
                negative_prompt="illustration, cartoon, CGI, watermark", seed=123456,
                sampler_name="DPM++ 2M",scheduler="Karras",batch_size=1,n_iter=1,
                enable_hr=False,restore_faces=False,tiling=False,do_not_save_samples=True,do_not_save_grid=True,
                **params)) as p:
                result=processing.process_images(p)
            torch.cuda.synchronize(index)
            if shared.state.interrupted or shared.state.stopping_generation or not result.images:raise RuntimeError("Génération incomplète.")
            times.append(time.perf_counter()-t)
            del result
        data=core.summarize(times)
        data.update(model=model.title,gpu=torch.cuda.get_device_name(index),torch=str(torch.__version__),cuda=str(torch.version.cuda),free_vram_before_mib=free//1048576,total_vram_mib=total//1048576,profile=quality,seed=123456,sampler="DPM++ 2M",scheduler="Karras",**params)
        return json.dumps(data,ensure_ascii=False,indent=2),"Mesures terminées. Premier passage : chargement éventuel du modèle inclus. Comparez uniquement des configurations identiques."
    except Exception as e:
        msg=str(e)
        if "out of memory" in msg.lower() or isinstance(e,torch.cuda.OutOfMemoryError):msg="Mémoire GPU insuffisante. Fermez les autres applications, utilisez Rapide ou un modèle SD 1.5. Aucun changement automatique."
        return "",msg
    finally:
        if started:
            shared.state.end()
            shared.total_tqdm.clear()
        devices.torch_gc()
def tab():
    with gr.Blocks() as panel:
        gr.Markdown("## Performance & Stability — by Philou Cyberpunk\nMesures réelles sur le modèle actif. Aucun changement de checkpoint ni de configuration. Le benchmark génère une scène fixe sans sauvegarder les images via les options natives. Utilisez un modèle standard SDXL Base ou SD 1.5. Les extensions tierces peuvent modifier le résultat.")
        info=gr.Textbox(label="GPU / VRAM disponible",interactive=False)
        refresh=gr.Button("Actualiser les mesures")
        refresh.click(telemetry,outputs=info)
        family=gr.Radio(["SDXL","SD 1.5"],value="SDXL",label="Famille réelle du modèle actif")
        quality=gr.Radio(["Rapide","Équilibré"],value="Rapide",label="Profil")
        repeat=gr.Radio([1,3],value=1,label="Nombre de générations")
        go=gr.Button("Lancer le benchmark réel")
        report=gr.Textbox(label="Rapport JSON à copier",lines=14,interactive=False)
        status=gr.Textbox(label="État",interactive=False)
        go.click(call_queue.wrap_queued_call(benchmark),[family,quality,repeat],[report,status])
        gr.Markdown("La VRAM libre est une mesure instantanée, pas une garantie. Aucun test de température, overclocking ni modification de précision GPU. Pour comparer, conservez le modèle, le profil et les autres réglages.")
    return [(panel,"Performance FR","philou_performance_fr")]
script_callbacks.on_ui_tabs(tab)
