"""Test CogAgent-9B inference speed"""
import sys; sys.path.insert(0, "src")
import time, re, torch

# Install mock torchvision before any other import
import _mock_torchvision

from PIL import Image
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers.modeling_outputs import ModelOutput

model_path = "/home/pren/Models/cogagent-9b"
screenshot = "data/benchmarks/screenshots/step_0.png"

print("Loading CogAgent-9B...")
t0 = time.time()
model = AutoModelForCausalLM.from_pretrained(
    model_path,
    torch_dtype=torch.bfloat16,
    device_map="auto",
    trust_remote_code=True,
)
# Monkey-patch for transformers 4.49 compatibility
def _extract_past_from_model_output(self, outputs):
    past_key_values = getattr(outputs, 'past_key_values', None)
    return 'past_key_values', past_key_values
import types
model._extract_past_from_model_output = types.MethodType(
    _extract_past_from_model_output, model
)

tokenizer = AutoTokenizer.from_pretrained(model_path, trust_remote_code=True)
print(f"Loaded in {time.time()-t0:.1f}s")
print(f"GPU memory: {torch.cuda.memory_allocated()/1024**3:.1f}GB allocated")

# CogAgent prompt format (from official docs)
def build_cogagent_prompt(task, history_steps=None, platform="WIN", format_key="action_operation"):
    platform_str = f"(Platform: {platform})\n"
    # action_operation = no verbose Action:, just the grounded operation
    format_map = {
        "action_operation": "(Answer in Action-Operation format.)\n",
        "status_action_operation": "(Answer in Status-Action-Operation format.)\n",
        "status_action_op_sensitive": "(Answer in Status-Action-Op-Sensitive format.)\n",
    }
    format_str = format_map.get(format_key, format_map["action_operation"])

    history_str = "\nHistory steps: "
    if history_steps:
        for i, (op_func, action) in enumerate(history_steps):
            history_str += f"\n{i}. {op_func}\t{action}"
    else:
        history_str += "\nNo history"

    return f"Task: {task}{history_str}\n{platform_str}{format_str}"

def parse_cogagent_response(response):
    """Parse CogAgent output: Action + Grounded Operation"""
    action = ""
    grounded_op = ""
    if "Action:" in response:
        m = re.search(r'Action:\s*(.+?)(?:\n|$)', response)
        if m: action = m.group(1).strip()
    if "Grounded Operation:" in response:
        m = re.search(r'Grounded Operation:\s*(.+?)(?:\n|$)', response)
        if m: grounded_op = m.group(1).strip()
    elif "Operation:" in response:
        m = re.search(r'Operation:\s*(.+?)(?:\n|$)', response)
        if m: grounded_op = m.group(1).strip()
    if "END" in response or "end" in response.lower():
        grounded_op = "END()"
    return action, grounded_op

task = "Search for and launch the SakuraCat application via the Start menu"
image = Image.open(screenshot)

for format_key in ["action_operation", "status_action_operation"]:
    prompt = build_cogagent_prompt(task, format_key=format_key)
    query = f"{prompt}<image>"
    inputs = tokenizer.apply_chat_template(
        [{"role": "user", "image": image, "content": query}],
        add_generation_prompt=True,
        tokenize=True, return_tensors="pt", return_dict=True
    )
    inputs = inputs.to(model.device)

    t_start = time.time()
    with torch.no_grad():
        outputs = model.generate(**inputs, max_new_tokens=256, do_sample=False)
    elapsed = time.time() - t_start

    response = tokenizer.decode(outputs[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
    action, grounded_op = parse_cogagent_response(response)

    print(f"Format: {format_key} | Time: {elapsed:.1f}s")
    print(f"  Output: {response.strip()[:250]}")
    print()
