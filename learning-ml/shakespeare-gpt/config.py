"""
Configuration for Shakespeare Fine-tuning Project
"""

import os

# ============================================================================
# MODEL CONFIGURATION
# ============================================================================
MODEL_NAME = "gpt2"  # Can also try "gpt2-medium", "gpt2-large", or other models
MODEL_TYPE = "gpt2"  # Model type for loading

# ============================================================================
# TRAINING HYPERPARAMETERS
# ============================================================================
LEARNING_RATE = 5e-5          # Lower LR for fine-tuning (don't destroy pre-trained weights)
MAX_EPOCHS = 3                # Number of passes through the data
BATCH_SIZE = 8                # Micro batch size (adjust based on GPU memory)
GRAD_ACCUM_STEPS = 1          # Gradient accumulation steps
WARMUP_STEPS = 100            # Linear warmup steps
MAX_STEPS = 1000              # Maximum training steps (will finish earlier if data exhausted)

# ============================================================================
# OPTIMIZATION & REGULARIZATION
# ============================================================================
WEIGHT_DECAY = 0.1            # L2 regularization for Adam
BETA1 = 0.9                   # Adam beta 1 (momentum)
BETA2 = 0.95                  # Adam beta 2 (adaptive learning rate)
EPS = 1e-8                    # Adam epsilon
GRAD_CLIP = 1.0               # Gradient clipping norm

# ============================================================================
# DATA CONFIGURATION
# ============================================================================
CONTEXT_LENGTH = 1024         # Max sequence length (GPT-2 default)
VOCAB_SIZE = 50257            # GPT-2 vocab size (BPE tokens)
TRAIN_VAL_SPLIT = 0.9         # 90% train, 10% validation

# ============================================================================
# PATHS & FILE LOCATIONS
# ============================================================================
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(PROJECT_DIR, "data")
CHECKPOINT_DIR = os.path.join(PROJECT_DIR, "checkpoints")
LOG_DIR = os.path.join(PROJECT_DIR, "logs")

# Create directories if they don't exist
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(CHECKPOINT_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

SHAKESPEARE_PATH = os.path.join(DATA_DIR, "shakespeare.txt")
TOKENIZED_PATH = os.path.join(DATA_DIR, "shakespeare_tokens.bin")
CHECKPOINT_PATH = os.path.join(CHECKPOINT_DIR, "shakespeare_gpt2.pt")
LOG_FILE = os.path.join(LOG_DIR, "training.log")

# ============================================================================
# DEVICE & HARDWARE
# ============================================================================
DEVICE = "cpu"  # "cuda" if torch.cuda.is_available() else "cpu"
USE_MIXED_PRECISION = False   # Use bfloat16 for faster training (requires GPU)

# ============================================================================
# INFERENCE & GENERATION
# ============================================================================
MAX_GENERATE_LENGTH = 200     # Maximum tokens to generate
TEMPERATURE = 0.9             # Sampling temperature (higher = more creative)
TOP_K = 50                    # Top-k sampling
TOP_P = 0.95                  # Top-p (nucleus) sampling
NUM_SAMPLES = 4               # Number of samples to generate

# ============================================================================
# EVALUATION
# ============================================================================
EVAL_INTERVAL = 100           # Evaluate every N steps
EVAL_STEPS = 20               # Number of batches to evaluate on
SAVE_INTERVAL = 200           # Save checkpoint every N steps
LOG_INTERVAL = 10             # Log training stats every N steps

# ============================================================================
# REPRODUCIBILITY
# ============================================================================
SEED = 42
