"""Lessons L045-L055: 3.1 Building a Language Model + 3.2 Modern Architectures & Scaling."""

LESSONS_PART_03A: dict[str, dict] = {
    "tokenization-bpe": {
        "summary": "Build Byte-Pair Encoding (BPE) subword tokenizers from byte-level seeds cleanly up to 50k–100k LLM vocabularies without OOV failure.",
        "family": "pipeline",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["unit", "Unit Scale"], ["vocab", "Vocab Size"], ["oov", "OOV Handling"], ["ratio", "Chars / Tok"]],
        "prerequisite_slugs": ["how-chatgpt-answers-you"],
        "related_slugs": ["token-embeddings", "first-language-models-bigram-mlp-perplexity", "build-a-gpt"],
        "practical_applications": [
            "Training compact domain tokenizers matching Llama-3 (128k tiktoken) and GPT-4 (100k cl100k)",
            "Understanding why LLMs count letters weakly or split trailing spaces differently from words",
        ],
        "common_mistakes": [
            "Building pure word-level vocabularies that break on typos/neologisms (<UNK>) or multi-million vocab tables",
            "Ignoring regex pre-tokenization boundaries so punctuation/digits glue unpredictably to adjacent words",
        ],
        "learn": [
            ["Explain why text must convert into discrete vocabulary IDs cleanly", 1],
            ["Contrast byte/character sequences vs word vocabularies", 2],
            ["Frame subword splitting as balancing sequence length and table size", 3],
            ["Trace BPE iterative frequent-pair merging cleanly by hand", 4],
            ["Use UTF-8 bytes as base 256 leaves so zero text ever fails as unknown", 7],
            ["Choose vocabulary sizes cleanly (~32k–128k) balancing multilingual efficiency", 8],
        ],
        "steps": [
            {
                "name": "Text -> IDs",
                "tag": "CONCEPT",
                "title": "Text enters as characters; LLMs require discrete integer IDs",
                "body": [
                    "Neural layers expect arrays of fixed integer indices mapping to embedding table rows. Tokenization converts variable text into stable integers."
                ],
                "key": "Tokenization defines the atomic symbols an LLM sees, reasons over, and predicts.",
                "stats": {},
            },
            {
                "name": "Chars vs words",
                "tag": "CONCEPT",
                "title": "Pure letters balloon sequence length; whole words explode vocab",
                "body": [
                    "Characters make sentences <code>4–5x longer</code> (16x–25x higher quadratic attention cost!). Whole words push vocabulary past 500k+ while still failing on typos like <code>\"unhappinesses\"</code> -> <code>&lt;UNK&gt;</code>!"
                ],
                "key": "Both extreme granularities sabotage either context compute or open-vocabulary generalization.",
                "stats": {"unit": "Subwords win"},
            },
            {
                "name": "Sweet spot",
                "tag": "SYSTEM",
                "title": "Subwords keep frequent stems whole and split rare words cleanly",
                "body": [
                    "Common words (<code>\" the\"</code>, <code>\"function\"</code>) earn 1 single ID; rare combinations split cleanly into reusable morphemes (<code>\"un\"</code> + <code>\"happi\"</code> + <code>\"ness\"</code>)."
                ],
                "key": "English subword BPE averages ~3.8–4.0 characters (~0.75 words) per token.",
                "stats": {"ratio": "~4 chars/tok"},
            },
            {
                "name": "BPE seeds",
                "tag": "MATH",
                "title": "BPE starts from base UTF-8 character/byte tokens",
                "body": [
                    "Count adjacent token pairs across a large training corpus starting from individual symbols."
                ],
                "key": "BPE builds vocabularies greedily bottom-up purely from corpus pair frequency statistics.",
                "stats": {},
            },
            {
                "name": "Merge loop",
                "tag": "CODE",
                "title": "Merge the most frequent adjacent pair, update counts, repeat",
                "body": [
                    "Suppose <code>('e', 's')</code> occurs most often: mint a brand-new token ID <code>'es'</code>, replace every <code>('e','s') -> 'es'</code> across counts cleanly, and repeat up to target vocab size!"
                ],
                "code": {
                    "language": "python",
                    "title": "bpe_pair_merge.py",
                    "snippet": "from collections import Counter\n\ndef merge_top_pair(seqs: list[list[str]], next_id: str):\n    pairs = Counter(zip(s, s[1:]) for s in seqs for s in [s])\n    # Count adjacent pairs across tokenized corpus\n    counts = Counter()\n    for s in seqs:\n        for a, b in zip(s, s[1:]): counts[(a, b)] += 1\n    best = counts.most_common(1)[0][0]\n    return best"
                },
                "key": "Pre-tokenization regex splits digits and whitespace first so BPE doesn't merge 'dog.' across punctuation!",
                "stats": {},
            },
            {
                "name": "Merge table",
                "tag": "SYSTEM",
                "title": "Trained tokenizers store an ordered rank table of exact merges",
                "body": [
                    "Only ~50k ordered merge rules plus the base 256 byte alphabet need saving cleanly (~1 MB config)."
                ],
                "key": "Encoding applies merge rules in learned priority order rather than arbitrary longest-match.",
                "stats": {},
            },
            {
                "name": "Encode new",
                "tag": "CONCEPT",
                "title": "Encoding an unseen compound word cleanly step-by-step",
                "body": [
                    "Even a never-seen word like <code>\"untokenizable\"</code> breaks deterministically into valid reusable subword pieces already inside the merge table!"
                ],
                "key": "Zero unknown tokens when backed cleanly by byte-level leaves.",
                "stats": {},
            },
            {
                "name": "UTF-8 bytes",
                "tag": "SYSTEM",
                "title": "Byte-level BPE (256 base bytes) guarantees zero <UNK> tokens ever",
                "body": [
                    "Starting BPE on raw UTF-8 bytes <code>0..255</code> ensures emojis, CJK scripts, math symbols, and arbitrary binary code never drop out-of-vocabulary cleanly!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why do GPT-4 / Llama-3 tokenizers use byte-level BPE (starting from 256 UTF-8 bytes) instead of a fixed 100k whole-word vocabulary?",
                    "options": [
                        "Any Unicode text—rare code symbols, typos, emojis, or unseen languages—falls back losslessly to exact byte tokens with zero <UNK> loss",
                        "Bytes halve attention FLOPs mathematically automatically",
                        "Words cannot be indexed inside Python dictionaries",
                        "Byte tokens shrink output logits to 8 dimensions"
                    ],
                    "correct_index": 0,
                    "hint": "Every Unicode character encodes cleanly into 1..4 UTF-8 bytes in [0..255].",
                    "explanation": "Byte-level base guarantees 100% lossless round-trip encoding for every string without massive character tables."
                },
                "key": "Byte-level fallback ensures 100% lossless encoding across all scripts and formatting.",
                "stats": {"oov": "0% (<UNK> free)"},
            },
            {
                "name": "Vocab sizing",
                "tag": "PITFALL",
                "title": "Tradeoff: 32k vs 128k–256k vocabulary size",
                "body": [
                    "Larger vocabularies (<code>128k</code> in Llama-3 vs <code>32k</code> in Llama-2) shorten token sequences by ~15–20% (speeding attention/KV cache!) at the cost of a larger <code>V x d</code> embedding table—vital for multilingual code & non-English compression."
                ],
                "key": "Big LLMs afford larger 100k–256k vocabularies cleanly because V*d stays small relative to deep MLP weights.",
                "stats": {"vocab": "50k - 128k"},
            },
            {
                "name": "Quirks + Recap",
                "tag": "RECAP",
                "title": "Why tokenization quirks explain LLM failure modes",
                "body": [
                    "Counting letters inside <code>\"strawberry\"</code> fails when the model only sees atomic tokens <code>[\"str\", \"aw\", \"berry\"]</code>; trailing whitespace changes tokens completely! Next in `L046`, inspect how token IDs turn into continuous geometry inside Token Embeddings."
                ],
                "key": "If an LLM struggles on arithmetic, spacing, or spelling—check its tokenization boundary splits first!",
                "stats": {},
            },
        ],
    },
    "token-embeddings": {
        "summary": "Map discrete BPE token IDs into continuous d_model vectors, trace table lookup vs one-hot matmul, inspect V x d costs, and tie LM head weights.",
        "family": "matrix",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["dim", "Embed d"], ["vxd", "Table V x d"], ["tie", "Weight Tying"], ["ctx", "Contextual"]],
        "prerequisite_slugs": ["tokenization-bpe", "vectors-and-matrices"],
        "related_slugs": ["first-language-models-bigram-mlp-perplexity", "build-a-gpt", "embedding-models-retrieval-and-rag"],
        "practical_applications": [
            "Representing discrete categorical entities (tokens, user IDs, item SKUs) smoothly in deep networks",
            "Saving hundreds of millions of parameters cleanly via shared embedding + unembedding LM heads",
        ],
        "common_mistakes": [
            "Confusing static row lookup embeddings E[id] with deep context-sensitive Transformer hidden vectors",
            "Multiplying giant sparse one-hot vectors explicitly in RAM instead of O(1) row indexing E[token_ids]",
        ],
        "learn": [
            ["Explain why arbitrary integer token IDs cannot feed linear dot products directly", 1],
            ["Connect O(1) row table lookup cleanly to sparse one-hot matrix multiplication", 2],
            ["Interpret semantic vector geometry and directional similarity in R^d", 4],
            ["Compute V x d embedding parameter footprints across vocabulary & width choices", 6],
            ["Apply input/output weight tying cleanly on vocabulary projections", 7],
            ["Contrast static input lookup embeddings vs dynamic Transformer contextual vectors", 8],
        ],
        "steps": [
            {
                "name": "IDs != Math",
                "tag": "PROBLEM",
                "title": "Token ID #412 is an arbitrary name, not a numeric magnitude",
                "body": [
                    "Token ID <code>412 (\"apple\")</code> is not somehow twice token ID <code>206 (\"dog\")</code>! Treating arbitrary integer dictionary indices linearly injects fake numeric order."
                ],
                "key": "Discrete categorical IDs must map cleanly onto continuous learned vectors.",
                "stats": {},
            },
            {
                "name": "One-hot trap",
                "tag": "CONCEPT",
                "title": "One-hot vectors capture equality yet stay orthogonal & huge",
                "body": [
                    "A 100,000-dim one-hot vector wastes RAM and leaves <code>dot(\"cat\", \"dog\") = 0</code>—identical to <code>dot(\"cat\", \"toaster\")</code>!"
                ],
                "key": "One-hot encodings store identity without semantic similarity.",
                "stats": {},
            },
            {
                "name": "Row lookup",
                "tag": "MATH",
                "title": "One-hot x E cleanly reduces to O(1) row index lookup E[id]",
                "body": [
                    "Multiplying sparse <code>one_hot(id)</code> of width <code>V</code> by matrix <code>E (V, d)</code> simply pulls row <code>E[id]</code> directly in O(1) memory indexing—skipping 99,999 zero multiplications!"
                ],
                "key": "nn.Embedding(V, d) is mathematically identical to bias-free Linear(V, d) on one-hot inputs.",
                "stats": {},
            },
            {
                "name": "Geometry",
                "tag": "CONCEPT",
                "title": "Rows become points sharing semantic neighborhoods",
                "body": [
                    "Optimization moves synonymous tokens close together so <code>\"cat\"</code>, <code>\"kitten\"</code>, and <code>\"feline\"</code> share tight cosine angles cleanly."
                ],
                "key": "Similar contexts drive similar token gradients -> similar embedding coordinates.",
                "stats": {"dim": "d = 768..8192"},
            },
            {
                "name": "Directions",
                "tag": "MATH",
                "title": "Vector offsets & directions encode analogical relations",
                "body": [
                    "Linear directions in embedding space often capture gender, tense, and country-capital offsets cleanly (e.g. <code>vec(\"Paris\") - vec(\"France\") + vec(\"Japan\") ≈ vec(\"Tokyo\")</code>)."
                ],
                "key": "Meaning lives across distributed linear directions rather than single isolated neurons.",
                "stats": {},
            },
            {
                "name": "Learned by loss",
                "tag": "CONCEPT",
                "title": "Nobody hand-codes embedding floats—next-token backprop shapes them",
                "body": [
                    "Initialized randomly from tiny normal variance, embeddings receive gradients exclusively for whichever row IDs appeared in each mini-batch."
                ],
                "key": "Sparse updates adjust only active rows cleanly per step.",
                "stats": {},
            },
            {
                "name": "V x d cost",
                "tag": "MATH",
                "title": "Budgeting V x d memory cleanly on giant vocabularies",
                "body": [
                    "For Llama-3 <code>V = 128,256</code> and <code>d = 4,096</code>, the embedding table alone holds <code>525 million weights</code> (~1.05 GB in BF16)—dominant on tiny 0.5B edge models!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "A small mobile LLM has V = 128,000 vocabulary tokens and d_model = 1,024. How many parameters reside in its input embedding matrix E alone?",
                    "options": [
                        "~131.1 million parameters (128,000 x 1,024)",
                        "~1.024 million parameters",
                        "128,000 + 1,024 = 129,024 parameters",
                        "Zero parameters until fine-tuned"
                    ],
                    "correct_index": 0,
                    "hint": "Every vocabulary token owns a distinct d_model vector row.",
                    "explanation": "128,000 x 1,024 = 131,072,000 parameters (~262 MB in BF16), which explains why compact 0.5B LLMs frequently tie input and output matrices."
                },
                "key": "Large vocabularies consume major memory on compact models—motivating weight tying.",
                "stats": {"vxd": "V * d weights"},
            },
            {
                "name": "Weight tying",
                "tag": "CODE",
                "title": "Weight tying reuses input embedding E^T directly as the LM head",
                "body": [
                    "Similarity between final hidden state <code>h</code> and every candidate token <code>E[j]</code> uses dot product <code>h @ E^T</code> cleanly—saving a duplicate <code>V x d</code> output matrix completely (scale embeddings carefully so variance balances cleanly!)."
                ],
                "code": {
                    "language": "python",
                    "title": "weight_tied_embeddings.py",
                    "snippet": "import torch.nn as nn\n\nV, d = 50257, 768\ntok_emb = nn.Embedding(V, d)\nlm_head = nn.Linear(d, V, bias=False)\nlm_head.weight = tok_emb.weight  # share exact V x d tensor (~38.6M params saved!)"
                },
                "key": "GPT-2, Gemma, and Qwen-small tie input/output weights cleanly; frontier 70B+ often untie cleanly.",
                "stats": {"tie": "head.W = emb.W"},
            },
            {
                "name": "Static vs Context",
                "tag": "CONCEPT",
                "title": "Static token lookup vs deep Transformer contextual representations",
                "body": [
                    "At Layer 0, <code>\"bank\"</code> maps identically to one fixed vector whether describing a river or finance! Across Transformer self-attention blocks, hidden vectors dynamically fuse surrounding context cleanly!"
                ],
                "key": "Input embeddings represent context-free lexical seeds; deeper hidden states encode polysemous meaning.",
                "stats": {"ctx": "Layer 0 != Deep"},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Embeddings interview checklist",
                "body": [
                    "O(1) row lookup == one-hot matmul -> geometric directions -> V*d parameter scaling -> weight tying -> static vs deep contextual vectors."
                ],
                "key": "Clean embeddings map arbitrary discrete IDs seamlessly into differentiable geometry.",
                "stats": {},
            },
        ],
    },
    "first-language-models-bigram-mlp-perplexity": {
        "summary": "Build foundational language models from Markov count bigrams to Bengio's neural MLP, score bits via cross-entropy & perplexity, and beware tokenizer traps.",
        "family": "prob",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["ctx", "Context Win"], ["nll", "Val Loss"], ["ppl", "Perplexity"], ["trap", "Tokenizer Trap"]],
        "prerequisite_slugs": ["token-embeddings", "information-theory-entropy-kl-divergence"],
        "related_slugs": ["build-a-gpt", "evaluating-llms"],
        "practical_applications": [
            "Evaluating base LLM convergence reliably via held-out validation loss and bits-per-byte",
            "Understanding why neural embeddings eliminated n-gram combinatorial sparsity explosion",
        ],
        "common_mistakes": [
            "Comparing Perplexity scores directly across models trained with DIFFERENT tokenizers (e.g. 32k vs 128k BPE)",
            "Ignoring combinatorial explosion in tabular N-gram models beyond N = 4..5 context words",
        ],
        "learn": [
            ["Frame language modeling cleanly as sequential P(w_t | w_<t) factorizations", 1],
            ["Construct a transition count Bigram model and normalize rows into probabilities", 2],
            ["Observe why 1-token Bigram memory writes locally coherent nonsense", 4],
            ["Understand Bengio (2003) Neural LM concatenating fixed-window embeddings into an MLP", 5],
            ["Derive Perplexity = exp(mean NLL) cleanly as effective vocabulary branching factor", 7],
            ["Identify why raw Perplexity breaks comparisons across mismatched tokenizers", 8],
        ],
        "steps": [
            {
                "name": "Next token game",
                "tag": "CONCEPT",
                "title": "One unified probability game: factor sequence likelihood P(x_1..T)",
                "body": [
                    "By probability's chain rule, <code>P(w_1..w_T) = prod_t P(w_t | w_1..w_{t-1})</code>—reducing arbitrarily rich generation cleanly into next-token estimation."
                ],
                "key": "Chain-rule factorization works without approximation for any text length.",
                "stats": {},
            },
            {
                "name": "Bigram count",
                "tag": "CONCEPT",
                "title": "Simplest baseline: count how often token B directly follows token A",
                "body": [
                    "Fill a <code>V x V</code> tally table counting transitions across training text (add small Laplace smoothing so rare combos don't zero out cleanly)."
                ],
                "key": "Bigrams examine strictly 1 previous token—tiny memory yet zero syntax tracking.",
                "stats": {"ctx": "1 token"},
            },
            {
                "name": "Normalize rows",
                "tag": "MATH",
                "title": "Divide each row by its total sum into clean transition distributions",
                "body": [
                    "Row <code>\"New\"</code> learns strong probabilities toward <code>\"York\" (0.45), \"Mexico\" (0.12), \"Year\" (0.18)</code> summing nicely to 1.0."
                ],
                "key": "Every normalized matrix row represents a discrete conditional probability distribution.",
                "stats": {},
            },
            {
                "name": "Sample dice",
                "tag": "CODE",
                "title": "Autoregressive generation rolls weighted dice over rows",
                "body": [
                    "Pick seed token -> draw next token from row distribution -> jump to that token's row -> repeat!"
                ],
                "code": {
                    "language": "python",
                    "title": "bigram_count_sample.py",
                    "snippet": "import torch\n\n# P: (V, V) row-normalized transition table\ntok = 0\nout = [tok]\nfor _ in range(12):\n    tok = int(torch.multinomial(P[tok], num_samples=1).item())\n    out.append(tok)"
                },
                "key": "Notice how bigram generation produces local 2-word idioms while meandering aimlessly immediately.",
                "stats": {},
            },
            {
                "name": "Explosion wall",
                "tag": "PITFALL",
                "title": "Why extending raw count tables to 10 previous words explodes cleanly",
                "body": [
                    "A 10-token window over <code>50,000</code> words needs <code>50,000^10 ≈ 10^47</code> table rows—more than atoms in a planet! Almost every sequence never appeared verbatim in training!"
                ],
                "key": "Raw N-gram tables suffer curse of dimensionality cleanly—unable to share similarity between 'dog ran' and 'hound sprinted'.",
                "stats": {},
            },
            {
                "name": "Bengio MLP",
                "tag": "SYSTEM",
                "title": "Bengio (2003) Neural LM maps context words smoothly into continuous embeddings",
                "body": [
                    "Lookup embeddings for the previous <code>k = 5</code> tokens -> concatenate -> pass through hidden Tanh/ReLU MLP -> softmax over vocabulary! Now training on <code>\"The cat sat\"</code> naturally generalizes probability smoothly to unseen <code>\"The dog sat\"</code>!"
                ],
                "key": "Distributed embeddings cured N-gram sparsity cleanly—laying the exact foundation for GPT.",
                "stats": {"ctx": "Fixed k=5 -> T"},
            },
            {
                "name": "NLL loss",
                "tag": "MATH",
                "title": "Cross-entropy NLL grades how surprised the model was by truth",
                "body": [
                    "Compute average negative log probability assigned to actual true tokens: <code>NLL = -(1/T) sum_t log P(true_t | context)</code>. Assigning <code>0.5</code> gives 0.693 nats; <code>0.01</code> jumps painfully to 4.61 nats."
                ],
                "key": "Lower NLL means sharper, well-calibrated probabilistic prediction.",
                "stats": {"nll": "Mean -log P"},
            },
            {
                "name": "Perplexity",
                "tag": "MATH",
                "title": "Perplexity = exp(mean NLL): effective weighted uncertainty choices",
                "body": [
                    "Exponentiating cross-entropy restores intuitive vocabulary-equivalent units: <code>PPL = 15</code> means the model is roughly as uncertain per token as guessing uniformly among <code>15</code> equally likely choices (random over 50k vocab -> PPL = 50,000!)."
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "A language model achieves validation cross-entropy loss NLL = 2.3026 nats per token (where ln(10) ≈ 2.3026). What is its Perplexity?",
                    "options": ["10.0 (equivalent to choosing among ~10 equally plausible next tokens)", "2.30", "100.0", "0.10"],
                    "correct_index": 0,
                    "hint": "Recall Perplexity = exp(NLL) using natural base e!",
                    "explanation": "exp(ln(10)) = 10.0—lower Perplexity indicates higher confidence accuracy per token."
                },
                "key": "Every drop in validation cross-entropy cuts Perplexity exponentially!",
                "stats": {"ppl": "exp(NLL)"},
            },
            {
                "name": "Tokenizer trap",
                "tag": "PITFALL",
                "title": "CRITICAL: Perplexity is NOT comparable across different tokenizers!",
                "body": [
                    "Splitting words into tiny characters cuts uncertainty per character (~PPL 3) even for a terrible model, whereas giant subwords bundle rare endings (~PPL 25)!",
                    "Always compare mismatched tokenizers using normalized <code>Bits Per Byte (BPB)</code> over exact same UTF-8 character/byte corpus!"
                ],
                "interview": "Pointing out Bits Per Byte (BPB) vs raw token perplexity immediately signals deep practical pretraining experience.",
                "key": "Never compare PPL across distinct vocabularies—normalize cleanly by UTF-8 bytes (BPB).",
                "stats": {"trap": "Use BPB across tok"},
            },
            {
                "name": "Val loss rules",
                "tag": "RECAP",
                "title": "Validation loss beats intuition when developing architectures",
                "body": [
                    "Fixed N-gram -> Bengio continuous MLP -> Perplexity/BPB metric -> now scale context dynamically across entire prompts in `L048 Build a GPT`!"
                ],
                "key": "Track clean held-out validation NLL / BPB as your objective compass cleanly.",
                "stats": {},
            },
        ],
    },
    "build-a-gpt": {
        "summary": "Assemble a complete autoregressive GPT from scratch: embeddings + RoPE/positions, causal Pre-LN blocks, teacher-forced next-token shift, and exact shape tracing.",
        "family": "attention",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["shift", "Target x[1:]"], ["mask", "Triangular Mask"], ["params", "12 * L * d^2"], ["gpt2", "GPT-2 124M"]],
        "prerequisite_slugs": ["first-language-models-bigram-mlp-perplexity", "the-transformer-block"],
        "related_slugs": ["decoding-and-sampling", "positions-and-long-context-rope", "pretraining-at-scale-scaling-laws-distributed-training"],
        "practical_applications": [
            "Implementing clean nanoGPT-style models from scratch to master training, scaling, and inference",
            "Tracing exact batch-sequence-head tensor shapes without relying blindly on library wrappers",
        ],
        "common_mistakes": [
            "Forgetting to shift targets by 1 position (predicting input[t] from input[t] -> trivial 0 loss data leak!)",
            "Applying causal mask AFTER attention softmax or reshaping heads cleanly without transposing (B, H, T, d_k)",
        ],
        "learn": [
            ["Trace the full GPT forward data pipeline from integer IDs to vocab logits", 1],
            ["Combine token and position vectors cleanly at Layer 0", 2],
            ["Assemble stacked causal Pre-LN Attention + MLP residual blocks", 3],
            ["Apply lower-triangular causal masking to block future tokens cleanly", 4],
            ["Align shifted inputs x[:, :-1] cleanly against targets x[:, 1:] via teacher forcing", 5],
            ["Verify exact 124M GPT-2 parameter count from 12 * L * d^2 + V * d", 6],
        ],
        "steps": [
            {
                "name": "GPT spine",
                "tag": "SYSTEM",
                "title": "The whole GPT model traced in one clean sequential spine",
                "body": [
                    "Input IDs <code>(B, T)</code> -> Embeddings <code>(B, T, d)</code> -> <code>L</code> Pre-LN Transformer Blocks -> Final Norm -> Linear Head <code>(B, T, V)</code>."
                ],
                "key": "Notice every sequence position computes a next-token prediction in parallel during training.",
                "stats": {},
            },
            {
                "name": "Tok + Pos",
                "tag": "CONCEPT",
                "title": "Add token semantics + positional vectors cleanly",
                "body": [
                    "Lookup token table <code>E[idx]</code> and add learned positional vector (GPT-2) or apply RoPE inside Q/K projections cleanly (Llama/GPT-NeoX)."
                ],
                "key": "Layer 0 injects both token meaning and sequence position before mixing across heads.",
                "stats": {},
            },
            {
                "name": "Block stack",
                "tag": "SYSTEM",
                "title": "Inside each block: Pre-LN -> Causal Self-Attn -> Pre-LN -> MLP",
                "body": [
                    "Each residual addition accumulates cross-token reasoning + factual transforms directly into the shared <code>(B, T, d)</code> stream."
                ],
                "key": "Uniform block widths keep tensor shapes identical across all L layers.",
                "stats": {},
            },
            {
                "name": "Causal mask",
                "tag": "MATH",
                "title": "The causal mask is a clean lower-triangular attention gate",
                "body": [
                    "Add <code>-inf</code> to strict upper triangle <code>j &gt; i</code> BEFORE softmax so token 4 attends strictly to positions <code>0..4</code> without peeking at future words!"
                ],
                "key": "One lower-triangular mask lets ALL T sequence positions train simultaneously in parallel!",
                "stats": {"mask": "j <= i causal"},
            },
            {
                "name": "Norm & LM head",
                "tag": "MATH",
                "title": "Final Norm + linear vocabulary head emits (B, T, V) logits",
                "body": [
                    "Remember Pre-LN blocks leave the residual stream unnormalized—so a dedicated final <code>RMSNorm / LayerNorm</code> sits strictly BEFORE the linear output projection!"
                ],
                "key": "Skipping final norm before the LM head destabilizes output logit scales across deep layers.",
                "stats": {},
            },
            {
                "name": "Teacher force",
                "tag": "PITFALL",
                "title": "Teacher forcing: shift targets exactly one token to the right!",
                "body": [
                    "Feed <code>x = tokens[:, :-1]</code> -> supervise against <code>y = tokens[:, 1:]</code>. Never accidentally supervise token <code>t</code> with itself or validation loss collapses instantly to fake <code>0.00</code>!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "A student builds a GPT training loop using `logits = model(batch_ids)` and passes `F.cross_entropy(logits.view(-1, V), batch_ids.view(-1))` WITHOUT shifting targets right by 1. What happens immediately?",
                    "options": [
                        "Catastrophic target leak: position t attends directly to itself via causal mask (j <= t), driving loss trivially near 0 while generating total gibberish",
                        "PyTorch raises an automatic shape mismatch error on CrossEntropy",
                        "Attention turns completely bidirectional cleanly",
                        "Perplexity shoots up to infinity permanently"
                    ],
                    "correct_index": 0,
                    "hint": "Causal mask allows position t to look at key t (diagonal is allowed!).",
                    "explanation": "With causal attention j <= t, position t sees token_t! You must feed inputs[:, :-1] predicting targets[:, 1:] cleanly."
                },
                "key": "Shifted inputs/targets train T simultaneous next-token tasks inside every sequence chunk cleanly.",
                "stats": {"shift": "x[:-1] -> y[1:]"},
            },
            {
                "name": "Count 12*L*d^2",
                "tag": "MATH",
                "title": "Counting parameters precisely: ~12 · L · d² + V · d",
                "body": [
                    "Plug in GPT-2 Small (<code>L=12, d=768, V=50257</code>): blocks = <code>12 * 12 * 768^2 ≈ 84.9M</code> + tied embeddings <code>50257 * 768 ≈ 38.6M</code> -> exact total <code>~124M parameters</code>!"
                ],
                "key": "You can compute any GPT model parameter footprint mentally within 5% accuracy.",
                "stats": {"params": "124M (GPT-2 S)"},
            },
            {
                "name": "Train loop",
                "tag": "CODE",
                "title": "Complete minimal GPT training loop in clean PyTorch",
                "body": [
                    "Flatten <code>(B, T, V) -> (B*T, V)</code> directly into <code>F.cross_entropy</code>, run backward with BF16 autocast, clip grads at 1.0, step AdamW!"
                ],
                "code": {
                    "language": "python",
                    "title": "gpt_forward_loss.py",
                    "snippet": "import torch.nn.functional as F\n\ndef gpt_loss(model, tok_ids):\n    x, y = tok_ids[:, :-1], tok_ids[:, 1:]\n    logits = model(x)  # (B, T-1, V)\n    return F.cross_entropy(logits.reshape(-1, logits.size(-1)), y.reshape(-1))"
                },
                "key": "Simple clean code + clean tokenized shards train legitimate language models directly.",
                "stats": {},
            },
            {
                "name": "Shape trace",
                "tag": "SYSTEM",
                "title": "Trace one pass shape-by-shape: (B, T) -> (B, H, T, d_k) -> (B, T, V)",
                "body": [
                    "<code>(4, 1024)</code> -> embed <code>(4, 1024, 768)</code> -> split 12 heads <code>(4, 12, 1024, 64)</code> -> attention scores <code>(4, 12, 1024, 1024)</code> -> merge <code>(4, 1024, 768)</code> -> vocab head <code>(4, 1024, 50257)</code>."
                ],
                "key": "Verify multi-head transpose axes (B, T, H, dk) <-> (B, H, T, dk) cleanly every time.",
                "stats": {},
            },
            {
                "name": "GPT-2 real",
                "tag": "RECAP",
                "title": "From minimal GPT-2 Small cleanly up to modern open-weight LLMs",
                "body": [
                    "Notice modern Llama/Mistral/Gemma share almost this IDENTICAL loop—upgrading strictly LayerNorm->RMSNorm, learned pos->RoPE, ReLU/GELU->SwiGLU, and MHA->GQA (`L051`, `L065`)!"
                ],
                "key": "Building GPT-2 from scratch proves you understand 90% of frontier LLM architecture directly.",
                "stats": {"gpt2": "12L, 12H, d=768"},
            },
        ],
    },
    "decoding-and-sampling": {
        "summary": "Transform raw vocabulary logits into fluent, grounded outputs via greedy vs multinomial sampling, temperature, top-k, top-p, min-p, repetition penalties, and beam search.",
        "family": "prob",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["temp", "Temp T"], ["topk", "Top-K"], ["topp", "Nucleus Top-P"], ["beam", "Beam Search"]],
        "prerequisite_slugs": ["build-a-gpt"],
        "related_slugs": ["how-chatgpt-answers-you", "speculative-decoding", "evaluating-llms"],
        "practical_applications": [
            "Picking T=0.0..0.2 for deterministic tool/SQL code vs T=0.7, min_p/top_p for creative prose",
            "Tuning constrained structured JSON output grammars during serving",
        ],
        "common_mistakes": [
            "Using greedy argmax or high-beam search on open-ended dialogue—causing sterile looping repetitions",
            "Assuming temperature=0 guarantees 100% bit-identical cross-GPU outputs despite non-associative parallel FP reduction!",
        ],
        "learn": [
            ["Explain logits vs calibrated probabilities after softmax normalization", 1],
            ["Contrast deterministic greedy argmax against stochastic multinomial sampling", 2],
            ["Shape distribution peakiness cleanly via temperature scaling z / T", 3],
            ["Truncate garbage tail tokens via Top-K vs adaptive Top-P (Nucleus) and Min-P", 4],
            ["Apply frequency/presence penalties safely without corrupting syntax words", 5],
            ["Contrast beam search (translation/ASR) vs sampling (chat) and explain T=0 jitter", 6],
        ],
        "steps": [
            {
                "name": "Raw logits",
                "tag": "CONCEPT",
                "title": "The model outputs unnormalized real logits z, never words directly",
                "body": [
                    "Step-final vector hits <code>LM Head</code> yielding <code>100k+</code> unnormalized scores ranging cleanly from <code>-15</code> to <code>+25</code>."
                ],
                "key": "Decoding strategy turns that massive score array into concrete chosen tokens.",
                "stats": {},
            },
            {
                "name": "Softmax",
                "tag": "MATH",
                "title": "Softmax converts logits smoothly into valid probabilities summing to 1",
                "body": [
                    "<code>p_i = exp(z_i / T) / sum_j exp(z_j / T)</code> amplifies winners exponentially while staying strictly positive."
                ],
                "key": "Always subtract max(z) first numerically before exponentiating.",
                "stats": {},
            },
            {
                "name": "Greedy vs Sample",
                "tag": "CONCEPT",
                "title": "Argmax picks the single top favorite; sampling rolls weighted dice",
                "body": [
                    "Greedy decoding picks <code>argmax</code> at every step—great for deterministic JSON/code extraction, yet often gets trapped in stale boring loops on creative writing!"
                ],
                "key": "Locally optimal step-by-step picks rarely maximize global narrative richness.",
                "stats": {},
            },
            {
                "name": "Temperature",
                "tag": "MATH",
                "title": "Temperature T sharpens (T < 1) or flattens (T > 1) probabilities",
                "body": [
                    "Divide logits by <code>T</code> before softmax: <code>T = 0.2</code> concentrates nearly 99% probability onto top-1/2 tokens; <code>T = 1.5</code> elevates distant tail tokens dangerously toward incoherent gibberish."
                ],
                "key": "Keep T around 0.0–0.2 for factual coding/math, 0.6–0.8 for creative dialogue.",
                "stats": {"temp": "z / T"},
            },
            {
                "name": "Top-K & Top-P",
                "tag": "SYSTEM",
                "title": "Truncate unlikely hallucination tails cleanly via Top-K & Top-P",
                "body": [
                    "Summed across 100,000 tiny junk words, long tail noise carries ~2% combined gamble risk! <code>Top-K</code> keeps fixed K=40 winners; <code>Top-P (Nucleus)</code> keeps dynamically just enough sorted winners until cumulative probability clears <code>p = 0.90</code>!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does adaptive Nucleus (top-p = 0.9) often outperform fixed top-k = 40 across varied sentence positions?",
                    "options": [
                        "At unambiguous blanks ('San Francisco is in the state of ___'), top-p narrows to ~1–2 sensible tokens whereas fixed top-k=40 keeps 38 random nonsense tails",
                        "Top-p sorts tokens alphabetically cleanly",
                        "Top-p removes softmax normalization overhead",
                        "Top-p restricts vocabulary strictly to lowercase letters"
                    ],
                    "correct_index": 0,
                    "hint": "Compare high-confidence peaked distributions vs flat uncertain brainstorm blanks!",
                    "explanation": "Nucleus top-p dynamically shrinks candidate pool on crisp factual completions and widens gracefully when dozens of continuations remain plausible."
                },
                "key": "Top-P adapts dynamically to uncertainty; Top-K stays rigidly blind to peakedness.",
                "stats": {"topk": "Fixed K", "topp": "Adaptive P=0.9"},
            },
            {
                "name": "Min-P & Repeat",
                "tag": "VARIANT",
                "title": "Min-P scales dynamically from max probability + repetition penalties",
                "body": [
                    "<code>Min-P</code> discards any token below <code>min_p * p_max</code> cleanly (e.g. <code>0.05 * 0.80 = 0.04</code> floor)—surviving even at high temperatures! Mild presence/frequency penalties nudge away from phrase loops."
                ],
                "code": {
                    "language": "python",
                    "title": "min_p_and_top_p_filter.py",
                    "snippet": "import torch\n\ndef filter_min_p(logits: torch.Tensor, min_p: float = 0.05) -> torch.Tensor:\n    probs = torch.softmax(logits, dim=-1)\n    max_p = probs.max(dim=-1, keepdim=True).values\n    keep = probs >= (min_p * max_p)\n    return logits.masked_fill(~keep, float(\"-inf\"))"
                },
                "key": "Apply gentle repetition penalties carefully—harsh penalties break valid repeated keywords like variable names!",
                "stats": {},
            },
            {
                "name": "Beam search",
                "tag": "SYSTEM",
                "title": "Beam search tracks top-B cumulative full sequences simultaneously",
                "body": [
                    "Useful for constrained ASR speech or crisp short machine translation where maximizing exact overall joint log-probability wins; hurts open-ended chat by preferring bland safe boilerplate!"
                ],
                "key": "Beam search shines on bounded translation/transcription; sampling rules creative chat.",
                "stats": {"beam": "ASR / MT"},
            },
            {
                "name": "Stop loop",
                "tag": "SYSTEM",
                "title": "Stream tokens autoregressively until EOS or stop sequences",
                "body": [
                    "Stop cleanly upon emitting special <code>EOS</code> ID, custom JSON closing brace/stop string, or max token budget—and keep streaming tokens via SSE cleanly for low perceived latency."
                ],
                "key": "Always enforce max_tokens caps so runaway generation cannot stall server workers.",
                "stats": {},
            },
            {
                "name": "T=0 jitter",
                "tag": "PITFALL",
                "title": "Why even Temperature = 0 isn't strictly deterministic across MoE / batches!",
                "body": [
                    "Floating-point addition is NOT associative: changing active dynamic server batch sizes shifts GPU reduction trees microscopically—flipping hairline near-tie argmax winners (or sparse MoE router thresholds) even at T=0!"
                ],
                "interview": "Explaining non-associative FP addition & variable batching as the root of T=0 API non-determinism impresses infra interviewers.",
                "key": "Pin fixed batching or seed + deterministic kernels if strict reproducibility is mandatory.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Every decoding knob summarized cleanly",
                "body": [
                    "Temperature scales flatness; Top-P / Min-P prune crazy tails dynamically; repetition penalty breaks loops; Beam fits deterministic sequence translations."
                ],
                "key": "Right decoding settings squeeze substantial accuracy gains from frozen weights at zero training cost.",
                "stats": {},
            },
        ],
    },
    "positions-and-long-context-rope": {
        "summary": "Solve permutation-blind self-attention with Rotary Position Embeddings (RoPE), prove relative distance invariance, extend context via YaRN/NTK scaling, and understand lost-in-the-middle effects.",
        "family": "attention",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["sin", "Absolute Pos"], ["rope", "2D Rotation"], ["ext", "YaRN / NTK"], ["ctx", "Long Context"]],
        "prerequisite_slugs": ["attention", "build-a-gpt"],
        "related_slugs": ["efficient-attention-flash-gqa", "kv-cache-paging-batching-and-scheduling"],
        "practical_applications": [
            "Extending pretrained 4k–8k open LLMs cleanly to 128k–1M context via RoPE base tuning & YaRN",
            "Debugging long-context 'lost in the middle' prompt placement failures in RAG pipelines",
        ],
        "common_mistakes": [
            "Feeding raw 64k prompts directly into a 4k-RoPE LLM—unseen fast rotation angles scramble attention",
            "Placing critical RAG facts silently in the middle of a 50k prompt without testing needle-in-a-haystack recall",
        ],
        "learn": [
            ["Prove why unpositioned Self-Attention treats prompts as order-free sets", 1],
            ["Contrast Layer-0 absolute positional additions against relative offsets", 2],
            ["Explain Rotary Position Embeddings (RoPE) rotating Q/K pairs cleanly by m*theta", 3],
            ["Show why rotating Q by m and K by n makes dot product depend solely on (m - n)", 4],
            ["Compare fast high-frequency local dims vs slow long-wavelength dims in RoPE", 5],
            ["Stretch context lengths safely via PI / NTK-aware / YaRN frequency scaling", 7],
        ],
        "steps": [
            {
                "name": "Order blind",
                "tag": "PROBLEM",
                "title": "Without position signals, Attention is completely permutation-blind",
                "body": [
                    "Every matrix row computes identical unordered set averages unless tokens know WHERE they stand!"
                ],
                "key": "Position encodings break attention symmetry cleanly.",
                "stats": {},
            },
            {
                "name": "Absolute pos",
                "tag": "CONCEPT",
                "title": "Layer-0 learned or sinusoidal position tables mark absolute slots",
                "body": [
                    "GPT-2 adds learned vectors <code>P[0..T-1]</code> directly at Layer 0—simple cleanly, yet breaks immediately past <code>max_pos = 1024</code> where table rows don't exist!"
                ],
                "key": "Absolute fixed tables cannot extrapolate cleanly beyond training lengths.",
                "stats": {"sin": "Layer-0 Add"},
            },
            {
                "name": "Relative offset",
                "tag": "INTUITION",
                "title": "Syntax & attention depend on relative gap (m - n), not absolute index",
                "body": [
                    "Whether an adjective precedes a noun at position <code>(4, 5)</code> or <code>(5004, 5005)</code>, the relative offset is identical (<code>+1</code>)!"
                ],
                "key": "Encoding relative offset generalizes cleanly across shifted sentences.",
                "stats": {},
            },
            {
                "name": "RoPE rotation",
                "tag": "MATH",
                "title": "RoPE splits vectors into 2D pairs rotated proportionally to position m",
                "body": [
                    "Partition <code>Q</code> and <code>K</code> vectors (never Value <code>V</code>!) into 2D pairs and rotate pair <code>i</code> at token index <code>m</code> by angle <code>m * theta_i</code> using clean sine/cosine arithmetic."
                ],
                "key": "Rotating vectors preserves exact norms cleanly while encoding position in phase angles.",
                "stats": {"rope": "Rotate Q & K"},
            },
            {
                "name": "Relative dot",
                "tag": "MATH",
                "title": "Magic of rotation: dot(R_m q, R_n k) depends ONLY on gap (m - n)!",
                "body": [
                    "Rotating <code>q</code> forward by <code>m*theta</code> and <code>k</code> forward by <code>n*theta</code> makes their inner dot angle depend purely on <code>(m - n) * theta</code>—combining absolute position ease with exact relative attention scores!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does RoPE rotate ONLY Query (Q) and Key (K) vectors rather than adding fixed position vectors to Value (V) vectors?",
                    "options": [
                        "Rotating Q and K inside every attention layer makes Q_m · K_n depend purely on relative distance (m - n) without polluting Value content vectors",
                        "Value vectors are strictly binary 0/1 masks",
                        "Rotating V doubles the vocabulary size",
                        "GPUs cannot rotate odd-indexed dimensions"
                    ],
                    "correct_index": 0,
                    "hint": "Recall R(m)^T R(n) = R(n - m) in linear algebra cleanly!",
                    "explanation": "Orthogonal rotation matrices satisfy R(m)^T R(n) = R(n - m), turning Q·K attention scores into exact functions of relative token distance."
                },
                "key": "Q/K orthogonal rotation yields pure relative-distance awareness automatically across every layer.",
                "stats": {},
            },
            {
                "name": "Multi-freq clock",
                "tag": "CONCEPT",
                "title": "Fast-spinning clocks track local neighbors; slow waves span 100k tokens",
                "body": [
                    "Like second/minute/hour hands on a clock, high-frequency pairs resolve exact word adjacency (<code>m-n = 1</code>) while exponentially slower frequencies (<code>10,000^-2i/d</code> or Llama-3 base <code>500,000</code>) track broad long-range spans cleanly."
                ],
                "key": "Geometric frequency bands span local syntax to book-length discourse simultaneously.",
                "stats": {},
            },
            {
                "name": "Length collapse",
                "tag": "PITFALL",
                "title": "Beyond trained context limit, unseen angles crash Perplexity",
                "body": [
                    "Feed 16k tokens into a model trained strictly on 4k -> slow dimensions rotate into untested out-of-distribution angles, collapsing outputs rapidly."
                ],
                "key": "Raw RoPE does NOT extrapolate freely without frequency adjustment + brief fine-tuning.",
                "stats": {},
            },
            {
                "name": "NTK & YaRN",
                "tag": "CODE",
                "title": "Stretch angles cleanly via Position Interpolation, NTK base, and YaRN",
                "body": [
                    "Naive linear compression crowds local clocks together; <code>NTK-aware / YaRN</code> splits bands intelligently—preserving crisp fast local hands while gently scaling slow long-range hands alongside higher RoPE base (<code>500k–1M</code>)!"
                ],
                "code": {
                    "language": "python",
                    "title": "rope_apply_2d.py",
                    "snippet": "import torch\n\ndef apply_rope(x, cos, sin):\n    # x shape: (B, H, T, d_k), cos/sin: (1, 1, T, d_k//2)\n    x1, x2 = x[..., ::2], x[..., 1::2]\n    out1 = x1 * cos - x2 * sin\n    out2 = x1 * sin + x2 * cos\n    return torch.stack((out1, out2), dim=-1).flatten(-2)"
                },
                "key": "YaRN + increased RoPE theta_base unlocks 128k+ contexts cheaply with tiny continued pretraining.",
                "stats": {"ext": "YaRN / Base 500k"},
            },
            {
                "name": "Lost in middle",
                "tag": "DIAGNOSIS",
                "title": "Beware quadratic cost and 'lost in the middle' U-shaped recall",
                "body": [
                    "Even when 128k tokens technically fit, empirical recall often peaks at prompt start (primacy) & end (recency) while sagging across buried middle evidence—verify with multi-needle retrieval tests!"
                ],
                "key": "Put critical system rules and top retrieved evidence near the edges when contexts stretch huge.",
                "stats": {"ctx": "U-shaped recall"},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Position encodings compared cleanly",
                "body": [
                    "Learned/Sinusoidal (fixed max_len) vs ALiBi linear bias (great extrapolation, weak very-long accuracy) vs RoPE + YaRN (universal frontier default)."
                ],
                "key": "RoPE + YaRN provides clean relative awareness and practical 128k–1M+ scaling cleanly.",
                "stats": {},
            },
        ],
    },
    "efficient-attention-flash-gqa": {
        "summary": "Break Attention's HBM memory-bandwidth bottleneck via tiled online-softmax FlashAttention, and slash decode KV caches cleanly using Grouped-Query Attention (GQA).",
        "family": "gpu",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["hbm", "HBM Reads"], ["tile", "SRAM Online"], ["gqa", "GQA KV Save"], ["exact", "Mathematically Exact"]],
        "prerequisite_slugs": ["positions-and-long-context-rope", "distillation-pruning-and-numerical-stability"],
        "related_slugs": ["kv-cache-paging-batching-and-scheduling", "attention-kernels-and-triton"],
        "practical_applications": [
            "Using PyTorch F.scaled_dot_product_attention / FlashAttention-2/3 to train 8x longer sequences",
            "Serving Llama-3 70B & Mistral 7B with 8x smaller KV caches via GQA",
        ],
        "common_mistakes": [
            "Assuming FlashAttention is an approximation—actually it is 100% mathematically identical to naive attention!",
            "Confusing FlashAttention (cuts O(T^2) HBM activation memory during training/prefill) with GQA (shrinks per-token O(T) KV cache during decode)",
        ],
        "learn": [
            ["Explain why standard attention wastes massive memory writing (T x T) matrices to HBM", 1],
            ["Separate Tensor Core FLOPs vs HBM-SRAM memory bandwidth ceilings cleanly", 2],
            ["Tile Q, K, V blocks cleanly inside tiny ultra-fast on-chip GPU SRAM", 3],
            ["Maintain running max m and denominator l cleanly via Online Softmax rescaling", 4],
            ["Prove FlashAttention computes exact unapproximated gradients in O(T) RAM", 6],
            ["Contrast MHA, MQA, and GQA KV head sharing savings cleanly", 7],
        ],
        "steps": [
            {
                "name": "T x T wall",
                "tag": "PROBLEM",
                "title": "Naive Attention allocates gigantic (T x T) score & dropout grids in HBM",
                "body": [
                    "At <code>T = 32,768</code> tokens across 32 heads, a single layer's intermediate <code>(T, T)</code> matrix swallows tens of gigabytes in slow off-chip HBM!"
                ],
                "key": "Standard attention's bottleneck is storing and shuffling giant intermediate matrices—not matrix FLOPs!",
                "stats": {},
            },
            {
                "name": "IO bound",
                "tag": "SYSTEM",
                "title": "The true bottleneck: HBM (~2–3 TB/s) vs on-chip SRAM (~20+ TB/s)",
                "body": [
                    "GPU compute FLOPs outrun HBM DRAM memory bandwidth by 100x+! Naive attention bounces between cores and HBM three separate times (<code>write QK^T -> read & write softmax -> read & dot V</code>), leaving Tensor Cores idle 90% of the time!"
                ],
                "key": "Speed comes from minimizing slow HBM round-trips (IO-awareness), even if performing slightly more FLOPs inside SRAM.",
                "stats": {"hbm": "Eliminate T^2 HBM"},
            },
            {
                "name": "SRAM Tiling",
                "tag": "CONCEPT",
                "title": "Load small K_j, V_j blocks directly into ultra-fast on-chip SRAM",
                "body": [
                    "Instead of materializing the giant full <code>(T, T)</code> grid in HBM, FlashAttention keeps chunks of <code>Q_i</code>, <code>K_j</code>, and <code>V_j</code> (e.g., 128 tokens at a time) purely inside fast on-chip shared SRAM, accumulating output blocks cleanly!"
                ],
                "key": "Never allocate the full T x T score or softmax tensor in global GPU RAM.",
                "stats": {"tile": "128x128 tiles"},
            },
            {
                "name": "Online Softmax",
                "tag": "MATH",
                "title": "Compute exact Softmax tile-by-tile cleanly without peeking ahead",
                "body": [
                    "Wait—doesn't softmax denominator need the sum across ALL keys <code>1..T</code>? Maintain running local max <code>m</code> and running normalizer <code>l</code>! Whenever tile <code>j+1</code> exposes a bigger max <code>m_new</code>, rescale previous accumulated outputs cleanly by <code>exp(m_old - m_new)</code>!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "How does FlashAttention drastically speed up Attention AND cut peak memory from O(T^2) to O(T) without using any sparse or low-rank approximation?",
                    "options": [
                        "It tiles Q, K, V blocks into fast on-chip SRAM and updates running exact softmax normalizers (online softmax), never writing the T x T score matrix to HBM",
                        "It zeros out every attention score beyond window size 128",
                        "It replaces softmax cleanly with linear ReLU",
                        "It compresses weights down to 1-bit binary vectors"
                    ],
                    "correct_index": 0,
                    "hint": "Notice SRAM speed vs HBM IO, plus exact online max/denominator rescaling.",
                    "explanation": "Online softmax rescaling fuses QK^T, softmax, and @ V cleanly inside fast SRAM tiles, returning exact unapproximated math in O(T) memory."
                },
                "key": "Online softmax makes tiled streaming across blocks mathematically lossless.",
                "stats": {},
            },
            {
                "name": "Small example",
                "tag": "MATH",
                "title": "Check online rescaling with two 2-element blocks",
                "body": [
                    "Block 1 sees <code>[1, 3]</code> (m=3). Block 2 discovers larger logit <code>5</code> (m_new=5). Multiplying Block-1 weighted partial sum by <code>exp(3 - 5)</code> converts exact old exponents directly to base 5 cleanly!"
                ],
                "key": "Exact arithmetic identity holds across arbitrary block sizes.",
                "stats": {},
            },
            {
                "name": "Exact backward",
                "tag": "SYSTEM",
                "title": "Recompute attention inside SRAM on backward cleanly—saving GBs",
                "body": [
                    "Remember activation memory (`L035`)? Saving ONLY running scalar log-sum-exp stats <code>(L_i)</code> per row lets backward quickly re-tile SRAM without storing gigabytes of <code>(T, T)</code> dropout/softmax matrices—making FlashAttention both 2–4x faster AND exact!"
                ],
                "key": "Recomputing cheap softmax inside fast SRAM beats reading giant stored attention matrices back from HBM.",
                "stats": {"exact": "Zero approx"},
            },
            {
                "name": "MHA -> GQA",
                "tag": "SYSTEM",
                "title": "Share K and V heads cleanly across Query groups (GQA & MQA)",
                "body": [
                    "During autoregressive decode, loading every token's stored K & V vectors dominates memory! Standard <code>MHA</code> stores <code>32</code> K/V heads for 32 Query heads; <code>MQA</code> collapses to 1 shared KV head (quality dip); <code>GQA</code> groups e.g. <code>4</code> Queries per shared KV head (8 KV heads total) cleanly!"
                ],
                "code": {
                    "language": "python",
                    "title": "pytorch_sdpa_and_gqa.py",
                    "snippet": "import torch, torch.nn.functional as F\n\n# Modern PyTorch native FlashAttention + GQA support:\n# q: (B, H_q=32, T, d), k/v: (B, H_kv=8, T, d)\nout = F.scaled_dot_product_attention(q, k, v, is_causal=True, enable_gqa=True)"
                },
                "key": "Grouped-Query Attention slashes KV cache size & decode bandwidth 4x–8x with almost zero quality loss.",
                "stats": {"gqa": "4x-8x KV shrink"},
            },
            {
                "name": "GQA numbers",
                "tag": "MATH",
                "title": "Quantifying GQA savings: Llama-3 70B shrinks KV cache 8x!",
                "body": [
                    "With 64 Query heads and 8 KV heads (8x group ratio), a 128k context drops from crushing hundreds of gigabytes of KV state down to an 8x leaner footprint—unlocking 8x larger serving concurrency cleanly!"
                ],
                "key": "Always enable enable_gqa=True / native SDPA in modern PyTorch instead of manual Q@K^T.",
                "stats": {},
            },
            {
                "name": "MLA & Sliding",
                "tag": "VARIANT",
                "title": "Sliding Windows, DeepSeek MLA low-rank KV, and Linear Attention",
                "body": [
                    "Mistral mixes local 4k sliding windows cleanly; DeepSeek Multi-Head Latent Attention (<code>MLA</code>) projects K/V down into a tiny shared compressed latent vector cleanly compressing KV memory even past GQA!"
                ],
                "key": "Compression + IO tiling together conquered Attention's training and serving walls.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "FlashAttention & GQA interview takeaways",
                "body": [
                    "FlashAttention fixes prefill/training quadratic HBM IO via SRAM online softmax; GQA/MLA fixes decode linear KV cache bloat by sharing/compressing K and V!"
                ],
                "interview": "Never confuse what FlashAttention speeds up (HBM memory IO, NOT O(T^2) FLOP count!) vs GQA (KV cache size).",
                "stats": {},
            },
        ],
    },
    "state-space-models-mamba": {
        "summary": "Explore State Space Models (SSMs) from fixed LTI recurrences and FFT parallel convolutions up to Mamba's input-selective hardware scans and hybrid attention.",
        "family": "neural",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["state", "Fixed State"], ["train", "Parallel Scan"], ["sel", "Input Selective"], ["hyb", "Jamba/Hybrid"]],
        "prerequisite_slugs": ["rnns-lstms-and-grus", "efficient-attention-flash-gqa"],
        "related_slugs": ["attention", "frontier-architectures"],
        "practical_applications": [
            "Ultra-long 1M-token genomics, audio, and streaming telemetry with O(1) constant memory per decoded token",
            "Hybrid Transformers (Jamba, Nemotron-H, Zamba) blending fast SSM blocks with surgical Attention layers",
        ],
        "common_mistakes": [
            "Expecting pure constant-state SSMs to match full KV-cache Attention cleanly on exact arbitrary associative recall / copying",
            "Skipping parallel associative scan / hardware kernel fusion -> causing Mamba loops to crawl like naive Python RNNs",
        ],
        "learn": [
            ["Contrast expanding KV caches (Attention) vs fixed-size compressed states (SSM)", 1],
            ["Write continuous/discretized linear recurrence h_t = A h_{t-1} + B x_t", 2],
            ["Unroll fixed LTI recurrences cleanly into parallel global convolutions during training", 3],
            ["Explain why constant A/B weights fail content-based gating (Copying problem)", 4],
            ["Introduce input-dependent selective parameters (Delta, B, C) in Mamba", 5],
            ["Explain why Hybrid SSM + Attention blocks recover lossless recall cleanly", 8],
        ],
        "steps": [
            {
                "name": "Store vs compress",
                "tag": "PROBLEM",
                "title": "Remember every past token cleanly (KV cache) vs compress into fixed RAM?",
                "body": [
                    "Attention caches every past key/value—accurate recall yet memory grows linearly <code>O(T)</code> forever! Can we recover RNN-like <code>O(1)</code> constant state memory WITH parallel GPU training speed?"
                ],
                "key": "State Space Models trade exact unbounded history tables for compact fixed-state compression.",
                "stats": {"state": "O(1) decode RAM"},
            },
            {
                "name": "Linear recurrence",
                "tag": "MATH",
                "title": "Discretized State Space update: h_t = A_bar h_{t-1} + B_bar x_t",
                "body": [
                    "Drawing cleanly from classic control theory, project inputs smoothly into fixed hidden matrix state <code>h_t</code> and emit <code>y_t = C h_t</code>."
                ],
                "key": "Step-by-step decode reads only constant h_{t-1}—zero growing KV cache!",
                "stats": {},
            },
            {
                "name": "Global conv",
                "tag": "SYSTEM",
                "title": "Constant weights let linear recurrences unroll into fast FFT convolutions!",
                "body": [
                    "When <code>A, B, C</code> don't change across timesteps (Linear Time-Invariant), training unrolls directly into one global 1D convolution computed across entire 64k sequences cleanly via FFT in <code>O(T log T)</code>!"
                ],
                "key": "Linearity unlocks parallel training without stepping token-by-token like old tanh RNNs.",
                "stats": {},
            },
            {
                "name": "Selection gap",
                "tag": "PITFALL",
                "title": "Fixed LTI matrices cannot dynamically pick WHAT to remember vs forget!",
                "body": [
                    "If <code>A</code> and <code>B</code> stay identical on every token, the model compresses filler noise (<code>\"uhh\"</code>) with the same weight as critical entity names—failing selective copying tasks badly!"
                ],
                "key": "Content-aware reasoning needs input-dependent gating cleanly inside state transitions.",
                "stats": {},
            },
            {
                "name": "Mamba select",
                "tag": "SYSTEM",
                "title": "Mamba lets input x_t choose step size Delta, B, and C dynamically!",
                "body": [
                    "Compute <code>Delta(x_t), B(x_t), C(x_t)</code> from each token! Large <code>Delta</code> overrides old memory with urgent facts cleanly; tiny <code>Delta</code> holds state untouched past irrelevant chatter—recovering LSTM-like selective gating inside linear recurrence!"
                ],
                "key": "Input-dependent parameters break global FFT convolution—requiring fast parallel prefix scans instead!",
                "stats": {"sel": "Input Delta(x_t)"},
            },
            {
                "name": "Parallel scan",
                "tag": "CODE",
                "title": "Selective + fast: associative parallel scan cleanly inside GPU SRAM",
                "body": [
                    "Because linear matrix composition is mathematically associative, a tree reduction computes ALL <code>T</code> selective states simultaneously in <code>O(log T)</code> depth—implemented inside fused CUDA kernels keeping <code>h_t</code> purely inside fast SRAM!"
                ],
                "code": {
                    "language": "python",
                    "title": "selective_ssm_recurrence.py",
                    "snippet": "import torch\n\ndef selective_scan_ref(x, dt, A_log, B, C):\n    # x, dt: (B_sz, T, D); A_log: (D, N); B, C: (B_sz, T, N)\n    A = -torch.exp(A_log)\n    h = torch.zeros(x.size(0), x.size(2), A.size(1), device=x.device)\n    outs = []\n    for t in range(x.size(1)):\n        dA = torch.exp(dt[:, t, :, None] * A[None, :, :])\n        h = dA * h + (dt[:, t, :, None] * x[:, t, :, None]) * B[:, t, None, :]\n        outs.append((h * C[:, t, None, :]).sum(-1))\n    return torch.stack(outs, dim=1)"
                },
                "key": "Fusing discretized expansion directly inside SRAM makes Mamba hardware-fast (~O(T) compute!).",
                "stats": {"train": "Associative Scan"},
            },
            {
                "name": "Mamba block",
                "tag": "SYSTEM",
                "title": "One clean Mamba / Mamba-2 block replaces Attention + MLP seamlessly",
                "body": [
                    "Wrap causal depthwise 1D conv + selective SSM + gated SiLU skip projection inside familiar Pre-LN residual blocks (Mamba-2 links directly to structured state space duality SSD using Tensor Core matmuls!)."
                ],
                "key": "Linear complexity in T drops multi-million token training/inference memory drastically.",
                "stats": {},
            },
            {
                "name": "Copying wall",
                "tag": "PITFALL",
                "title": "What Mamba gives up: lossy fixed-state recall on exact verbatim copying",
                "body": [
                    "Compressing a 100k-token phone book into a finite 64KB matrix eventually loses exact verbatim key-value retrieval compared to an untouched KV cache (`L051`)!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why do frontier long-context systems like Jamba / Zamba combine Mamba SSM layers with occasional standard Attention layers instead of using pure Mamba everywhere?",
                    "options": [
                        "Mamba provides ultra-fast O(T) linear throughput & O(1) memory, while periodic Attention layers restore exact verbatim KV needle-in-a-haystack lookup cleanly",
                        "Pure Mamba cannot output English vocabulary IDs",
                        "Attention shrinks GPU VRAM below Mamba",
                        "Mixing them turns training loss strictly negative"
                    ],
                    "correct_index": 0,
                    "hint": "Think compressed fixed state vs exact cached past K/V lookup.",
                    "explanation": "Hybrid ratios (e.g., 6 Mamba blocks : 1 Attention block) harvest 85% KV cache savings without losing exact long-range copying accuracy."
                },
                "key": "No compressed fixed memory beats explicit cached lookup cleanly on dense arbitrary retrieval.",
                "stats": {},
            },
            {
                "name": "Hybrid",
                "tag": "SYSTEM",
                "title": "Hybrid SSM + Attention wins both latency and exact recall",
                "body": [
                    "Using 1 Attention block per 6–7 Mamba blocks keeps KV cache tiny while matching full Attention cleanly across needle-in-a-haystack benchmarks."
                ],
                "stats": {"hyb": "6 SSM : 1 Attn"},
                "key": "Hybrids currently lead practical long-context linear-time sequence models cleanly.",
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "SSMs vs Attention tradeoffs cleanly",
                "body": [
                    "Fixed O(1) state memory & O(T) scan -> Selective Mamba gating -> Hybrid Attention rescue for lossless verbatim recall."
                ],
                "key": "Understand both compressed states and exact caches to design modern long-context architectures.",
                "stats": {},
            },
        ],
    },
    "mixture-of-experts": {
        "summary": "Scale model parameter knowledge cleanly without exploding FLOPs per token using Sparse Mixture-of-Experts (MoE), top-k routers, and fine-grained shared experts.",
        "family": "neural",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["tot", "Total Params"], ["act", "Active FLOPs"], ["rout", "Top-K Router"], ["sh", "Shared Experts"]],
        "prerequisite_slugs": ["the-transformer-block"],
        "related_slugs": ["training-and-serving-moe", "pretraining-at-scale-scaling-laws-distributed-training"],
        "practical_applications": [
            "Powering frontier sparse LLMs (Mixtral 8x7B, DeepSeek-V3 671B/37B, Qwen-MoE, GPT-4 class architectures)",
            "Decoupling total factual memory capacity cleanly from per-token inference latency",
        ],
        "common_mistakes": [
            "Assuming total parameters dictate compute speed—MoE latency tracks *active* parameters per token while memory tracks *total* weights",
            "Replacing Attention with MoE blindly—MoE usually replaces the heavy 2/3-weight FFN MLP while keeping Attention dense (or MLA)!",
        ],
        "learn": [
            ["Explain why dense Transformers pay full weight compute on every single token", 1],
            ["Design an MoE layer swapping dense FFN with N expert MLPs plus a learned router", 2],
            ["Compute top-k softmax router gating weights across tokens cleanly", 3],
            ["Distinguish Total parameters (VRAM capacity) vs Active parameters (inference FLOPs)", 5],
            ["Contrast coarse Mixtral 8x top-2 vs DeepSeek fine-grained + shared experts", 7],
            ["Recognize MoE placement inside standard Transformer blocks", 8],
        ],
        "steps": [
            {
                "name": "Dense cost",
                "tag": "PROBLEM",
                "title": "Dense LLMs activate 100% of weights for trivial filler tokens too",
                "body": [
                    "Predicting <code>\"the\"</code> runs the EXACT same 70B matrix FLOPs as solving differential equations—coupling knowledge capacity strictly to massive compute cost!"
                ],
                "key": "Decouple how much knowledge weights hold from how much compute each token executes.",
                "stats": {},
            },
            {
                "name": "N experts",
                "tag": "CONCEPT",
                "title": "Replace the single giant FFN with N specialized smaller expert FFNs + Router",
                "body": [
                    "Remember 2/3 of weights sit in the FFN (`L042`)! Replace that dense MLP cleanly with <code>N</code> independent expert FFNs and a lightweight gate deciding which tiny subset handles token <code>t</code>."
                ],
                "key": "Conditional computation routes different tokens cleanly down specialized expert MLPs.",
                "stats": {},
            },
            {
                "name": "Router",
                "tag": "MATH",
                "title": "The router is a tiny linear gate: scores = x @ W_gate",
                "body": [
                    "One small matrix multiplication <code>(B*T, d) @ (d, N_experts)</code> scores all <code>N</code> candidate experts per token—costing <0.1% of overall FLOPs cleanly!"
                ],
                "key": "Routing runs dynamically per-token inside every layer—NOT one static expert per whole sequence.",
                "stats": {"rout": "x @ W_gate"},
            },
            {
                "name": "Top-k gate",
                "tag": "CODE",
                "title": "Keep top-K winners cleanly and renormalize softmax weights",
                "body": [
                    "Pick top <code>k = 2</code> scoring experts per token (mask others off), compute softmax weights summing to 1 cleanly over just those winners, and sum weighted outputs!"
                ],
                "code": {
                    "language": "python",
                    "title": "moe_topk_router.py",
                    "snippet": "import torch, torch.nn.functional as F\n\ndef route_topk(x, w_gate, k=2):\n    logits = x @ w_gate                           # (N_tok, N_exp)\n    vals, idx = torch.topk(logits, k=k, dim=-1)\n    weights = F.softmax(vals, dim=-1)             # renormalized over active k experts\n    return weights, idx"
                },
                "key": "Top-k sparsity means N-k experts literally execute zero math for that token.",
                "stats": {},
            },
            {
                "name": "Sparse compute",
                "tag": "SYSTEM",
                "title": "Only chosen experts compute per token cleanly",
                "body": [
                    "Accumulate <code>sum_{i in topK} g_i(x) * Expert_i(x)</code> directly back into the Pre-LN residual stream highway."
                ],
                "key": "Sparsity skips unused expert GEMMs completely during forward & backward.",
                "stats": {},
            },
            {
                "name": "Total vs Active",
                "tag": "MATH",
                "title": "Total Parameters (memory) vs Active Parameters (compute & speed)",
                "body": [
                    "Mixtral 8x7B holds <code>~47B Total</code> weights cleanly in GPU VRAM, yet activating strictly <code>2 / 8</code> experts executes only <code>~12.9B Active</code> weights per token—flying ~4x faster than a dense 47B model!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "A sparse MoE model has 64B Total parameters but routes each token through only 8B Active parameters. Which resource constraint still scales with 64B rather than 8B?",
                    "options": [
                        "Total GPU VRAM required to keep all expert weights resident in memory",
                        "Arithmetic FLOPs executed per token forward pass",
                        "Input token vocabulary table size V",
                        "Context window length T"
                    ],
                    "correct_index": 0,
                    "hint": "Every expert might be picked by some token in the next batch—all weights must stay loaded in GPU HBM!",
                    "explanation": "MoE saves FLOPs (8B active) yet still needs full VRAM capacity (64B total) to hold every expert."
                },
                "key": "Total weights determine RAM budget & world knowledge capacity; active weights determine compute FLOPs.",
                "stats": {"tot": "47B-671B Total", "act": "13B-37B Active"},
            },
            {
                "name": "Quality vs Speed",
                "tag": "CONCEPT",
                "title": "Big capacity knowledge at fraction of dense pretraining FLOPs",
                "body": [
                    "For matched training FLOP budget <code>C</code>, sparse MoEs consistently reach noticeably lower validation loss faster than dense models of identical active FLOPs!"
                ],
                "key": "MoE improves training compute efficiency sharply when VRAM is available.",
                "stats": {},
            },
            {
                "name": "Fine-grained",
                "tag": "VARIANT",
                "title": "Modern Shared + Fine-Grained Experts (DeepSeek / Qwen style)",
                "body": [
                    "Instead of 8 giant coarse experts picking 2, slice experts finer (<code>64–256 small experts, activate top-6..8</code>) AND keep 1–2 <code>always-active shared experts</code> so common grammar stays unified without duplication cleanly!"
                ],
                "key": "Fine-grained combinatorics + shared base experts squeeze higher specialization cleanly per active parameter.",
                "stats": {"sh": "Always-on Shared"},
            },
            {
                "name": "Placement",
                "tag": "SYSTEM",
                "title": "Where MoE sits inside Transformer layers",
                "body": [
                    "Keep Self-Attention/MLA dense so every head interacts cleanly across context; swap FFN MLPs inside every (or every alternating) Transformer block cleanly with MoE!"
                ],
                "key": "Almost all weights reside in FFNs cleanly, making FFNs the ideal MoE target.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "MoE mental model + next up: training & serving pitfalls",
                "body": [
                    "Router gate -> top-K selection -> active vs total scaling -> shared + fine experts. Next in `L054`, solve expert collapse and distributed All-to-All communication!"
                ],
                "key": "Sparse routing brings massive capacity cleanly—at the cost of router balancing & multi-GPU memory pressure.",
                "stats": {},
            },
        ],
    },
    "training-and-serving-moe": {
        "summary": "Prevent MoE expert collapse cleanly using auxiliary load balancing, router z-loss, capacity factors, aux-loss-free bias balancing, and All-to-All expert parallelism.",
        "family": "gpu",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["col", "Collapse Risk"], ["aux", "Balance Bias"], ["ep", "All-to-All"], ["serv", "Decode Mem"]],
        "prerequisite_slugs": ["mixture-of-experts"],
        "related_slugs": ["pretraining-at-scale-scaling-laws-distributed-training", "parallelism-and-disaggregation"],
        "practical_applications": [
            "Training DeepSeek-style MoEs without token dropping via dynamic bias load balancing",
            "Deploying giant MoE endpoints using Expert Parallelism + large continuous decode batches",
        ],
        "common_mistakes": [
            "Omitting load balancing -> rich-get-richer feedback loop locks 95% of tokens onto 1–2 experts while 60 experts starve untouched",
            "Running tiny batch_size=1 MoE inference where every active expert forces reading massive distinct HBM weights for just 1 token!",
        ],
        "learn": [
            ["Explain positive feedback loop driving MoE expert collapse", 1],
            ["Formulate differentiable Switch/auxiliary load-balancing loss cleanly", 2],
            ["Prevent router exponent spikes cleanly using Router Z-loss", 3],
            ["Manage expert buffer limits cleanly via capacity factors and token dropping", 4],
            ["Explain DeepSeek auxiliary-loss-free dynamic bias load balancing", 5],
            ["Scale clusters cleanly via Expert Parallelism (All-to-All) and high batch decode", 6],
        ],
        "steps": [
            {
                "name": "Collapse",
                "tag": "PITFALL",
                "title": "Expert collapse: rich-get-richer feedback kills unused experts",
                "body": [
                    "If Expert #2 happens to score slightly better early on, more tokens route to Expert #2 -> Expert #2 trains faster and improves -> router picks Expert #2 even MORE until 90% of tokens hit one single MLP while 63 experts sit dead!"
                ],
                "key": "Unbalanced greedy routing collapses MoE straight back into an inefficient dense bottleneck.",
                "stats": {"col": "Self-reinforcing lock"},
            },
            {
                "name": "Aux loss",
                "tag": "MATH",
                "title": "Switch Auxiliary Load-Balancing Loss nudges utilization uniform",
                "body": [
                    "Since top-k argmax indices aren't smooth, multiply token fraction dispatched <code>f_i</code> cleanly against mean soft router probability <code>P_i</code>: <code>L_aux = alpha * N * sum(f_i * P_i)</code>—minimized cleanly when every expert handles exactly <code>1/N</code> share!"
                ],
                "key": "L_aux gently rewards balanced dispatching across all hardware ranks without freezing specialty.",
                "stats": {},
            },
            {
                "name": "Z-loss",
                "tag": "MATH",
                "title": "Router Z-loss keeps gating logits bounded cleanly against FP16 spikes",
                "body": [
                    "Adding <code>1e-4 * mean(log_sum_exp(router_logits)^2)</code> stops router gates from drifting to gigantic magnitudes that cause BF16/FP16 jitter explosions."
                ],
                "key": "Small Z-loss improves MoE training stability markedly without hurting quality.",
                "stats": {},
            },
            {
                "name": "Capacity factor",
                "tag": "SYSTEM",
                "title": "Static GPU tensor buffers force Capacity Factor & Token Dropping",
                "body": [
                    "XLA/TPU static buffers pre-allocate <code>C * (tokens / N)</code> slots per expert (e.g. capacity factor <code>C = 1.25</code>). If 40% burst into Expert #2 cleanly, overflow tokens literally skip the FFN straight along the residual link—requiring high-value tokens or dynamic ragged kernels cleanly!"
                ],
                "key": "Excess token dropping degrades rare reasoning tokens cleanly unless capacity or dropless kernels run.",
                "stats": {},
            },
            {
                "name": "Aux-loss-free",
                "tag": "CODE",
                "title": "DeepSeek-V3 Aux-Loss-Free balancing shifts bias outside gradients",
                "body": [
                    "Auxiliary loss competes subtly against main cross-entropy language gradients! DeepSeek instead adjusts a small per-expert bias <code>b_i</code> strictly during top-k selection (<code>b_i += -eps</code> if overloaded, <code>+eps</code> if idle) cleanly outside gradient math—balancing loads smoothly with zero language loss interference!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "How does DeepSeek-V3's auxiliary-loss-free balancing prevent MoE collapse without fighting the next-token prediction gradient?",
                    "options": [
                        "It tracks running expert loads and gently nudges per-expert selection biases outside backprop gradients instead of adding penalty terms into loss",
                        "It switches all experts to dense matrix multiplication on alternate steps",
                        "It randomly drops 90% of training tokens cleanly",
                        "It removes the router matrix completely"
                    ],
                    "correct_index": 0,
                    "hint": "Keep gradient descent strictly optimizing language cross-entropy while a simple feedback bias balances top-k routing!",
                    "explanation": "Non-differentiable dynamic bias nudging equalizes expert traffic cleanly without adding gradient noise that hurts language modeling quality."
                },
                "code": {
                    "language": "python",
                    "title": "aux_loss_free_bias.py",
                    "snippet": "def select_experts_with_bias(logits, load_bias, k=6):\n    # Selection uses load_bias cleanly WITHOUT altering softmax weights computed from raw logits!\n    biased = logits + load_bias\n    _, top_idx = biased.topk(k=k, dim=-1)\n    raw_picked = logits.gather(-1, top_idx)\n    return raw_picked.softmax(dim=-1), top_idx"
                },
                "key": "Separate routing fairness (bias) cleanly from semantic gating weights (unbiased logits).",
                "stats": {"aux": "Dynamic Bias b_i"},
            },
            {
                "name": "All-to-All EP",
                "tag": "SYSTEM",
                "title": "Expert Parallelism dispatches tokens across GPUs via All-to-All",
                "body": [
                    "Place Experts 0..7 on GPU 0 and Experts 8..15 on GPU 1. An <code>All-to-All</code> collective ships routed token vectors across fast NVLink/InfiniBand directly to their owning GPU, computes local GEMMs, and All-to-All returns outputs cleanly!"
                ],
                "key": "High-bandwidth NVLink/RDMA fabric prevents All-to-All communication from stalling MoE scaling.",
                "stats": {"ep": "NVLink All-to-All"},
            },
            {
                "name": "Serving batch",
                "tag": "PITFALL",
                "title": "Batch=1 MoE decode behaves worse than dense unless batched cleanly!",
                "body": [
                    "At batch=1, reading 8 active experts for 1 token still touches just ~2 weights/FLOP! At batch=256 concurrent requests, multiple tokens hit the same experts together—turning bandwidth-starved lookups into efficient Tensor Core GEMMs!"
                ],
                "key": "MoE requires continuous large request batching in production to convert sparsity into throughput.",
                "stats": {"serv": "Needs large batch"},
            },
            {
                "name": "Hot stragglers",
                "tag": "DIAGNOSIS",
                "title": "Handling skewed popular experts during synchronous serving",
                "body": [
                    "Even balanced averages see bursts (e.g. code blocks flooding Expert #11 across one step) making GPUs wait for the slowest straggler rank—solved cleanly by replicating hot experts across spare slots dynamically!"
                ],
                "key": "Replicate hot experts dynamically in production inference clusters to crush tail stalls.",
                "stats": {},
            },
            {
                "name": "Upcycling",
                "tag": "VARIANT",
                "title": "Sparse Upcycling converts existing dense LLMs cleanly into MoEs",
                "body": [
                    "Instead of paying pretraining compute from scratch, clone a converged dense model's FFN cleanly into 8 noisy copies + fresh zero-init router and continue training cleanly!"
                ],
                "key": "Upcycling reuses billions of tokens of sunk pretraining FLOPs directly.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "MoE ops summary: balance cleanly, batch large, interconnect fast",
                "body": [
                    "Aux-loss-free bias / Z-loss -> NVLink All-to-All EP -> high-batch serving + hot-expert replication."
                ],
                "key": "Every frontier MoE wins strictly when router balance AND interconnect bandwidth match cleanly.",
                "stats": {},
            },
        ],
    },
    "pretraining-at-scale-scaling-laws-distributed-training": {
        "summary": "Plan trillion-token pretraining cleanly via C=6ND, Chinchilla compute-optimal ratios, ZeRO/FSDP optimizer sharding, Tensor & Pipeline 3D parallelism, and MFU.",
        "family": "gpu",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["flops", "C = 6*N*D"], ["chinch", "20x Tokens/N"], ["par", "DP+TP+PP"], ["mfu", "MFU 45-55%"]],
        "prerequisite_slugs": ["training-mechanics-mixed-precision-checkpointing", "build-a-gpt"],
        "related_slugs": ["training-and-serving-moe", "parallelism-and-disaggregation"],
        "practical_applications": [
            "Budgeting GPU-hours cleanly before launching multi-million-dollar pretraining jobs",
            "Debugging slow multi-node throughput via Model FLOPs Utilization (MFU) and AllReduce overlap",
        ],
        "common_mistakes": [
            "Applying Tensor Parallelism across slow Ethernet nodes instead of keeping TP strictly inside single NVLink nodes",
            "Over-scaling parameters N blindly while starving tokens D (early Gopher/GPT-3 error fixed cleanly by Chinchilla)",
        ],
        "learn": [
            ["Explain raw web crawl cleaning, deduplication, and synthetic/code data mixing", 1],
            ["Compute dense training compute precisely via C = 6 * N * D FLOPs", 2],
            ["Interpret power-law Kaplan/Chinchilla loss scaling cleanly across log-log axes", 3],
            ["Contrast Chinchilla training-optimal (20*N) vs Llama inference-aware overtraining", 4],
            ["Explain DP + ZeRO/FSDP sharding, intra-node TP, and inter-node Pipeline Parallelism", 6],
            ["Measure hardware efficiency using MFU and manage node failure checkpoints", 8],
        ],
        "steps": [
            {
                "name": "Web -> Tokens",
                "tag": "SYSTEM",
                "title": "Curating trillions of training tokens: dedup, quality filters, code mix",
                "body": [
                    "Data quality drives pretraining efficiency more than minor layer tweaks: deduplicate exact & fuzzy MinHash duplicates, filter boilerplate HTML, and blend clean web + Python/GitHub + math books cleanly."
                ],
                "key": "Exact & fuzzy deduplication stops memorization and boosts generalization per token cleanly.",
                "stats": {},
            },
            {
                "name": "C = 6 N D",
                "tag": "MATH",
                "title": "How many training FLOPs? C ≈ 6 * N_params * D_tokens!",
                "body": [
                    "Each dense weight touches each token via <code>2 FLOPs</code> forward (multiply-add) + <code>4 FLOPs</code> backward (activation grad + weight grad) = exact rule of thumb <code>C = 6 * N * D</code>!"
                ],
                "key": "Memorize C = 6ND to size cluster H100-days accurately on the spot.",
                "stats": {"flops": "6 * N * D"},
            },
            {
                "name": "Log-log laws",
                "tag": "CONCEPT",
                "title": "Validation NLL drops smoothly as straight power-law lines on log-log axes",
                "body": [
                    "Scaling compute, parameters, and dataset smoothly shrinks validation loss predictably across orders of magnitude—letting tiny 10M-1B pilot curves predict 100B run quality reliably!"
                ],
                "key": "Predictability lets labs validate new architectures & data mixes cheaply before giant runs.",
                "stats": {},
            },
            {
                "name": "Chinchilla 20x",
                "tag": "MATH",
                "title": "Chinchilla: train ~20 tokens per parameter (then overtrain for inference!)",
                "body": [
                    "Chinchilla proved older 175B GPT-3 models were massively under-trained for FLOP budgets: training optimum splits budget cleanly at <code>D ≈ 20 * N</code> (70B -> 1.4T tokens)! Today's Llama-3 intentionally overtrains smaller 8B models cleanly to <code>15 TRILLION tokens</code> (2,000x N) so serving inference stays super cheap!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does Meta train Llama-3 8B on 15 TRILLION tokens—nearly 100x past Chinchilla's compute-optimal 160B token recommendation?",
                    "options": [
                        "Chinchilla optimizes ONLY fixed pretraining loss; overtraining a smaller 8B model slashes billion-user downstream serving latency and cost cleanly!",
                        "8B models cannot converge on fewer than 10T tokens",
                        "Tokens beyond 160B take zero GPU FLOPs cleanly",
                        "Larger 70B models consume less VRAM"
                    ],
                    "correct_index": 0,
                    "hint": "Serving an 8B model across millions of API calls costs ~10x less per token than serving an equally smart 70B model!",
                    "explanation": "Inference-aware scaling pays extra upfront training FLOPs once so production serving remains fast and economical across billions of tokens."
                },
                "key": "Chinchilla minimizes upfront training cost; overtraining compact dense models minimizes total lifecycle inference cost!",
                "stats": {"chinch": "20x vs Inference"},
            },
            {
                "name": "Memory wall",
                "tag": "PROBLEM",
                "title": "Why 70B weights + AdamW (~1,120 GB!) exceeds every single 80GB GPU",
                "body": [
                    "16 bytes/param across 70B demands <code>1.12 TB</code>—requiring coordinated multi-GPU sharding cleanly."
                ],
                "key": "Distributed training splits model states, layers, and data across hundreds of accelerators.",
                "stats": {},
            },
            {
                "name": "ZeRO / FSDP",
                "tag": "SYSTEM",
                "title": "ZeRO / PyTorch FSDP eliminates duplicate optimizer & weight copies cleanly",
                "body": [
                    "Naive Data Parallelism stores identical copies of 16-bytes/param on EVERY GPU! <code>ZeRO Stage 1/2/3 (FSDP)</code> shards optimizer states, grads, and even layer weights cleanly across ranks—AllGathering weights just before a block executes and discarding immediately afterward!"
                ],
                "key": "FSDP fits models cleanly up to multi-hundred-B scale while keeping simple code structure.",
                "stats": {},
            },
            {
                "name": "Tensor Par.",
                "tag": "SYSTEM",
                "title": "Tensor Parallelism splits individual weight matrices inside fast NVLink nodes",
                "body": [
                    "Cut Column-Parallel first, Row-Parallel second across <code>8 GPUs</code> inside ONE single chassis—requiring TWO fast NVLink AllReduce syncs per Transformer block (`never span TP over slow cross-node Ethernet!`)."
                ],
                "key": "Keep Tensor Parallelism strictly within single high-speed NVLink boxes (TP <= 8).",
                "stats": {"par": "TP inside node"},
            },
            {
                "name": "Pipeline Par.",
                "tag": "SYSTEM",
                "title": "Pipeline Parallelism assigns layer blocks cleanly across nodes via microbatches",
                "body": [
                    "Layers <code>0..19</code> on Node A, <code>20..39</code> on Node B. Feeding interleaved 1F1B microbatches shrinks idle pipeline 'bubble' overhead cleanly while only passing lightweight activation boundaries between racks!"
                ],
                "key": "Pipeline parallelism tolerates slow cross-node links smoothly using microbatch scheduling.",
                "stats": {},
            },
            {
                "name": "3D + MFU",
                "tag": "DIAGNOSIS",
                "title": "Combine 3D Parallelism (DP x TP x PP) and monitor MFU",
                "body": [
                    "<code>MFU = Achieved Training FLOP/s / Peak GPU Hardware BF16 FLOP/s</code>. Well-tuned clusters sustain <code>45–55% MFU</code> using FlashAttention + overlapped comms; dropping below 25% screams network/IO stall!"
                ],
                "key": "Always monitor hardware MFU rather than raw GPU utilization percentage cleanly!",
                "stats": {"mfu": "45-55% target"},
            },
            {
                "name": "Fault tolerance",
                "tag": "RECAP",
                "title": "Keep 1,000-GPU runs alive across daily hardware failures",
                "body": [
                    "ECC memory errors, hung NICs, and thermal throttles occur daily at 1,000+ GPU scale! Automated health checks + async distributed checkpoints + warm spare nodes minimize lost progress. Next in Chapter `3.3`, turn raw next-token base LLMs into helpful assistants!"
                ],
                "key": "Great pretraining teams pair math (6ND, Chinchilla, MFU) cleanly with resilient distributed systems engineering.",
                "stats": {},
            },
        ],
    },
}
