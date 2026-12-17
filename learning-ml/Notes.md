Jargons

**Token.** One unit of input, like "king". In our sorting model, a token is one digit.

**Vocab size.** The number of unique tokens. In our model that's 10 (digits 0–9).

**Embedding.** To store a token's meaning, we give it an array of floats of size DIMENSION. Each number is a feature.

```
king  = [ 0.9,  0.8,  ...]   ← say feature 1 ≈ "is_male", feature 2 ≈ "has_authority"
queen = [-0.9,  0.8,  ...]
```

⚠️ The feature names are only for intuition. The model learns these numbers during training, and the features have no names. One feature usually mixes several ideas. Similar tokens end up with similar vectors (king and queen are close). Our model has `vocab_table`, 10×16: one row of 16 features per digit.

**Context length.** The maximum number of tokens fed to the transformer at once. Ours is 7.

**Positional embedding.** "dog bites man" and "man bites dog" contain the same tokens, so each position gets its own learned vector (`pos_table`, 7×16), which is **added** to the token's embedding.

**Batch.** The number of sequences (samples) processed in one go. Ours is 64. Each step averages their loss, which is faster and more stable.

**Tensor and shape.** The batch becomes a (B, 7, 16) tensor: 64 sequences × 7 tokens × 16 features.

**Attention terms.** Running example: "The river bank". "bank" could mean money or water, so it has to look at the earlier words to decide.

**Projection.** Multiplying a token's vector by a learned weight matrix gives a new view of it: `q = x @ W_q`. Same 16 numbers in, a different 16 out.

**Query (Q).** What a token is looking for. Bank's q ≈ "is there a water or money word before me?"

**Key (K).** What a token offers to be matched on. River's k ≈ "I'm a water word."

**Value (V).** What a token hands over once it's picked. River's v carries its "water" meaning.

**Attention score.** q·k, the dot product of a query with a key. Bank's q · River's k is high (they match), and Bank's q · The's k is low. Doing every pair at once gives `Q @ Kᵀ`, a 7×7 grid in our model. Row i is "how much token i matches each token j".

**Scaling (÷√d).** Random numbers start with mean 0 and SD ≈ 1. A matrix multiply adds up d products, and each product has variance ≈ 1, so the sum has variance ≈ d and **SD ≈ √d**. In our model d = 16, so the SD grows to about 4. Dividing by √d brings it back to about 1.

**Why a big SD hurts.** Large scores go into softmax, which saturates: one token gets about 100% and the rest about 0%. Attention then stops blending, the gradients become tiny, and learning stalls.

**We scale in two places:**

1. **Attention scores:** `q @ kᵀ / √d`. This is the √d in "scaled dot-product attention" from the 2017 paper.
2. **Weight init:** `torch.randn(d, d) / √d` for W_q, W_k, W_v, the FFN and W_lm, so every x @ W comes out with SD ≈ 1. Before this fix, q and k had SD ≈ 4, and the scores were still about 16 even after ÷4.


**Causal mask.** A token may only look at itself and earlier tokens. Future scores are set to −inf, so they become 0 after softmax. This is what lets the model generate left to right.

**Softmax.** **Softmax.** The model gives us raw scores (logits), but what we need is probabilities that sum to 1. Softmax does this in two steps:

1. **f(x) = eˣ** turns every score positive, negative ones included (e⁻² ≈ 0.14). It also **stretches the gaps**: a bigger score gets a much bigger share. Scores [2, 1, 0] become [7.4, 2.7, 1].
2. **Normalize** by dividing each value by the sum: [7.4, 2.7, 1] / 11.1 = [0.67, 0.24, 0.09], which sums to 1.

**Additions.**

- **Subtract the max first**: [2, 1, 0] becomes [0, −1, −2]. The result is identical, but e¹⁰⁰⁰ won't overflow. Every real implementation does this.
- **Suppression is relative.** A score of 0 still gets e⁰ = 1, so it never becomes exactly 0. Only −inf (the causal mask) gives a true 0.

<gif>



**Attention weights.** That softmax output: how much each token listens to each earlier token.

**Weighted sum of V.** Bank's new vector is 0.1·v_The + 0.7·v_River + 0.2·v_Bank, so "bank" now leans toward water.

**Residual connection.** x + attention(x). Bank keeps its original meaning and adds the context on top.

**In our sorting model,** position 4 (first sorted output) attends to the 4 unsorted digits, and its query learns to find the smallest one


**Q, K, V as a library.** I want to learn quantum mechanics.

- **Query** = my request, "quantum mechanics".
- **Key** = each book's title, which I compare against my request.
- **Value** = each book's content, which is what I actually take away.
- **Score** = how well each title matches (q·k). "Intro to Quantum Physics" scores high, "Indian Cooking" scores low.
- **Softmax** = turns those scores into reading time: 70% on the quantum book, 25% on physics, 5% on the rest.
- **Output** = what I learn, which is a weighted mix of the contents (Σ weight × value), not one single book. That's why it's called "soft" lookup.
- **In a transformer,** every token is both a reader (its q) and a book on the shelf (its k, v), and the causal mask means it can only read books placed before it.

