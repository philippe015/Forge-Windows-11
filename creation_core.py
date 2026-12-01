"""Pure functions for the French creation assistant."""
STYLES = {
    "Naturel": "",
    "Photoréalisme": "photorealistic, realistic lighting, fine natural detail",
    "Cinéma": "cinematic composition, dramatic lighting, film still",
    "Science-fiction": "science fiction, futuristic environment, cinematic atmosphere",
    "Portrait": "portrait photography, natural skin texture, soft studio light",
    "Paysage": "wide landscape, atmospheric perspective, natural light",
}
PROFILES = {"6 Go / SD 1.5": (512, 20), "8 Go / SDXL": (768, 25), "12 Go / SDXL": (1024, 28), "16–24 Go / SDXL": (1024, 30)}
def make_parameters(prompt, negative, style, profile, expert=False, width=768, height=768, steps=25, cfg=7, seed=-1):
    if not prompt.strip():
        raise ValueError("Ajoutez une description.")
    size, count = PROFILES[profile]
    if not expert:
        width, height, steps, cfg, seed = size, size, count, 6 if style == 'Photoréalisme' else 7, -1
    width,height,steps,seed=map(int,(width,height,steps,seed))
    if not (256 <= width <= 1536 and 256 <= height <= 1536 and width%8==height%8==0 and 1<=steps<=80 and 1<=float(cfg)<=20 and -1<=seed<=4294967295):
        raise ValueError("Réglages hors limites.")
    styled = ", ".join(filter(None, (prompt.strip(), STYLES[style])))
    if style == 'Photoréalisme' and not negative.strip():
        negative = 'cartoon, illustration, CGI, plastic skin, blurry, distorted anatomy, oversaturated, watermark'
    return f"{styled}\nNegative prompt: {negative.strip()}\nSteps: {steps}, CFG scale: {float(cfg):g}, Seed: {seed}, Size: {width}x{height}, Batch size: 1"
def target_size(width,height):
    if min(width,height)<=0: raise ValueError("Dimensions invalides")
    maxw,maxh=(3840,2160) if width>=height else (2160,3840)
    ratio=min(maxw/width,maxh/height)
    return max(1,round(width*ratio)),max(1,round(height*ratio))
def self_test():
    assert target_size(1024,576)==(3840,2160)
    assert target_size(512,512)==(2160,2160)
    assert target_size(576,1024)==(2160,3840)
    s=make_parameters("a forest","blur","Paysage","8 Go / SDXL")
    assert "768x768" in s and "wide landscape" in s and "Negative prompt: blur" in s
    assert "1024x512" in make_parameters("test","","Naturel","8 Go / SDXL",True,1024,512,30,6,42)
    photo=make_parameters('a forest','','Photoréalisme','8 Go / SDXL')
    assert 'CFG scale: 6' in photo and 'cartoon' in photo
    print("Creation assistant tests passed")
if __name__=="__main__": self_test()
