"""
Utility functions for Shakespeare fine-tuning project
"""

import os
import torch
import numpy as np
import requests
from pathlib import Path
import tiktoken

# ============================================================================
# DATA UTILITIES
# ============================================================================

def download_shakespeare(output_path):
    """Download Shakespeare dataset from Project Gutenberg"""
    if os.path.exists(output_path):
        print(f"Shakespeare data already exists at {output_path}")
        return

    print("Downloading Shakespeare dataset...")
    url = "https://www.gutenberg.org/cache/epub/100/pg100.txt"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        # Extract just the text (skip the Project Gutenberg header/footer)
        text = response.text
        # Find the start of actual content (after "***")
        start_idx = text.find("***")
        start_idx = text.find("***", start_idx + 1) + 3
        # Find the end (before "***")
        end_idx = text.rfind("***")

        text = text[start_idx:end_idx].strip()

        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(text)

        print(f"Downloaded {len(text):,} characters to {output_path}")
        return text
    except Exception as e:
        print(f"Failed to download from URL: {e}")
        print("Creating a simple Shakespeare sample instead...")

        sample_text = """
        To be, or not to be, that is the question:
        Whether 'tis nobler in the mind to suffer
        The slings and arrows of outrageous fortune,
        Or to take arms against a sea of troubles
        And by opposing end them. To die—to sleep,
        No more; and by a sleep to say we end
        The heart-ache and the thousand natural shocks
        That flesh is heir to: 'tis a consummation
        Devoutly to be wish'd. To die, to sleep;
        To sleep, perchance to dream—ay, there's the rub:
        """ * 100  # Repeat to create minimal dataset

        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(sample_text)

        print(f"Created sample Shakespeare text at {output_path}")
        return sample_text


def load_shakespeare(file_path):
    """Load Shakespeare text from file"""
    with open(file_path, "r", encoding="utf-8") as f:
        text = f.read()
    print(f"Loaded {len(text):,} characters from {file_path}")
    return text


def tokenize_text(text, output_path, model_name="gpt2"):
    """Tokenize text using GPT-2 tokenizer and save as binary"""
    if os.path.exists(output_path):
        print(f"Tokenized data already exists at {output_path}")
        return load_tokenized(output_path)

    print("Tokenizing text with GPT-2 tokenizer...")
    enc = tiktoken.get_encoding(model_name)
    tokens = enc.encode_ordinary(text)
    tokens_array = np.array(tokens, dtype=np.uint16)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    tokens_array.tofile(output_path)

    print(f"Tokenized to {len(tokens):,} tokens. Saved to {output_path}")
    return tokens


def load_tokenized(file_path):
    """Load tokenized data from binary file"""
    tokens = np.fromfile(file_path, dtype=np.uint16)
    return tokens


# ============================================================================
# DATALOADER UTILITIES
# ============================================================================

class DataLoaderLite:
    """Simple dataloader for tokenized text"""

    def __init__(self, tokens, batch_size, context_length, device="cpu", split="train", train_val_split=0.9):
        """
        Args:
            tokens: numpy array of token ids
            batch_size: number of sequences per batch
            context_length: sequence length
            device: "cpu" or "cuda"
            split: "train" or "val"
            train_val_split: fraction of data for training
        """
        self.tokens = torch.from_numpy(tokens).long().to(device)
        self.batch_size = batch_size
        self.context_length = context_length
        self.device = device

        # Split data
        n = len(self.tokens)
        split_idx = int(n * train_val_split)

        if split == "train":
            self.tokens = self.tokens[:split_idx]
        else:
            self.tokens = self.tokens[split_idx:]

        self.current_pos = 0

    def next_batch(self):
        """Get next batch of (inputs, targets) pairs"""
        B = self.batch_size
        T = self.context_length

        # Create batch
        buf = self.tokens[self.current_pos : self.current_pos + B*T + 1]
        x = buf[:-1].view(B, T)
        y = buf[1:].view(B, T)

        # Advance position
        self.current_pos += B * T

        # Wrap around if at end
        if self.current_pos + B*T + 1 > len(self.tokens):
            self.current_pos = 0

        return x, y

    def reset(self):
        """Reset position to beginning"""
        self.current_pos = 0


# ============================================================================
# MODEL UTILITIES
# ============================================================================

def load_pretrained_gpt2(model_name="gpt2", device="cpu"):
    """Load pretrained GPT-2 model from Hugging Face"""
    from transformers import GPT2LMHeadModel, GPT2Tokenizer

    print(f"Loading pretrained {model_name} from Hugging Face...")
    model = GPT2LMHeadModel.from_pretrained(model_name)
    model = model.to(device)
    model.eval()

    return model


def load_checkpoint(checkpoint_path, model, device="cpu"):
    """Load model from checkpoint"""
    if os.path.exists(checkpoint_path):
        checkpoint = torch.load(checkpoint_path, map_location=device)
        model.load_state_dict(checkpoint["model_state_dict"])
        step = checkpoint.get("step", 0)
        loss = checkpoint.get("loss", None)
        print(f"Loaded checkpoint from {checkpoint_path} (step {step}, loss {loss:.4f})")
        return step
    else:
        print(f"No checkpoint found at {checkpoint_path}")
        return 0


def save_checkpoint(checkpoint_path, model, optimizer, step, loss):
    """Save model checkpoint"""
    os.makedirs(os.path.dirname(checkpoint_path), exist_ok=True)
    torch.save({
        "model_state_dict": model.state_dict(),
        "optimizer_state_dict": optimizer.state_dict(),
        "step": step,
        "loss": loss.item() if torch.is_tensor(loss) else loss,
    }, checkpoint_path)
    print(f"Saved checkpoint to {checkpoint_path}")


# ============================================================================
# GENERATION UTILITIES
# ============================================================================

def generate_text(model, prompt_ids, max_length=200, temperature=0.9, top_k=50, device="cpu"):
    """
    Generate text from model given prompt token ids

    Args:
        model: GPT2LMHeadModel
        prompt_ids: list of token ids
        max_length: max tokens to generate
        temperature: sampling temperature (higher = more random)
        top_k: keep only top k tokens
        device: device to run on

    Returns:
        generated_ids: list of all token ids (prompt + generated)
    """
    input_ids = torch.tensor([prompt_ids], dtype=torch.long).to(device)

    with torch.no_grad():
        for _ in range(max_length - len(prompt_ids)):
            # Forward pass
            outputs = model(input_ids)
            logits = outputs.logits[:, -1, :]  # (batch_size, vocab_size)

            # Apply temperature
            logits = logits / temperature

            # Top-k filtering
            if top_k > 0:
                topk_logits, topk_indices = torch.topk(logits, top_k, dim=-1)
                logits = torch.full_like(logits, float("-inf"))
                logits.scatter_(-1, topk_indices, topk_logits)

            # Sample
            probs = torch.softmax(logits, dim=-1)
            next_token = torch.multinomial(probs, num_samples=1)

            # Append
            input_ids = torch.cat([input_ids, next_token], dim=-1)

    return input_ids[0].tolist()


def decode_tokens(token_ids, model_name="gpt2"):
    """Decode token ids to text"""
    dec = tiktoken.get_encoding(model_name)
    text = dec.decode(token_ids)
    return text


# ============================================================================
# TRAINING UTILITIES
# ============================================================================

def configure_optimizer(model, learning_rate=1e-3, weight_decay=0.1):
    """Configure AdamW optimizer with weight decay separation"""
    # Separate parameters into two groups: with and without weight decay
    decay_params = []
    nodecay_params = []

    for name, param in model.named_parameters():
        if param.requires_grad:
            # Bias and norm params don't get weight decay
            if "bias" in name or "norm" in name or "ln" in name:
                nodecay_params.append(param)
            else:
                decay_params.append(param)

    optim_groups = [
        {"params": decay_params, "weight_decay": weight_decay},
        {"params": nodecay_params, "weight_decay": 0.0}
    ]

    optimizer = torch.optim.AdamW(optim_groups, lr=learning_rate, betas=(0.9, 0.95))
    return optimizer


def get_learning_rate(step, max_steps, learning_rate, warmup_steps=100):
    """Cosine annealing with warmup"""
    if step < warmup_steps:
        # Linear warmup
        return learning_rate * (step / warmup_steps)
    else:
        # Cosine decay
        progress = (step - warmup_steps) / (max_steps - warmup_steps)
        return learning_rate * 0.5 * (1 + np.cos(np.pi * progress))


def set_learning_rate(optimizer, lr):
    """Set learning rate for all param groups"""
    for param_group in optimizer.param_groups:
        param_group["lr"] = lr
