# Transformer Architecture Deep Dive: Revision Cheat Sheet

This comprehensive revision guide maps the exact mathematical mechanics, array dimensions, and data structures of a Transformer model using a scaled-down, intuitive hypothesis.

---

## 📋 The Baseline Hypothesis Settings

To maximize visual clarity and track the exact flow of data, our hypothetical model uses the following fixed constraints:
* **Total Vocabulary Size ($V$)**: 100 unique words (indexed from `Word_0` to `Word_99`).
* **Total Hidden Features ($d_{model}$)**: 10 dimensions/columns.
* **Total Hidden Layers ($L$)**: 4 sequential blocks (Layer 1 to Layer 4).
* **Input Prompt ($N$)**: 3 tokens long ($N = 3$) $\rightarrow$ **"The river bank"**.

---

## 📐 Complete Array Dimension Matrix

The table below lists every fixed structural boundary an array must match as it steps through this system:

| Architectural Component | Mathematical Formula / Shape | Exact Matrix Size for Our Case | Conceptual Content |
| :--- | :--- | :--- | :--- |
| **Static Vocabulary Lookup Table** | $V \times d_{model}$ | **100 × 10** | Baseline, context-free semantic vectors for all vocabulary terms. |
| **Prompt Input Matrix** | $N \times d_{model}$ | **3 × 10** | Raw starting representations for "The", "river", and "bank" combined. |
| **Master Attention Weights ($W_Q, W_K, W_V$)** | $d_{model} \times d_{model}$ | **10 × 10** | Universal extraction weights shared across tokens in that layer. |
| **Individual $Q, $K, $V Matrices** | $N \times d_{model}$ | **3 × 10** | Token-specific isolated questions, tags, and content data arrays. |
| **Raw Attention Scores & Percentages** | $N \times N$ | **3 × 3** | Temporary mathematical bridge matching every word against every word. |
| **Layer Output Matrix** | $N \times d_{model}$ | **3 × 10** | Contextualized vectors heading up the assembly line to the next floor. |
| **Language Model Head Matrix** | $d_{model} \times V$ | **10 × 100** | Final projection weights mapping features back to the vocabulary dictionary. |
| **Final Prediction Output Array** | $1 \times V$ | **1 × 100** | Unified probability percentages used to pick the single highest scoring word. |

---

## 🏃‍♂️ Step-by-Step Walkthrough: Layer 1 Execution Trace

### 📥 Step 1: Input & Preprocessing
The model pulls the static rows corresponding to our words from the dictionary and adds the positional values element-by-element to preserve sequence location logic without reading word-by-word.

```python
# Initial_Input_Matrix (Shape: 3 rows × 10 columns)
Initial_Input_Matrix = [
    [ 0.15, -0.42,  0.88,  0.12,  0.00, -0.71,  0.35,  0.51, -0.19,  0.02 ],  # "The"   (1x10)
    [-0.04,  0.79, -0.11,  0.23,  0.64,  0.30, -0.45,  0.11,  0.08,  0.75 ],  # "river" (1x10)
    [ 0.41, -0.15,  0.03,  0.91, -0.52,  0.60,  0.12, -0.29,  0.81,  0.14 ]   # "bank"  (1x10)
]
```

### 🛠️ Step 2: Extracting the Q, K, V Matrices
The $3 \times 10$ matrix is multiplied by Layer 1's three unique $10 \times 10$ master weights ($W_Q, W_K, W_V$). This splits every single token's representation into three distinct vectors:

```python
# Query Matrix (Shape: 3x10) -> What question is each word asking?
Q = [
    [ 0.1,  0.0, -0.3,  0.5,  0.1,  0.2, -0.1,  0.4,  0.0,  0.1 ],  # "The" Query
    [ 0.0,  0.8,  0.1, -0.2,  0.5,  0.0,  0.3,  0.1, -0.1,  0.6 ],  # "river" Query
    [ 0.5, -0.1,  0.4,  0.9, -0.2,  0.3,  0.1, -0.4,  0.7,  0.0 ]   # "bank" Query
]

# Key Matrix (Shape: 3x10) -> What indexing traits does each word offer?
K = [
    [ 0.2,  0.1,  0.0,  0.3, -0.1,  0.1,  0.5,  0.0,  0.2, -0.1 ],  # "The" Key
    [ 0.1,  0.7,  0.3, -0.1,  0.6,  0.2,  0.1,  0.4,  0.0,  0.5 ],  # "river" Key
    [ 0.4,  0.2,  0.8,  0.1, -0.3,  0.5,  0.0, -0.1,  0.6,  0.2 ]   # "bank" Key
]

# Value Matrix (Shape: 3x10) -> What actual semantic meaning/content does the word carry?
V = [
    [ 2.0,  0.0,  4.0,  1.0,  0.0,  3.0, -1.0,  5.0,  2.0,  1.0 ],  # "The" Value
    [ 0.0,  8.0,  1.0,  3.0,  5.0, -2.0,  4.0,  1.0,  0.0,  6.0 ],  # "river" Value
    [ 1.0,  2.0,  9.0,  0.0,  1.0,  4.0,  3.0, -2.0,  5.0,  0.0 ]   # "bank" Value
]
```

### 🔍 Step 3: Generating the Self-Attention Map
The model calculates the dot product ($Q \times K^T$) to evaluate how cleanly the questions asked align with the tags provided. This completely collapses the 10 features down into flat score values. The full recipe is: **score → scale down → mask the future → softmax → blend**.

#### Part A: Raw Dot Product Array
```python
Raw_Scores = [
    #  "The"Key  "river"Key  "bank"Key
    [   2.1,       0.4,       1.1   ],  # From "The" Query
    [   0.8,       5.2,       3.1   ],  # From "river" Query
    [   1.2,       7.5,       4.8   ]   # From "bank" Query
] # Size: 3 × 3 (Single raw alignment integers/decimals)
```

#### Part B: Scaling Down the Scores (The "Scaled" in Scaled Dot-Product)
Raw dot products grow larger as vectors get longer, and huge numbers make the upcoming Softmax behave badly (one word hogs ~100% of the attention). To keep things calm, the model divides **every score by $\sqrt{d_{model}}$** — in our case $\sqrt{10} \approx 3.16$:

```python
Scaled_Scores = [
    #  "The"Key  "river"Key  "bank"Key
    [   0.66,      0.13,      0.35  ],  # 2.1 / 3.16, 0.4 / 3.16, ...
    [   0.25,      1.64,      0.98  ],
    [   0.38,      2.37,      1.52  ]
] # Size: 3 × 3 (Same shape, just gentler numbers)
```

#### Part C: The Causal Mask (No Peeking at the Future!)
When generating text, a word is only allowed to look at **itself and the words before it** — never ahead. The model enforces this by stamping $-\infty$ over every "future" cell (the upper-right triangle). After Softmax, $-\infty$ becomes exactly 0% attention:

```python
Masked_Scores = [
    #  "The"     "river"    "bank"
    [   0.66,     -inf,      -inf  ],  # "The" can only see itself
    [   0.25,     1.64,      -inf  ],  # "river" sees "The" + itself
    [   0.38,     2.37,      1.52  ]   # "bank" (last word) sees everything
] # Size: 3 × 3 (Upper-right triangle blocked off)
```

#### Part D: The Softmax Normalization Row Blending
The model runs `Softmax` across each individual horizontal row. Every word builds a highly customized context recipe using only its **allowed** words. Notice how the masked cells collapse to exactly **0.00**:
```python
Softmax_Attention_Percentages = [
    # "The"      "river"     "bank"
    [  1.00,      0.00,       0.00  ],  # "The" recipe: 100% itself (nothing else is allowed)
    [  0.10,      0.90,       0.00  ],  # "river" recipe: focuses 90% on itself
    [  0.01,      0.85,       0.14  ]   # "bank" recipe: focuses 85% on "river" for context
] # Size: 3 × 3 (Each horizontal row adds up to exactly 1.0)
```

#### Part E: Blending with the Value Matrix
The model takes each row of percentages and applies them like a volume mixer across **all three Value vectors** sitting on the sidelines to pull out a single updated array.

* **Arithmetic for "The" Row Output Matrix** (the mask forces it to keep only itself):
  $$New\_Vector\_The = (1.00 \times Value_{The}) + (0.00 \times Value_{river}) + (0.00 \times Value_{bank})$$
* **Arithmetic for "bank" Row Output Matrix**:
  $$New\_Vector\_bank = (0.01 \times Value_{The}) + (0.85 \times Value_{river}) + (0.14 \times Value_{bank})$$

This merges features back together into a brand new contextualized **$3 \times 10$ matrix**:
```python
Contextual_Output_Matrix = [
    [ 2.0,  0.0,  4.0,  1.0,  0.0,  3.0, -1.0,  5.0,  2.0,  1.0 ],  # "The" row: unchanged (100% itself)
    [ 0.2,  7.2,  1.3,  2.8,  4.5, -1.5,  3.5,  1.4,  0.2,  5.5 ],  # Blended "river" row (1x10)
    [ 0.4,  6.9,  2.1,  2.5,  4.3, -1.3,  3.5,  0.8,  0.9,  5.1 ]   # Blended "bank" row (1x10)
]
```

### 🧱 Step 4: The Post-Attention Block & The Layer Loop
1. **Residual Connection #1 (The Safety Bypass)**: The model directly adds the `Initial_Input_Matrix` back to the `Contextual_Output_Matrix` element-by-element. Think of it as a bypass wire: the original word data always survives, and attention only *adds* adjustments on top. (Bonus: during training, this bypass also lets error signals flow backwards through all 4 layers without fading away.)
2. **Layer Normalization #1 (The Volume Stabilizer)**: After adding, some rows might have huge numbers and others tiny ones. LayerNorm rescales **each row of 10 numbers independently** to a standard, well-behaved range (mean ≈ 0, spread ≈ 1). The shape stays **$3 \times 10$** — only the scale of the numbers changes. Without this, values would snowball out of control across 4 layers.
3. **Feed-Forward Network (Thinking in Isolation)**: The words stop communicating across the room. The FFN processes each word's 10 elements completely independently:
   * **Expansion Matrix ($W_1$)**: Blows up the vector size from $1 \times 10$ to a temporary **$1 \times 40$ array** for computational space.
   * **Non-Linear Activation**: Filters the numbers through a function like ReLU (swapping negatives to zero).
   * **Projection Matrix ($W_2$)**: Crushes the array right back down to a clean **$1 \times 10$ array**.
4. **Residual Connection #2 + Layer Normalization #2**: The exact same safety pattern repeats around the FFN — add the FFN's input back to its output element-by-element, then rescale each row again. **Every layer always has two "Add & Norm" checkpoints**: one after attention, one after the FFN.
5. **The Assembly Line**: The finalized output is still a single **$3 \times 10$ matrix**. It moves directly into the inputs of Layer 2. This sequence repeats sequentially through Layer 4.

---

### 🔮 Step 5: Next-Word Prediction (The Language Model Head)

The highly-refined text matrix leaves Layer 4 with a deep logical understanding, holding a stable size of **$3 \times 10$**.

#### Part A: Extracting the Target Vector
Because our goal is exclusively to predict what word follows our prompt text, the model discards Rows 0 and 1, capturing **only the very last row** belonging to our final word "bank":
```python
Final_Bank_Vector = [0.42, 6.88, 2.05, 2.44, 4.21, -1.22, 3.44, 0.77, 0.91, 5.02] # Size: 1 × 10
```

#### Part B: Projecting Onto Vocabulary Space
This final $1 \times 10$ array is multiplied by the master **Language Model Head weights** of size **$10 \times 100$** (Hidden Features $\times$ Vocabulary Dictionary Words).
$$\text{Scores Array} = \text{Final\_Bank\_Vector} \times \text{LM\_Head\_Weights}$$
$$\text{Shape: } (1 \times 10) \times (10 \times 100) = \mathbf{1 \times 100}$$

This calculation collapses the internal features, leaving you with an array of 100 flat raw scores:
```python
Raw_Vocabulary_Scores = [1.2, -0.4, 8.9, 0.1, 4.3, ..., -2.1] # Size: 1 × 100
```

#### Part C: Softmax Probability Mapping
The final scores are run through a final global `Softmax` function to map them into cohesive probability percentages that scale up to exactly 1.0 (100%):
```python
Final_Word_Probabilities = [
    # "apple"   "banana"     "is"       "was"     ...   "refrigerator"
    [ 0.01%,     0.01%,     8.20%,     89.50%,   ...,      0.00% ]
] # Size: 1 × 100
```
The model executes a basic maximum lookup, flags the highest probability index (**"was"** at 89.50%), and streams that character to your user terminal interface!

---

## 🧠 Core Engineering Principles to Remember

* **Weights vs. Vectors**: Master Weights ($W_Q, W_K, W_V$) are frozen rule sets shared by all tokens within a layer. Query, Key, and Value variables ($Q, K, V$) are dynamic vector files created uniquely for each individual word on the fly.
* **The Attention Recipe (in order)**: Dot product → divide by $\sqrt{d_{model}}$ → causal mask (block the future) → Softmax per row → blend the Value vectors.
* **Two Add & Norm Checkpoints per Layer**: Residual add + LayerNorm happens **twice** in every layer — once right after attention, once right after the FFN. Residuals keep the original signal alive; LayerNorm keeps the numbers in a healthy range.
* **Open-Weights**: Releasing a model means exporting a raw binary sheet filled with these finalized master decimal numbers so developers can skip training loops entirely.
* **Training Loops**: The process of initializing every single master block cell with random digits, computing a prediction error value relative to human anchor text datasets, and tracking back via Calculus (The Chain Rule/Backpropagation) to tweak both the master weights and static rows simultaneously using a microscopic *Learning Rate* multiplier.