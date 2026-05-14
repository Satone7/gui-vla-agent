"""Test ShowUI-2B inference speed and action quality"""
import sys; sys.path.insert(0, "src")
import time, ast, torch
from PIL import Image
from transformers import Qwen2VLForConditionalGeneration, AutoProcessor

model_path = "/home/pren/Models/showui-2b"

print("Loading ShowUI-2B...")
t0 = time.time()
model = Qwen2VLForConditionalGeneration.from_pretrained(
    model_path,
    torch_dtype=torch.bfloat16,
    device_map="auto",
    attn_implementation="sdpa",
)
processor = AutoProcessor.from_pretrained(model_path)
print(f"Loaded in {time.time()-t0:.1f}s")
print(f"GPU memory: {torch.cuda.memory_allocated()/1024**3:.1f}GB allocated")

def extract_vision(messages):
    """Replacement for qwen_vl_utils.process_vision_info (no torchvision dep)"""
    images, videos = [], []
    for msg in messages:
        if isinstance(msg.get("content"), list):
            for item in msg["content"]:
                if item.get("type") == "image":
                    images.append(item["image"])
                elif item.get("type") == "video":
                    videos.append(item["video"])
    return images, videos

# ── Desktop action space (adapted for Windows desktop tasks) ──
ACTION_SPACE = """
1. `CLICK`: Click on an element, value is not applicable and the position [x,y] is required.
2. `DOUBLE_CLICK`: Double click on an element, value is not applicable and the position [x,y] is required.
3. `RIGHT_CLICK`: Right click on an element, value is not applicable and the position [x,y] is required.
4. `INPUT`: Type a string into an element, value is a string to type and the position [x,y] is required.
5. `HOTKEY`: Press a key combination, value is the keys (e.g. 'ctrl+c'), and the position is not applicable.
6. `PRESS`: Press a single key, value is the key name, and the position is not applicable.
7. `SCROLL`: Scroll the screen at a position, value is the direction (up/down) and the position [x,y] is required.
8. `WAIT`: Wait for some seconds, value is the seconds, and the position is not applicable.
9. `DRAG`: Drag from one position to another, value is not applicable and position [[x1,y1], [x2,y2]] is required.
10. `ANSWER`: Task complete, value is the answer and the position is not applicable.
"""

SYSTEM_PROMPT = f"""You are an assistant trained to navigate the Windows desktop screen.
Given a task instruction, a screen observation, and an action history sequence,
output the next action and wait for the next observation.
Here is the action space:
{ACTION_SPACE}
"""

FORMAT = """
Format the action as a dictionary with the following keys:
{{'action': 'ACTION_TYPE', 'value': 'element', 'position': [x,y]}}

If value or position is not applicable, set it as `None`.
Position represents the relative coordinates on the screenshot, scaled to a range of 0-1.
Output ONLY the action dictionary, no other text.
"""

screenshot = "data/benchmarks/screenshots/step_0.png"

for task_idx, task in enumerate([
    "Search for and launch the SakuraCat application via the Start menu",
    "Click on the Firefox icon on the taskbar to open it",
]):
    messages = [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": SYSTEM_PROMPT + FORMAT},
                {"type": "text", "text": f'Task: {task}'},
                {"type": "image", "image": Image.open(screenshot)},
            ],
        }
    ]

    text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    image_inputs, video_inputs = extract_vision(messages)
    processor_kwargs = {"text": [text], "images": image_inputs,
                         "padding": True, "return_tensors": "pt"}
    if video_inputs:
        processor_kwargs["videos"] = video_inputs
    inputs = processor(**processor_kwargs)
    inputs = inputs.to(model.device)

    t_start = time.time()
    with torch.no_grad():
        generated_ids = model.generate(**inputs, max_new_tokens=128)
    elapsed = time.time() - t_start

    trimmed = [out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)]
    output = processor.batch_decode(trimmed, skip_special_tokens=True,
                                     clean_up_tokenization_spaces=False)[0]

    print(f"\n{'='*50}")
    print(f"Task: {task}")
    print(f"Inference: {elapsed:.2f}s")
    print(f"Output: {output}")
    try:
        parsed = ast.literal_eval(output.replace("'", '"'))
        print(f"Parsed: {parsed}")
    except:
        print("(parse failed)")
