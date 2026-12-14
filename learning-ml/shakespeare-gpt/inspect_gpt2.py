"""
Inspect GPT-2 model architecture and weights
"""

import torch
from transformers import GPT2LMHeadModel, GPT2Config
import config
import utils

print("=" * 80)
print("GPT-2 MODEL INSPECTION")
print("=" * 80)

# Load model
device = "cpu"
model = utils.load_pretrained_gpt2(model_name="gpt2", device=device)

print(f"\n{'OVERALL ARCHITECTURE':^80}")
print("-" * 80)
print(f"Model type: GPT-2")
print(f"Total parameters: {sum(p.numel() for p in model.parameters()):,}")
print(f"Trainable parameters: {sum(p.numel() for p in model.parameters() if p.requires_grad):,}")

print(f"\n{'EMBEDDINGS':^80}")
print("-" * 80)
# Token embedding
wte = model.transformer.wte
print(f"Token embedding (wte):")
print(f"  Shape: {wte.weight.shape}")
print(f"  Vocab size: {wte.weight.shape[0]}")
print(f"  Embedding dimension: {wte.weight.shape[1]}")
print(f"  Parameters: {wte.weight.numel():,}")

# Positional embedding
wpe = model.transformer.wpe
print(f"\nPositional embedding (wpe):")
print(f"  Shape: {wpe.weight.shape}")
print(f"  Max context length: {wpe.weight.shape[0]}")
print(f"  Embedding dimension: {wpe.weight.shape[1]}")
print(f"  Parameters: {wpe.weight.numel():,}")

print(f"\n{'TRANSFORMER BLOCKS':^80}")
print("-" * 80)

n_layers = len(model.transformer.h)
print(f"Number of layers: {n_layers}\n")

for i, block in enumerate(model.transformer.h):
    print(f"Layer {i}:")
    print("-" * 40)

    # Attention weights
    attn = block.attn
    print(f"  Attention (c_attn):")
    print(f"    Input -> [Q,K,V]: {attn.c_attn.weight.shape}")
    print(f"    c_attn.weight shape: {attn.c_attn.weight.shape}  (768 x 2304)")
    print(f"    c_attn.bias shape: {attn.c_attn.bias.shape}  (2304,)")
    print(f"    Parameters: {attn.c_attn.weight.numel() + attn.c_attn.bias.numel():,}")

    print(f"  Attention output projection (c_proj):")
    print(f"    Shape: {attn.c_proj.weight.shape}")
    print(f"    Parameters: {attn.c_proj.weight.numel() + attn.c_proj.bias.numel():,}")

    # Layer norm
    ln1 = block.ln_1
    print(f"  Layer norm 1 (before attention):")
    print(f"    Weight (gamma): {ln1.weight.shape}")
    print(f"    Bias (beta): {ln1.bias.shape}")

    # MLP / FFN
    mlp = block.mlp
    print(f"  FFN - Feed Forward Network:")
    print(f"    Expand (c_fc): {mlp.c_fc.weight.shape}  (768 x 3072)")
    print(f"      Parameters: {mlp.c_fc.weight.numel() + mlp.c_fc.bias.numel():,}")
    print(f"    Compress (c_proj): {mlp.c_proj.weight.shape}  (3072 x 768)")
    print(f"      Parameters: {mlp.c_proj.weight.numel() + mlp.c_proj.bias.numel():,}")
    print(f"    Activation: GELU")

    # Layer norm 2
    ln2 = block.ln_2
    print(f"  Layer norm 2 (before FFN):")
    print(f"    Weight (gamma): {ln2.weight.shape}")
    print(f"    Bias (beta): {ln2.bias.shape}")

    total_layer_params = (
        attn.c_attn.weight.numel() + attn.c_attn.bias.numel() +
        attn.c_proj.weight.numel() + attn.c_proj.bias.numel() +
        ln1.weight.numel() + ln1.bias.numel() +
        mlp.c_fc.weight.numel() + mlp.c_fc.bias.numel() +
        mlp.c_proj.weight.numel() + mlp.c_proj.bias.numel() +
        ln2.weight.numel() + ln2.bias.numel()
    )
    print(f"  Total parameters in layer: {total_layer_params:,}\n")

print(f"{'FINAL LAYER NORM':^80}")
print("-" * 80)
ln_f = model.transformer.ln_f
print(f"Final layer norm (ln_f):")
print(f"  Weight (gamma): {ln_f.weight.shape}")
print(f"  Bias (beta): {ln_f.bias.shape}")

print(f"\n{'LM HEAD':^80}")
print("-" * 80)
lm_head = model.lm_head
print(f"Language model head:")
print(f"  Weight: {lm_head.weight.shape}  (50257 x 768)")
print(f"  Parameters: {lm_head.weight.numel():,}")
print(f"  Note: Weights are SHARED with token embedding (wte)")

print(f"\n{'SUMMARY':^80}")
print("-" * 80)
print(f"Architecture: Decoder-only transformer")
print(f"Layers: {n_layers}")
print(f"Attention heads: 12 (each head = 64 dimensions)")
print(f"FFN expansion: 768 → 3072 → 768 (4x)")
print(f"Activation: GELU")
print(f"Positional encoding: Absolute (learned)")
print(f"Max context length: {wpe.weight.shape[0]} tokens")
print(f"Vocabulary: {wte.weight.shape[0]} tokens (BPE)")

print("\n" + "=" * 80)
