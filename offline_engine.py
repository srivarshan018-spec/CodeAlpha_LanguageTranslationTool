
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
from langdetect import detect, DetectorFactory

MODEL_NAME = "facebook/nllb-200-distilled-600M"

DetectorFactory.seed = 0

tokenizer = None
model = None

torch.set_num_threads(2)


def load_model():
    global tokenizer, model

    if model is None:
        tokenizer = AutoTokenizer.from_pretrained(
            MODEL_NAME,
            local_files_only=True
        )

        model = AutoModelForSeq2SeqLM.from_pretrained(
            MODEL_NAME,
            local_files_only=True,
            low_cpu_mem_usage=True
        )

        model.eval()


def translate_offline(text, source, target):

    load_model()

    tokenizer.src_lang = source

    tokens = tokenizer.encode(
        text,
        add_special_tokens=False
    )

    translated_parts = []

    for start in range(0, len(tokens), 200):

        chunk = tokenizer.decode(
            tokens[start:start + 200],
            skip_special_tokens=True
        )

        inputs = tokenizer(
            chunk,
            return_tensors="pt"
        )

        with torch.inference_mode():

            output = model.generate(
                **inputs,
                forced_bos_token_id=(
                    tokenizer.convert_tokens_to_ids(target)
                ),
                max_new_tokens=512,
                num_beams=1
            )

        translated_parts.append(
            tokenizer.batch_decode(
                output,
                skip_special_tokens=True
            )[0]
        )

    return " ".join(translated_parts)


if __name__ == "__main__":

    print("Loading offline translation engine...")

    result = translate_offline(
        "Artificial intelligence is changing the world.",
        "eng_Latn",
        "tam_Taml"
    )

    print("Tamil Translation:", result)
