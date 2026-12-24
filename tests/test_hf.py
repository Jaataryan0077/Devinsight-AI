from transformers import AutoTokenizer, AutoModelForCausalLM
import torch


print("=================================")
print("TESTING HUGGING FACE MODEL")
print("=================================")


model_name = "Qwen/Qwen2.5-3B-Instruct"


print("Loading tokenizer...")

tokenizer = AutoTokenizer.from_pretrained(
    model_name
)


print("Loading model...")

model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype="auto",
    device_map="auto"
)


print("Model loaded successfully.")


# ==========================================
# TEST REQUIREMENT
# ==========================================

messages = [
    {
        "role": "system",
        "content": (
            "You are an expert software requirements analyst. "
            "Analyze requirements critically and give precise answers."
        )
    },
    {
        "role": "user",
        "content": """
Analyze this software requirement:

"The system should respond quickly to user requests."

Answer these questions:

1. Is the requirement ambiguous?
2. Is it testable?
3. What information is missing?
4. How can the requirement be improved?

Give a concise answer.
"""
    }
]


print("Sending prompt...")


text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True
)


model_inputs = tokenizer(
    [text],
    return_tensors="pt"
).to(model.device)


generated_ids = model.generate(
    **model_inputs,
    max_new_tokens=200
)


generated_ids = [
    output_ids[len(input_ids):]
    for input_ids, output_ids
    in zip(
        model_inputs.input_ids,
        generated_ids
    )
]


response = tokenizer.batch_decode(
    generated_ids,
    skip_special_tokens=True
)[0]


print("=================================")
print("MODEL RESPONSE")
print("=================================")

print(response)


print("=================================")
print("TEST COMPLETED")
print("=================================")