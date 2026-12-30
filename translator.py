import torch
import os
import time

from transformers import AutoTokenizer
from transformers import AutoModelForSeq2SeqLM
from safetensors import safe_open
from indic_processor import IndicProcessor

MODEL_PATH = "./GSB_IndicTrans2_Final_V2"

device = "cuda" if torch.cuda.is_available() else "cpu"

print("Using device:", device)
print("Loading model...")
load_start = time.perf_counter()

tokenizer = AutoTokenizer.from_pretrained(
    MODEL_PATH,
    trust_remote_code=True
)

model = AutoModelForSeq2SeqLM.from_pretrained(
    MODEL_PATH,
    trust_remote_code=True,
    low_cpu_mem_usage=False,
    device_map=None,
    torch_dtype=torch.float32
)

# Fix decoder embedding issue

if model.model.decoder.embed_tokens.weight.is_meta:

    weight_path = os.path.join(
        MODEL_PATH, "model.safetensors"
    )

    with safe_open(
        weight_path,
        framework="pt",
        device="cpu"
    ) as f:

        decoder_weight = f.get_tensor(
            "model.decoder.embed_tokens.weight"
        )

    model.model.decoder.embed_tokens.weight = (
        torch.nn.Parameter(decoder_weight)
    )

    model.lm_head.weight = (
        model.model.decoder.embed_tokens.weight
    )

    print("Decoder weights restored!")

# Check for remaining meta parameters

meta_params = [
    name for name, param in model.named_parameters()
    if param.is_meta
]

if meta_params:
    raise RuntimeError(f"Meta parameters: {meta_params}")

# Activate model

model = model.to(device)
model.eval()

model.config.use_cache = False
model.generation_config.use_cache = False

ip = IndicProcessor(inference=True)

print("Model loaded successfully!")
if device == "cuda":
    torch.cuda.synchronize()

load_time = time.perf_counter() - load_start

print(f"Model loading time: {load_time:.2f} seconds")

if device == "cuda":

    print("GPU:", torch.cuda.get_device_name(0))

    total = torch.cuda.get_device_properties(0).total_memory
    used = torch.cuda.memory_allocated(0)

    print(f"Total GPU memory: {total / 1024**3:.2f} GB")
    print(f"Allocated GPU memory: {used / 1024**3:.2f} GB")

def translate(text):

    batch = ip.preprocess_batch(
        [text],
        src_lang="eng_Latn",
        tgt_lang="gom_Deva"
    )

    inputs = tokenizer(
        batch,
        return_tensors="pt",
        padding=True,
        truncation=True
    ).to(device)

    with torch.no_grad():

        outputs = model.generate(
            **inputs,
            num_beams=3,
            max_new_tokens=64,
            repetition_penalty=1.2,
            no_repeat_ngram_size=2,
            use_cache=False
        )

    decoded = tokenizer.batch_decode(
        outputs,
        skip_special_tokens=True
    )

    return ip.postprocess_batch(
        decoded,
        lang="gom_Deva"
    )[0]



if __name__=="__main__":
                while True:

                    text = input("\nEnglish: ").strip()

                    if text.lower() == "exit":
                        break

                    if not text:
                        continue

                    if device == "cuda":
                        torch.cuda.synchronize()

                    start = time.perf_counter()

                    result = translate(text)

                    if device == "cuda":
                        torch.cuda.synchronize()

                    end = time.perf_counter()

                    print("GSB Konkani:", result)

                    print(f"Translation time: {end - start:.4f} seconds")

                    if device == "cuda":

                        memory = torch.cuda.memory_allocated(0)

                        print(f"GPU memory: {memory / 1024**3:.2f} GB")