"""Test SeeClick inference speed — grounding-only model"""
import sys; sys.path.insert(0, "src")
import os, time, re, torch
from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig

os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"

model_path = "/home/pren/Models/seeclick"
screenshot = "data/benchmarks/screenshots/step_0.png"

print("Loading SeeClick...")
t0 = time.time()
tokenizer = AutoTokenizer.from_pretrained(
    model_path, trust_remote_code=True
)
model = AutoModelForCausalLM.from_pretrained(
    model_path,
    device_map="auto",
    trust_remote_code=True,
    bf16=True
).eval()
print(f"Loaded in {time.time()-t0:.1f}s")
print(f"GPU memory: {torch.cuda.memory_allocated()/1024**3:.1f}GB allocated")

for mode, prompt_template in [
    ("point", 'In this UI screenshot, what is the position of the element corresponding to the command "{}" (with point)?'),
    ("bbox", 'In this UI screenshot, what is the position of the element corresponding to the command "{}" (with bbox)?'),
]:
    for task in [
        "Search for SakuraCat application in the Start menu",
        "Open Firefox browser",
    ]:
        prompt = prompt_template.format(task)

        # SeeClick uses Qwen-VL-Chat's specific query format
        query = tokenizer.from_list_format([
            {'image': screenshot},
            {'text': prompt},
        ])

        t_start = time.time()
        with torch.no_grad():
            response, _ = model.chat(tokenizer, query=query, history=None)
        elapsed = time.time() - t_start

        # Parse coordinates from response
        coord_match = re.findall(r'[\d.]+', response)
        coords = [float(c) for c in coord_match]

        print(f"\n{'='*50}")
        print(f"Mode: {mode} | Task: {task}")
        print(f"Inference: {elapsed:.2f}s")
        print(f"Output: {response}")
        if coords:
            if len(coords) == 2:
                print(f"Point: ({coords[0]:.3f}, {coords[1]:.3f})")
            elif len(coords) == 4:
                print(f"BBox: [{coords[0]:.3f}, {coords[1]:.3f}, {coords[2]:.3f}, {coords[3]:.3f}]")
