"""Original plain-English ML glossary covering 0-9 and A-Z."""

RAW_GLOSSARY_ENTRIES: list[tuple[str, str, str, str]] = [
    # (term, aliases_pattern, definition, related_lesson_slug)
    ("1x1 Convolution", r"1x1 convolution|pointwise convolution", "A convolution with a 1x1 spatial kernel that mixes information across channels without changing height or width, acting like a per-pixel linear projection.", "cnns-resnet"),
    ("A/B Testing", r"A/B testing|A/B test|A/B experiments?", "A randomized controlled experiment splitting live traffic into control (A) and treatment (B) variants to measure causal impact on a target metric.", "hypothesis-testing-and-a-b-experiments"),
    ("Activation Function", r"activation function|ReLU|sigmoid|GELU", "A non-linear mapping applied after a neuron's linear transformation so stacked layers can model curved, complex decision boundaries.", "neurons-activations-and-backprop"),
    ("Adam Optimizer", r"Adam|AdamW", "Adaptive Moment Estimation: an optimizer that tracks exponential moving averages of both past gradients (momentum) and squared gradients (per-parameter scaling).", "optimizers-and-lr-schedules-sgd-adam"),
    ("Adjacency Matrix", r"adjacency matrix", "A square matrix A where entry A[i, j] indicates whether node i connects to node j in a graph, enabling matrix-based message passing.", "graphs-as-matrices"),
    ("Attention Mechanism", r"attention|self-attention|cross-attention", "A mechanism where each token computes similarity weights (query-key dot products) over other tokens to dynamically aggregate relevant context values.", "attention"),
    ("Autoregressive Model", r"autoregressive", "A sequence model that predicts the next token conditioned on all previously generated tokens, factorizing joint probability left-to-right.", "first-language-models-bigram-mlp-perplexity"),
    ("Backpropagation", r"backpropagation|backprop", "Reverse-mode automatic differentiation that applies the chain rule from loss backward through network layers to compute every parameter's gradient.", "neurons-activations-and-backprop"),
    ("Batch Normalization", r"BatchNorm|batch normalization", "A layer that normalizes activations across the mini-batch using running mean and variance, stabilizing deep network training.", "normalization-layers"),
    ("Bayesian Inference", r"Bayesian inference|posterior|prior", "Updating a prior probability belief with observed data likelihood via Bayes' theorem to obtain a posterior distribution over hypotheses.", "bayesian-inference"),
    ("Beam Search", r"beam search", "A heuristic decoding algorithm that keeps the top-k highest-scoring partial sequences at each generation step instead of greedily picking one.", "decoding-and-sampling"),
    ("Bellman Equation", r"Bellman equation", "A recursive decomposition stating that the value of a state equals immediate reward plus discounted expected value of the next state.", "mdps-and-dynamic-programming"),
    ("Bias-Variance Tradeoff", r"bias-variance|bias|variance", "The tension between underfitting error from overly rigid assumptions (high bias) and overfitting sensitivity to training noise (high variance).", "regularization-l1-l2-ridge-lasso"),
    ("BM25", r"BM25", "A probabilistic sparse keyword ranking function improving on TF-IDF with term-frequency saturation and document-length normalization.", "text-and-ranking-tf-idf-bm25"),
    ("Byte-Pair Encoding (BPE)", r"BPE|byte-pair encoding|tokenization", "A subword tokenization algorithm that iteratively merges the most frequent adjacent byte or character pairs into a compact vocabulary.", "tokenization-bpe"),
    ("Causal Masking", r"causal mask|causal attention", "A triangular mask in decoder transformers setting future attention logits to negative infinity so token t cannot attend to tokens > t.", "the-transformer-block"),
    ("Central Limit Theorem", r"central limit theorem|CLT", "The result that averages of independent identically distributed samples converge toward a Gaussian distribution as sample size grows, regardless of source shape.", "statistics-for-ml-expectation-variance-clt-mle"),
    ("Classification", r"classification|classifier", "Supervised learning where the model predicts discrete category labels (such as spam vs. not spam) rather than continuous numbers.", "logistic-regression"),
    ("Clustering", r"clustering|K-means", "Unsupervised grouping of unlabeled points so items in the same cluster are more similar to each other than to items in other clusters.", "clustering-and-mixture-models-k-means-gmm"),
    ("Cold Start", r"cold start", "The challenge in recommender systems of making accurate predictions for brand-new users or items with little or no interaction history.", "how-netflix-picks-your-next-show"),
    ("Contrastive Learning", r"contrastive learning|InfoNCE", "Representation learning that pulls positive pairs (e.g., two views of the same image) closer in embedding space while pushing negatives apart.", "autoencoders-vaes-gans-and-contrastive-learning"),
    ("Cosine Similarity", r"cosine similarity", "The normalized dot product between two vectors measuring the cosine of the angle between them, independent of vector magnitude.", "embedding-models-retrieval-and-rag"),
    ("Cross-Entropy Loss", r"cross-entropy|log loss", "A loss measuring how far predicted class probabilities diverge from the true target distribution, heavily penalizing confident wrong predictions.", "logistic-regression"),
    ("CUDA Kernel", r"CUDA|kernel", "A function compiled to run in parallel across thousands of GPU threads organized into blocks and warps.", "cuda-basics"),
    ("Data Drift", r"data drift|covariate shift", "A production shift in the input feature distribution compared to the training distribution, often degrading model accuracy over time.", "a-b-testing-and-drift-monitoring"),
    ("Decision Tree", r"decision tree|Gini|information gain", "A non-parametric model that recursively partitions feature space using axis-aligned threshold splits to minimize node impurity.", "decision-trees"),
    ("Diffusion Model", r"diffusion|DDPM|flow matching", "A generative model trained to reverse a gradual noising process, iteratively denoising Gaussian noise into structured samples.", "diffusion-ddpm-to-flow-matching"),
    ("Direct Preference Optimization (DPO)", r"DPO|preference alignment", "An alignment method that optimizes a language model directly on chosen vs. rejected response pairs without training a separate reward model.", "preference-alignment-rlhf-dpo"),
    ("Dropout", r"dropout", "A regularization technique that randomly zeroes a fraction of activations during training so neurons do not co-adapt excessively.", "regularization-and-losses-dropout-label-smoothing"),
    ("Embedding", r"embedding|embeddings", "A dense continuous vector representation mapping discrete tokens, users, or items into a geometric space where proximity reflects semantics.", "token-embeddings"),
    ("Entropy", r"entropy|KL divergence", "The expected surprise or uncertainty in a probability distribution; cross-entropy and KL divergence build directly on it.", "information-theory-entropy-kl-divergence"),
    ("Feature", r"feature|features", "An individual measurable input variable (such as house square footage or user watch time) fed into a model to make predictions.", "linear-regression"),
    ("Feature Store", r"feature store", "A centralized data platform ensuring consistent feature definitions and low-latency serving across offline training and online inference.", "data-pipelines-and-feature-stores"),
    ("FlashAttention", r"FlashAttention|Flash Attention", "An IO-aware exact attention algorithm that tiles Q/K/V blocks in fast GPU SRAM, avoiding materializing the full N x N matrix in HBM.", "efficient-attention-flash-gqa"),
    ("Gaussian Distribution", r"Gaussian|Gaussian likelihood|normal distribution", "The symmetric bell-shaped probability distribution parameterized by mean and variance, central to MLE and continuous noise modeling.", "gaussian-inference"),
    ("Gradient Descent", r"gradient descent|learning rate", "An iterative optimization loop that updates parameters in the opposite direction of the loss gradient scaled by a step size (learning rate).", "linear-regression"),
    ("Graph Neural Network (GNN)", r"GNN|message passing", "A neural architecture operating on graph-structured data where nodes repeatedly aggregate transformed embeddings from their neighbors.", "message-passing"),
    ("Grouped-Query Attention (GQA)", r"GQA|grouped-query attention", "An attention variant sharing key and value heads across groups of query heads to shrink KV-cache memory during LLM decoding.", "efficient-attention-flash-gqa"),
    ("Hallucination", r"hallucination|groundedness", "Fluent, confident model output that contradicts retrieved evidence or factual reality.", "evaluating-llms"),
    ("Hashing & Heaps", r"hash map|heap|priority queue", "Core algorithmic structures providing O(1) average key lookup (hashing) and O(log N) min/max extraction (heaps) for top-k retrieval.", "hashing-heaps-stacks-and-queues"),
    ("Hypothesis Testing", r"hypothesis testing|p-value|null hypothesis", "A statistical framework comparing observed sample differences against a null hypothesis baseline to control false-positive error rates.", "hypothesis-testing-and-a-b-experiments"),
    ("Intercept", r"intercept", "The baseline predicted output when all input features equal zero in a linear model (the b term in y = w*x + b).", "linear-regression"),
    ("Interpretability", r"interpretability|mechanistic interpretability|SAEs", "Methods such as probing, attribution, and sparse autoencoders used to understand what internal features neural networks represent.", "interpretability"),
    ("Jacobian & Autograd", r"autograd|Jacobian", "Automatic differentiation engines that record tensor operations on a computation graph and propagate gradients automatically.", "pytorch"),
    ("JAX & XLA", r"JAX|tinygrad|XLA", "Composable functional numerical transformations (grad, jit, vmap) compiled by XLA into fused accelerator kernels.", "jax-and-tinygrad"),
    ("K-Nearest Neighbors (KNN)", r"KNN|nearest neighbors", "A non-parametric instance-based algorithm predicting labels from the closest training examples under a distance metric.", "naive-bayes-lda-and-knn"),
    ("KL Divergence", r"KL divergence", "A non-symmetric measure of how much one probability distribution diverges from a reference distribution.", "information-theory-entropy-kl-divergence"),
    ("KV Cache", r"KV cache|PagedAttention", "Cached past key and value tensors in autoregressive LLM inference so newly generated tokens avoid recomputing earlier prefix states.", "kv-cache-paging-batching-and-scheduling"),
    ("L1 / L2 Regularization", r"L1|L2|ridge|lasso|regularization", "Penalty terms added to loss to constrain weight magnitudes: L2 (ridge) shrinks weights smoothly; L1 (lasso) drives irrelevant weights to zero.", "regularization-l1-l2-ridge-lasso"),
    ("Layer Normalization", r"LayerNorm|RMSNorm", "Normalization computed across features within each individual token/sample rather than across the batch, standard in Transformers.", "normalization-layers"),
    ("LoRA (Low-Rank Adaptation)", r"LoRA|PEFT", "Parameter-efficient fine-tuning that freezes base LLM weights and learns small low-rank update matrices A*B alongside attention projections.", "supervised-fine-tuning-and-lora"),
    ("Logistic Regression", r"logistic regression|logit", "A linear binary classifier passing a weighted sum through a sigmoid function to output calibrated class probabilities.", "logistic-regression"),
    ("Loss Function", r"loss|objective function", "A scalar function quantifying prediction error that optimization algorithms minimize during training.", "linear-regression"),
    ("Mamba / State Space Model", r"Mamba|state space model|SSM", "A sequence architecture with input-dependent selective state transitions scaling linearly in sequence length instead of quadratically.", "state-space-models-mamba"),
    ("Markov Decision Process (MDP)", r"MDP|Markov decision process", "A mathematical framework for sequential decision making defined by states, actions, transition probabilities, rewards, and discount factor.", "mdps-and-dynamic-programming"),
    ("Maximum Likelihood Estimation (MLE)", r"MLE|maximum likelihood", "Choosing model parameters that maximize the probability of observing the training dataset.", "statistics-for-ml-expectation-variance-clt-mle"),
    ("Mean Squared Error (MSE)", r"mean squared error|MSE|RMSE", "The average squared residual between predictions and ground truth; its square root (RMSE) restores original target units.", "linear-regression"),
    ("Mixture of Experts (MoE)", r"Mixture of Experts|MoE|router", "A sparse architecture using a learned gating router to activate only top-k expert FFNs per token, scaling capacity without proportional FLOPs.", "mixture-of-experts"),
    ("ML Compiler IR", r"IR|intermediate representation|MLIR|Triton", "Structured graph and loop representations that enable algebraic fusion, tiling, and hardware code generation before GPU execution.", "graph-ir-rewrites-and-the-scheduler"),
    ("Monte Carlo & TD Learning", r"Monte Carlo|TD learning|temporal difference", "Reinforcement learning estimation methods updating value estimates either from full episode returns (MC) or bootstrapped next-step targets (TD).", "monte-carlo-td-learning-and-n-step-methods"),
    ("Multi-Armed Bandit", r"bandit|UCB|Thompson sampling", "Online sequential decision setting balancing exploration of uncertain options against exploitation of the best-known reward arm.", "bandits"),
    ("Multimodal Model", r"multimodal|VLM|CLIP", "Models jointly processing and aligning multiple modalities such as images, audio, video, and text inside shared latent spaces.", "multimodal-models"),
    ("Naive Bayes", r"Naive Bayes", "A fast generative probabilistic classifier assuming conditional independence among features given the class label.", "naive-bayes-lda-and-knn"),
    ("Node Embedding", r"node embedding|link prediction", "Low-dimensional vector representations of graph vertices preserving structural proximity for link prediction and node classification.", "node-embeddings-and-link-prediction"),
    ("Object Detection", r"object detection|YOLO|segmentation|IoU", "Computer vision tasks predicting both class labels and bounding boxes (detection) or pixel masks (segmentation) for objects in an image.", "object-detection-and-segmentation"),
    ("Online vs. Batch Serving", r"online serving|batch inference", "Trade-off between real-time low-latency request scoring (online) and high-throughput scheduled offline scoring (batch).", "online-vs-batch-serving"),
    ("Overfitting", r"overfitting|generalization", "When a model memorizes training noise rather than true signal, yielding low training error but poor validation performance.", "data-splits-and-baselines"),
    ("Pandas DataFrame", r"pandas|DataFrame", "A tabular in-memory Python data structure supporting vectorized filtering, joins, grouping, and feature cleaning.", "pandas"),
    ("PCA (Principal Component Analysis)", r"PCA|dimensionality reduction", "An orthogonal linear projection finding top variance directions to compress high-dimensional data with minimal reconstruction loss.", "pca-and-dimensionality-reduction"),
    ("Perplexity", r"perplexity", "Exponentiated cross-entropy measuring how uncertain a language model is when predicting the next token (lower is better).", "first-language-models-bigram-mlp-perplexity"),
    ("Policy Gradient (PPO / GRPO)", r"policy gradient|PPO|GRPO|actor-critic", "RL methods directly optimizing parameterized policies via reward-weighted log-probabilities, stabilized with clipped probability ratios.", "rl-for-llms-ppo-grpo"),
    ("Precision & Recall", r"precision|recall|AUC|F1", "Classification diagnostics: precision measures true positives among predicted positives; recall measures true positives captured out of all actual positives.", "classification-metrics-precision-recall-auc"),
    ("Quantization", r"quantization|INT8|INT4|FP8", "Reducing numerical precision of weights or activations (e.g., FP16 to INT4) to cut memory bandwidth and accelerate inference.", "quantization"),
    ("RAG (Retrieval-Augmented Generation)", r"RAG|retrieval-augmented generation", "Grounds LLM responses by retrieving relevant documents from an external vector/lexical index and injecting them into the prompt context.", "embedding-models-retrieval-and-rag"),
    ("Random Forest & XGBoost", r"random forest|XGBoost|gradient boosting", "Tree ensembles: Random Forests average parallel bagged trees to reduce variance; XGBoost sequentially fits trees to residual gradients to reduce bias.", "random-forest-and-xgboost"),
    ("Recommendation System", r"recommendation system|collaborative filtering", "A multi-stage ranking pipeline (candidate retrieval, feature enrichment, scoring, re-ranking) matching users to relevant items at low latency.", "how-netflix-picks-your-next-show"),
    ("Regression", r"regression|regression coefficient", "Supervised prediction of a continuous numerical quantity (such as price, ETA, or demand) from input features.", "linear-regression"),
    ("Residual", r"residual|residuals", "The signed difference (y - y_hat) between an observed ground-truth target and a model's predicted value.", "linear-regression"),
    ("RLHF", r"RLHF|reward model", "Reinforcement Learning from Human Feedback: aligning LLMs to human preferences using preference comparisons and policy optimization.", "preference-alignment-rlhf-dpo"),
    ("Roofline Model", r"roofline|arithmetic intensity", "A hardware performance model comparing a kernel's FLOPs-per-byte ratio against peak compute and memory bandwidth ceilings.", "latency-throughput-and-the-roofline"),
    ("RoPE (Rotary Position Embedding)", r"RoPE|rotary position", "Positional encoding that rotates query and key vector pairs by position-dependent angles so attention naturally captures relative token offsets.", "positions-and-long-context-rope"),
    ("Scaling Laws", r"scaling laws|Chinchilla", "Empirical power-law relationships connecting pretraining loss to compute budget, model parameter count, and dataset token count.", "pretraining-at-scale-scaling-laws-distributed-training"),
    ("Slope", r"slope", "The rate of change in predicted target per one-unit increase in a feature, holding other features constant.", "linear-regression"),
    ("Speculative Decoding", r"speculative decoding", "Accelerates autoregressive LLM inference by using a small draft model to propose k tokens verified in parallel by the target model.", "speculative-decoding"),
    ("SQL Window Functions", r"window function|SQL|retention", "SQL analytic clauses (OVER, PARTITION BY, ROW_NUMBER, LAG) computing per-row rankings and cohort metrics without collapsing rows.", "sql-intermediate-joins-windows-product-metrics"),
    ("Support Vector Machine (SVM)", r"SVM|kernel trick|margin", "A classifier finding the maximum-margin separating hyperplane, optionally lifted into non-linear spaces via kernel functions.", "svm-and-kernels"),
    ("Tensor", r"tensor|tensors", "A multi-dimensional array supporting vectorized GPU/CPU linear algebra and automatic gradient tracking.", "tensors"),
    ("TF-IDF", r"TF-IDF", "Term Frequency-Inverse Document Frequency: a sparse weighting scheme scoring words that appear often in one document but rarely across the corpus.", "text-and-ranking-tf-idf-bm25"),
    ("Time Series Forecasting", r"time series|survival analysis", "Modeling temporally ordered observations with trend, seasonality, and leakage-free rolling validation splits.", "time-series-and-survival-analysis"),
    ("Tool Use & AI Agents", r"AI agent|tool use|function calling", "LLM systems operating in an observe-reason-act loop that invoke external APIs, code execution, or retrieval tools.", "agents-and-tool-use"),
    ("Train / Validation / Test Split", r"train-test split|validation set|data leakage", "Partitioning data into disjoint subsets for parameter fitting, hyperparameter tuning, and unbiased final evaluation.", "data-splits-and-baselines"),
    ("Transformer Block", r"transformer|MLP|residual connection", "The core neural block combining pre-norm multi-head attention, residual skip connections, and a position-wise feed-forward network.", "the-transformer-block"),
    ("Triton Kernel", r"Triton", "A Python-based GPU kernel DSL letting engineers express tiled block-level matrix and attention operations with automated memory coalescing.", "attention-kernels-and-triton"),
    ("Vector & Matrix", r"vector|matrix|dot product|transpose", "Ordered numeric lists (vectors) and 2D grids (matrices) forming the algebraic backbone for batch feature transforms and neural layers.", "vectors-and-matrices"),
    ("World Model", r"world model|latent action", "A learned dynamics simulator predicting future environment or video frames conditioned on actions for planning and control.", "video-world-models-and-latent-actions"),
    ("XGBoost", r"XGBoost", "Extreme Gradient Boosting: a regularized second-order gradient-boosted decision tree system optimized for tabular accuracy and speed.", "random-forest-and-xgboost"),
    ("Zero-Shot / Few-Shot Learning", r"few-shot|zero-shot|in-context learning", "Model generalization to novel tasks using only natural language instructions or a handful of prompt examples without weight updates.", "learning-with-fewer-labels"),
]


def slugify(text: str) -> str:
    import re
    s = text.lower().replace("&", " and ")
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


def letter_bucket(term: str) -> str:
    first = term.strip()[0].upper()
    if first.isdigit():
        return "0-9"
    if "A" <= first <= "Z":
        return first.lower()
    return "0-9"


def build_glossary_records() -> list[dict]:
    records = []
    seen_slugs = set()
    for term, aliases_pattern, definition, related_slug in RAW_GLOSSARY_ENTRIES:
        slug = slugify(term)
        if slug in seen_slugs:
            continue
        seen_slugs.add(slug)
        records.append(
            {
                "slug": slug,
                "term": term,
                "letter_group": letter_bucket(term),
                "aliases_pattern": aliases_pattern,
                "definition": definition,
                "related_lesson_slug": related_slug,
            }
        )
    return sorted(records, key=lambda r: (r["letter_group"] != "0-9", r["term"].lower()))
