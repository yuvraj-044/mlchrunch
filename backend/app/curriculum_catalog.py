"""Clean-room 110-lesson + Intro curriculum catalog for ByteML.

Generates all 12 Parts + Intro (111 entries total including Welcome) with
original explanations, mathematical takeaways, interview angles, stat chips,
learning checkpoints, and cumulative SVG diagrams.
"""

import re
from .diagram_templates import build_stage_steps


# (part_title, [(chapter_title_or_None, [lesson_titles...]), ...])
CURRICULUM_TREE: list[tuple[str, list[tuple[str | None, list[str]]]]] = [
    ("Intro", [(None, [
        "Welcome",
        "How Netflix Picks Your Next Show",
        "How ChatGPT Answers You",
        "How Uber Predicts Your ETA and Price",
    ])]),
    ("Part 1: Classical Machine Learning", [
        ("1.1 Regression Basics", [
            "Vectors and Matrices",
            "Linear Regression",
            "Data, Splits and Baselines",
            "Regression Metrics and Diagnosis",
            "Regularization: L1, L2, Ridge, Lasso",
        ]),
        ("1.2 Statistics and Bayesian Thinking", [
            "Statistics for ML: expectation, variance, CLT, MLE",
            "Hypothesis Testing and A/B Experiments",
            "Bayesian Inference",
            "Information Theory: entropy, KL divergence",
            "Gaussian Inference",
        ]),
        ("1.3 Classification and Tree Models", [
            "Logistic Regression",
            "Classification Metrics: precision, recall, AUC",
            "Naive Bayes, LDA and KNN",
            "Decision Trees",
            "Random Forest and XGBoost",
            "SVM and Kernels",
        ]),
        ("1.4 Unsupervised, Ranking and Time Series", [
            "Beyond Linearity: polynomials, splines, GAMs",
            "Clustering and Mixture Models: K-means, GMM",
            "PCA and Dimensionality Reduction",
            "Anomaly Detection",
            "Text and Ranking: TF-IDF, BM25",
            "Recommender Systems",
            "Time Series and Survival Analysis",
        ]),
    ]),
    ("Part 2: Deep Learning", [
        ("2.1 Neural Network Foundations", [
            "Tensors",
            "Neurons, Activations and Backprop",
            "Training an MLP",
            "PyTorch",
            "JAX and tinygrad",
        ]),
        ("2.2 Training Deep Networks", [
            "Optimizers and LR Schedules: SGD, Adam",
            "Normalization Layers",
            "Regularization and Losses: dropout, label smoothing",
            "Training Mechanics: mixed precision, checkpointing",
            "Distillation, Pruning and Numerical Stability",
        ]),
        ("2.3 Vision, Sequences and Representation Learning", [
            "CNNs: ResNet",
            "Classical Computer Vision",
            "Object Detection and Segmentation",
            "RNNs, LSTMs and GRUs",
            "Attention",
            "The Transformer Block",
            "Autoencoders, VAEs, GANs and Contrastive Learning",
            "Learning with Fewer Labels",
        ]),
    ]),
    ("Part 3: Large Language Models", [
        ("3.1 Building a Language Model", [
            "Tokenization: BPE",
            "Token Embeddings",
            "First Language Models: bigram, MLP, perplexity",
            "Build a GPT",
            "Decoding and Sampling",
            "Positions and Long Context: RoPE",
        ]),
        ("3.2 Modern Architectures and Scaling", [
            "Efficient Attention: Flash, GQA",
            "State Space Models: Mamba",
            "Mixture of Experts",
            "Training and Serving MoE",
            "Pretraining at Scale: scaling laws, distributed training",
        ]),
        ("3.3 Post-Training and Alignment", [
            "Supervised Fine-Tuning and LoRA",
            "Preference Alignment: RLHF, DPO",
            "RL for LLMs: PPO, GRPO",
            "Evaluating LLMs",
            "Continual Learning",
        ]),
        ("3.4 LLM Applications and Frontiers", [
            "Embedding Models, Retrieval and RAG",
            "Agents and Tool Use",
            "Interpretability",
            "Multimodal Models",
            "Frontier Architectures",
        ]),
    ]),
    ("Part 4: Diffusion and World Models", [(None, [
        "Diffusion: DDPM to flow matching",
        "Video, World Models and Latent Actions",
    ])]),
    ("Part 5: Reinforcement Learning", [(None, [
        "Bandits",
        "MDPs and Dynamic Programming",
        "Monte Carlo, TD Learning and n-step Methods",
        "Function Approximation",
        "Planning and Dyna",
        "Policy Gradients and Actor-Critic",
        "Deep RL and Self-Play: DQN, AlphaGo",
        "RL Systems and Sim-to-Real",
    ])]),
    ("Part 6: Graph Neural Networks", [(None, [
        "Graphs as Matrices",
        "Message Passing",
        "Node Embeddings and Link Prediction",
    ])]),
    ("Part 7: Inference Engineering", [(None, [
        "Latency, Throughput and the Roofline",
        "KV Cache, Paging, Batching and Scheduling",
        "Speculative Decoding",
        "Quantization",
        "Decode Kernels and Fusion",
        "Parallelism and Disaggregation",
        "Serving Operations and MLOps",
        "Serving at DeepSeek Scale",
    ])]),
    ("Part 8: GPU Programming: CUDA and Triton", [(None, [
        "CUDA Basics",
        "CUDA Intermediate",
        "Attention Kernels and Triton",
    ])]),
    ("Part 9: ML Compilers", [(None, [
        "Graph IR, Rewrites and the Scheduler",
        "Codegen: tiling, GPU mapping",
    ])]),
    ("Part 10: AI Safety and Governance", [(None, [
        "Proxies, Privacy, Fairness and Gates",
    ])]),
    ("Part 11: Toolbox", [
        ("11.1 SQL and pandas", [
            "SQL Basics",
            "SQL Intermediate: joins, windows, product metrics",
            "SQL Hard: retention, streaks",
            "pandas",
        ]),
        ("11.2 Algorithms and Math", [
            "Arrays, Strings and Two Pointers",
            "Hashing, Heaps, Stacks and Queues",
            "Trees, Linked Lists and Tries",
            "Graphs, Grids and Dynamic Programming",
            "Math Drills and Robotics Basics",
        ]),
    ]),
    ("Part 12: ML System Design", [
        ("12.1 Framework and Building Blocks", [
            "The Interview Framework",
            "Data Pipelines and Feature Stores",
            "Online vs Batch Serving",
            "A/B Testing and Drift Monitoring",
        ]),
        ("12.2 Interview Case Studies", [
            "Design YouTube/Netflix Recommendations",
            "Design Search Ranking",
            "Design Fraud Detection",
            "Design Ad Click Prediction",
            "Design a ChatGPT-style RAG Chatbot",
        ]),
    ]),
]

SHORT_LABELS: dict[str, str] = {
    "How Netflix Picks Your Next Show": "Netflix Picks",
    "How ChatGPT Answers You": "ChatGPT Answers",
    "How Uber Predicts Your ETA and Price": "Uber Pricing",
    "Data, Splits and Baselines": "Data and Splits",
    "Regression Metrics and Diagnosis": "Regression Metrics",
    "Regularization: L1, L2, Ridge, Lasso": "Regularization",
    "Statistics for ML: expectation, variance, CLT, MLE": "Statistics for ML",
    "Hypothesis Testing and A/B Experiments": "Hypothesis Testing",
    "Information Theory: entropy, KL divergence": "Information Theory",
    "Classification Metrics: precision, recall, AUC": "Precision and Recall",
    "Naive Bayes, LDA and KNN": "Naive Bayes and KNN",
    "Random Forest and XGBoost": "Forests and XGBoost",
    "Beyond Linearity: polynomials, splines, GAMs": "Beyond Linearity",
    "Clustering and Mixture Models: K-means, GMM": "Clustering and GMM",
    "PCA and Dimensionality Reduction": "PCA and Reduction",
    "Text and Ranking: TF-IDF, BM25": "TF-IDF and BM25",
    "Time Series and Survival Analysis": "Time Series",
    "Neurons, Activations and Backprop": "Neurons and Backprop",
    "Optimizers and LR Schedules: SGD, Adam": "Optimizers: SGD, Adam",
    "Regularization and Losses: dropout, label smoothing": "Dropout and Losses",
    "Training Mechanics: mixed precision, checkpointing": "Training Mechanics",
    "Distillation, Pruning and Numerical Stability": "Distillation, Pruning",
    "Classical Computer Vision": "Classical Vision",
    "Object Detection and Segmentation": "Object Detection",
    "RNNs, LSTMs and GRUs": "RNNs, LSTMs, GRUs",
    "Autoencoders, VAEs, GANs and Contrastive Learning": "Autoencoders and GANs",
    "Learning with Fewer Labels": "Few-Label Learning",
    "First Language Models: bigram, MLP, perplexity": "First Language Models",
    "Positions and Long Context: RoPE": "RoPE and Long Context",
    "Efficient Attention: Flash, GQA": "Flash Attention, GQA",
    "State Space Models: Mamba": "Mamba and SSMs",
    "Training and Serving MoE": "MoE Training, Serving",
    "Pretraining at Scale: scaling laws, distributed training": "Pretraining at Scale",
    "Supervised Fine-Tuning and LoRA": "SFT and LoRA",
    "Preference Alignment: RLHF, DPO": "RLHF and DPO",
    "RL for LLMs: PPO, GRPO": "PPO and GRPO",
    "Embedding Models, Retrieval and RAG": "Embeddings and RAG",
    "Frontier Architectures": "Frontier Models",
    "Diffusion: DDPM to flow matching": "Diffusion Models",
    "Video, World Models and Latent Actions": "World Models",
    "MDPs and Dynamic Programming": "MDPs and DP",
    "Monte Carlo, TD Learning and n-step Methods": "Monte Carlo and TD",
    "Function Approximation": "Function Approx.",
    "Policy Gradients and Actor-Critic": "Policy Gradients",
    "Deep RL and Self-Play: DQN, AlphaGo": "DQN and AlphaGo",
    "RL Systems and Sim-to-Real": "RL Systems",
    "Node Embeddings and Link Prediction": "Node Embeddings",
    "Latency, Throughput and the Roofline": "Latency and Roofline",
    "KV Cache, Paging, Batching and Scheduling": "KV Cache and Batching",
    "Decode Kernels and Fusion": "Decode Kernels",
    "Parallelism and Disaggregation": "Parallelism",
    "Serving Operations and MLOps": "Serving and MLOps",
    "Serving at DeepSeek Scale": "Serving at Scale",
    "Attention Kernels and Triton": "Attention and Triton",
    "Graph IR, Rewrites and the Scheduler": "Graph IR and Rewrites",
    "Codegen: tiling, GPU mapping": "Codegen and Tiling",
    "Proxies, Privacy, Fairness and Gates": "Fairness and Privacy",
    "SQL Intermediate: joins, windows, product metrics": "SQL Joins and Windows",
    "SQL Hard: retention, streaks": "SQL Hard Problems",
    "Arrays, Strings and Two Pointers": "Arrays and Strings",
    "Hashing, Heaps, Stacks and Queues": "Hashing and Heaps",
    "Trees, Linked Lists and Tries": "Trees and Tries",
    "Graphs, Grids and Dynamic Programming": "Graphs and DP",
    "Math Drills and Robotics Basics": "Math and Robotics",
    "The Interview Framework": "Interview Framework",
    "Data Pipelines and Feature Stores": "Feature Stores",
    "Online vs Batch Serving": "Online vs Batch",
    "A/B Testing and Drift Monitoring": "A/B Tests and Drift",
    "Design YouTube/Netflix Recommendations": "Recommendation System",
    "Design Search Ranking": "Search Ranking",
    "Design Fraud Detection": "Fraud Detection",
    "Design Ad Click Prediction": "Ad Click Prediction",
    "Design a ChatGPT-style RAG Chatbot": "RAG Chatbot",
}

FREE_TITLES: set[str] = {
    "Welcome",
    "How Netflix Picks Your Next Show",
    "How ChatGPT Answers You",
    "How Uber Predicts Your ETA and Price",
    "Vectors and Matrices",
    "Linear Regression",
    "Data, Splits and Baselines",
    "Regression Metrics and Diagnosis",
    "Regularization: L1, L2, Ridge, Lasso",
}

DIFFICULTY_DEFAULTS: list[tuple[str, str]] = [
    ("Intro", "Beginner"),
    ("1.1", "Beginner"),
    ("1.2", "Intermediate"),
    ("1.3", "Beginner"),
    ("1.4", "Intermediate"),
    ("2.1", "Beginner"),
    ("2.2", "Intermediate"),
    ("2.3", "Intermediate"),
    ("3.1", "Intermediate"),
    ("3.2", "Advanced"),
    ("3.3", "Intermediate"),
    ("3.4", "Intermediate"),
    ("Part 4", "Advanced"),
    ("Part 5", "Intermediate"),
    ("Part 6", "Intermediate"),
    ("Part 7", "Advanced"),
    ("Part 8", "Advanced"),
    ("Part 9", "Advanced"),
    ("Part 10", "Intermediate"),
    ("11.1", "Beginner"),
    ("11.2", "Intermediate"),
    ("12.1", "Intermediate"),
    ("12.2", "Advanced"),
]

DIFFICULTY_OVERRIDES: dict[str, str] = {
    "Statistics for ML: expectation, variance, CLT, MLE": "Beginner",
    "Gaussian Inference": "Advanced",
    "Random Forest and XGBoost": "Intermediate",
    "SVM and Kernels": "Intermediate",
    "Text and Ranking: TF-IDF, BM25": "Beginner",
    "JAX and tinygrad": "Intermediate",
    "Distillation, Pruning and Numerical Stability": "Advanced",
    "Classical Computer Vision": "Beginner",
    "Autoencoders, VAEs, GANs and Contrastive Learning": "Advanced",
    "Learning with Fewer Labels": "Advanced",
    "Tokenization: BPE": "Beginner",
    "Token Embeddings": "Beginner",
    "Preference Alignment: RLHF, DPO": "Advanced",
    "RL for LLMs: PPO, GRPO": "Advanced",
    "Continual Learning": "Advanced",
    "Interpretability": "Advanced",
    "Multimodal Models": "Advanced",
    "Frontier Architectures": "Advanced",
    "Bandits": "Beginner",
    "Function Approximation": "Advanced",
    "Policy Gradients and Actor-Critic": "Advanced",
    "Deep RL and Self-Play: DQN, AlphaGo": "Advanced",
    "RL Systems and Sim-to-Real": "Advanced",
    "CUDA Basics": "Intermediate",
    "SQL Intermediate: joins, windows, product metrics": "Intermediate",
    "SQL Hard: retention, streaks": "Advanced",
    "Math Drills and Robotics Basics": "Intermediate",
    "Arrays, Strings and Two Pointers": "Beginner",
    "Graphs, Grids and Dynamic Programming": "Advanced",
}

# Hand-authored richer summaries and bespoke step specs for flagship lessons
CUSTOM_LESSONS: dict[str, dict] = {
    "linear-regression": {
        "summary": "Fit a straight line to house prices: the model, squared-error loss, gradient descent, and closed-form solution.",
        "family": "scatter",
        "chips": [["n", "Samples"], ["w", "Slope w"], ["b", "Intercept b"], ["rmse", "RMSE"]],
        "learn": [
            ["How linear regression maps features to continuous targets via slope and intercept", 1],
            ["Why residuals are squared in Mean Squared Error (MSE)", 3],
            ["How gradient descent steps down the convex loss bowl", 4],
            ["When to use the normal equation vs iterative optimization", 5],
        ],
        "steps": [
            {
                "name": "Problem",
                "tag": "PROBLEM",
                "title": "Predicting a continuous price from house size",
                "body": [
                    "Suppose we record historical sales of 8 homes, plotting square footage on the horizontal axis and sale price on the vertical axis.",
                    "Because larger homes tend to command higher prices, we want a mathematical regression rule that estimates price for an unseen house size."
                ],
                "key": "Regression learns a continuous numeric mapping from input features to a real-valued target.",
                "interview": "Clarify regression (continuous outputs) vs classification (discrete labels) before selecting loss metrics.",
                "stats": {"n": "8"},
            },
            {
                "name": "Candidates",
                "tag": "CONCEPT",
                "title": "Every (w, b) pair defines a candidate line",
                "body": [
                    "A 1D linear model predicts y_hat = w * x + b, where slope w controls steepness and intercept b sets the baseline when x = 0.",
                    "Infinite candidate lines cross the scatter plot—training means choosing the pair (w, b) that matches the observed data best."
                ],
                "key": "Training linear regression means finding optimal parameters w and b rather than hardcoding rules.",
                "interview": "Features are observed inputs; weights w and bias b are learned parameters.",
                "stats": {},
            },
            {
                "name": "Fitted line",
                "tag": "MATH",
                "title": "Interpreting slope w = 100 and intercept b = 50",
                "body": [
                    "With fitted parameters price = 100 * size_k + 50, every extra 1,000 square feet adds $100k to the predicted sale price.",
                    "For a 2,500 sqft home (x = 2.5), the model predicts 100 * 2.5 + 50 = $300k."
                ],
                "key": "Slope measures marginal sensitivity per unit change in a feature while holding others fixed.",
                "interview": "In multiple regression, collinearity can destabilize individual coefficient signs even when predictions look good.",
                "stats": {"w": "100", "b": "50"},
            },
            {
                "name": "Residuals",
                "tag": "MATH",
                "title": "Measuring error with signed residuals and MSE",
                "body": [
                    "For each observation, the residual e_i = y_i - y_hat_i is the vertical miss between actual sale price and the fitted line.",
                    "Squaring each residual prevents positive and negative errors from cancelling out and penalizes large misses quadratically, yielding MSE = (1/N) * sum((y_i - y_hat_i)^2)."
                ],
                "key": "MSE equals average squared error; taking its square root (RMSE) restores original dollar units.",
                "interview": "Minimizing MSE corresponds to Maximum Likelihood Estimation under Gaussian i.i.d. residual noise.",
                "stats": {"rmse": "$20k"},
            },
            {
                "name": "Optimize",
                "tag": "SYSTEM",
                "title": "Gradient descent vs. the normal equation",
                "body": [
                    "MSE forms a smooth convex bowl in parameter space. Gradient descent starts at an initial guess and steps opposite the gradient: w <- w - lr * dL/dw.",
                    "For small feature counts d, the closed-form normal equation w = (X^T X)^(-1) X^T y solves directly in O(d^3), whereas gradient descent scales cleanly to millions of features."
                ],
                "key": "Use iterative optimization (SGD/Adam) for high-dimensional or streaming data; closed-form solvers suit small dense matrices.",
                "interview": "Always mention feature scaling: unscaled features stretch the loss bowl into narrow ellipses and slow gradient descent.",
                "stats": {},
            },
            {
                "name": "Assumptions",
                "tag": "RECAP",
                "title": "Linearity, outliers, and generalization",
                "body": [
                    "Linear regression assumes an approximately linear relationship, independent errors, and roughly constant residual variance (homoscedasticity).",
                    "Because squared residuals amplify extreme points, a single outlier can tilt the fitted line—evaluate on held-out data and inspect residual plots."
                ],
                "key": "Check residual plots and switch to Huber loss or regularized models when outliers or non-linear curves appear.",
                "interview": "Pair RMSE with MAE on skewed price targets to detect outlier-driven skew.",
                "stats": {},
            },
        ],
    },
    "how-netflix-picks-your-next-show": {
        "summary": "Build a multi-stage recommendation pipeline from raw click events and 15,000 titles down to personalized homepage rows.",
        "family": "pipeline",
        "chips": [["cat", "Catalog"], ["cand", "Candidates"], ["rank", "Ranked"], ["lat", "Latency"]],
        "learn": [
            ["Why large-scale recommendation splits into retrieval and ranking stages", 1],
            ["How implicit signals (watch completion, skips) train user/item embeddings", 2],
            ["How two-tower retrieval narrows 15,000 titles in milliseconds", 3],
            ["How cold start and diversity re-ranking shape final homepage rows", 5],
        ],
        "steps": [
            {
                "name": "The problem",
                "tag": "PROBLEM",
                "title": "15,000 titles narrowed to ~40 personalized rows",
                "body": [
                    "Every time a viewer opens the app, the system must select and order roughly 40 rows from a catalog of 15,000+ titles in under 200 ms.",
                    "Scoring every title with a heavy deep model per request is too slow, so modern recommenders decompose the task into fast stages."
                ],
                "key": "Production recommendation balances relevance, diversity, and strict tail-latency budgets.",
                "interview": "Start system design answers by framing scale (catalog size, QPS) and latency SLOs.",
                "stats": {"cat": "15,000"},
            },
            {
                "name": "Signals",
                "tag": "CONCEPT",
                "title": "Implicit feedback outweighs sparse star ratings",
                "body": [
                    "Users rarely click explicit thumbs-up buttons, but every play start, completion percentage, rewind, search query, and quick abandon provides dense implicit signals.",
                    "Positive engagement (finishing an episode) and negative friction (abandoning after 90 seconds) form training labels."
                ],
                "key": "Watch-time completion and session retention are stronger behavioral labels than explicit ratings alone.",
                "interview": "Address position bias: top-left thumbnails receive clicks simply by visibility unless logged with propensity.",
                "stats": {},
            },
            {
                "name": "Candidates",
                "tag": "SYSTEM",
                "title": "Two-tower retrieval filters 15,000 -> 500 candidates",
                "body": [
                    "A user encoder maps watch history and device context into a dense vector u, while an item encoder maps title metadata into vector v.",
                    "Approximate Nearest Neighbor (ANN) search retrieves the top 500 candidates by dot product or cosine similarity in under 15 ms."
                ],
                "key": "Two-tower architectures precompute item embeddings offline so online retrieval reduces to fast vector lookup.",
                "interview": "Contrast sparse retrieval (co-visitation, BM25) with dense two-tower embeddings for complementary recall.",
                "stats": {"cand": "500"},
            },
            {
                "name": "Ranking",
                "tag": "MATH",
                "title": "Fine-grained multi-task scoring (500 -> 40)",
                "body": [
                    "The ranking model inspects rich cross-features (user-genre affinity, time of day, recency, collaborative filtering scores) for the 500 candidates.",
                    "Multi-head objectives predict P(click), expected watch duration, and long-term completion."
                ],
                "key": "Heavy feature crosses run only on the small candidate funnel after retrieval.",
                "interview": "Explain why combining short-term click probability with long-term watch-time avoids clickbait.",
                "stats": {"rank": "40 rows"},
            },
            {
                "name": "Cold start",
                "tag": "CONCEPT",
                "title": "Handling brand-new users and newly released shows",
                "body": [
                    "New titles have zero interaction logs, and new accounts lack watch history. Content features (cast, synopsis embeddings, trailer tags) bridge the gap.",
                    "Controlled exploration (bandits) allocates small traffic slices to fresh titles to gather unbiased feedback."
                ],
                "key": "Content-based embeddings plus exploration bandits solve cold start without waiting weeks for logs.",
                "interview": "Mention separate warm-item and cold-item candidate generators merged before ranking.",
                "stats": {},
            },
            {
                "name": "Serving",
                "tag": "RECAP",
                "title": "Page assembly, diversity, and feedback loop",
                "body": [
                    "A final re-ranker enforces row diversity (avoiding five identical crime thrillers in row 1) and selects personalized artwork.",
                    "Impression and playback events stream back into feature stores and offline A/B evaluation."
                ],
                "key": "End-to-end systems close the loop: retrieval -> ranking -> diversity re-ranking -> telemetry.",
                "interview": "Tie offline AUC/NDCG improvements back to online A/B guardrails like stream starts and churn.",
                "stats": {"lat": "140 ms"},
            },
        ],
    },
}


def slugify(text: str) -> str:
    s = text.lower().replace("&", " and ")
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


def _resolve_difficulty(title: str, part: str, chapter: str | None) -> str:
    if title in DIFFICULTY_OVERRIDES:
        return DIFFICULTY_OVERRIDES[title]
    key = (chapter or part).strip()
    for prefix, diff in DIFFICULTY_DEFAULTS:
        if key.startswith(prefix):
            return diff
    return "Intermediate"


def _pick_family(part: str, title: str) -> str:
    tl = title.lower()
    if any(k in tl for k in ["regression", "regularization", "gradient", "split", "metric", "linearity", "time series", "gaussian"]):
        return "scatter"
    if any(k in tl for k in ["matrix", "matrices", "vector", "attention", "cuda", "triton", "kernel", "roofline", "kv cache", "compiler", "ir", "pca", "tf-idf"]):
        return "matrix"
    if any(k in tl for k in ["neural", "mlp", "pytorch", "jax", "cnn", "rnn", "transformer", "token", "gpt", "diffusion", "gnn", "message passing", "lora", "rl", "policy", "dqn"]):
        return "neural"
    return "pipeline"


def _generate_generic_lesson(title: str, part: str, chapter: str | None, difficulty: str) -> dict:
    family = _pick_family(part, title)
    area = chapter or part
    step_names = ["Problem", "Intuition", "Mechanism", "Math & Loss", "Scale", "Interview"]
    svgs = build_stage_steps(family, title, step_names)

    summary = f"Master {title}: core mechanics, mathematical formulation, practical tradeoffs, and ML interview perspective."
    chips = [
        ["scope", "Module"],
        ["core", "Mechanism"],
        ["metric", "Key Metric"],
        ["slo", "Complexity"],
    ]
    learn = [
        [f"Core motivation and failure modes solved by {title}", 1],
        [f"Internal computation and objective behind {title}", 3],
        ["Practical scaling limits, memory/latency tradeoffs, and diagnostics", 4],
        ["How to structure crisp interview explanations and follow-up tradeoffs", 5],
    ]
    step_defs = [
        {
            "name": step_names[0],
            "tag": "PROBLEM",
            "title": f"Why {title} matters in modern ML systems",
            "body": [
                f"Inside {area}, {title} addresses a recurring bottleneck where naive baselines fail on accuracy, calibration, or compute efficiency.",
                "Framing the exact input data, target signal, and deployment constraint sets up every design choice that follows."
            ],
            "key": f"{title} exists to solve a concrete bottleneck in representation, optimization, or serving.",
            "interview": f"Begin by stating the baseline approach and why {title} outperforms it under real data constraints.",
            "stats": {"scope": part.split(":")[0]},
        },
        {
            "name": step_names[1],
            "tag": "CONCEPT",
            "title": f"Mental model and data representation for {title}",
            "body": [
                f"At its core, {title} transforms raw inputs or intermediate states into structured signals that downstream scoring or decision stages can exploit cleanly.",
                "Notice how normalizing scale, preserving invariants, and isolating signal from noise simplify the math."
            ],
            "key": "Clear input structure determines whether downstream optimization converges smoothly.",
            "interview": "Sketch a concrete small numeric example (2–4 points or tokens) before generalizing.",
            "stats": {"core": family.upper()},
        },
        {
            "name": step_names[2],
            "tag": "SYSTEM",
            "title": f"Step-by-step forward mechanics of {title}",
            "body": [
                f"During execution, {title} applies deterministic transforms—combining linear projections, non-linear gating, or structured state updates.",
                "Tracking shapes, intermediate tensors, and edge cases prevents silent bugs during training and serving."
            ],
            "key": "Tracing intermediate tensor shapes and boundary conditions verifies implementation correctness.",
            "interview": "Walk through one forward pass step by step and call out any hyperparameter sensitivities.",
            "stats": {},
        },
        {
            "name": step_names[3],
            "tag": "MATH",
            "title": f"Objective function, optimization, and metrics",
            "body": [
                f"Evaluating {title} requires matching the loss function to the real-world error cost—balancing bias, variance, calibration, and tail behavior.",
                "Optimization stability depends on well-conditioned gradients, appropriate regularization, and clean validation splits without data leakage."
            ],
            "key": "Align offline training loss and evaluation metrics tightly with production success criteria.",
            "interview": "Explain both what metric you optimize during training and which guardrail metrics protect production.",
            "stats": {"metric": difficulty},
        },
        {
            "name": step_names[4],
            "tag": "SYSTEM",
            "title": f"Compute bottlenecks, memory, and scaling tradeoffs",
            "body": [
                f"At production scale, {title} faces memory bandwidth, latency, or sample-complexity ceilings that dictate architecture choices.",
                "Techniques such as batching, caching, low-rank approximations, or distributed partitioning unlock order-of-magnitude speedups."
            ],
            "key": "Know whether your workload is compute-bound, memory-bandwidth-bound, or data-bound.",
            "interview": "Discuss time and space complexity (Big-O) and how behavior shifts at 100x data or QPS.",
            "stats": {"slo": "O(N) / Batched"},
        },
        {
            "name": step_names[5],
            "tag": "RECAP",
            "title": f"Summary & interview synthesis for {title}",
            "body": [
                f"You now have the full mental pipeline for {title}: problem setup, core transform, loss formulation, and scaling strategy.",
                "In technical interviews, contrast it explicitly against simpler baselines and name one concrete failure mode with its mitigation."
            ],
            "key": f"Combine intuition, math, and operational tradeoffs whenever discussing {title}.",
            "interview": "Close with monitoring: drift checks, ablation testing, and rollback safety.",
            "stats": {},
        },
    ]

    steps = []
    for idx, s in enumerate(step_defs):
        d_svg, m_svg, hides = svgs[idx]
        steps.append(
            {
                "name": s["name"],
                "tag": s["tag"],
                "title": s["title"],
                "body": s["body"],
                "key": s["key"],
                "interview": s["interview"],
                "svg": d_svg,
                "svgM": m_svg,
                "stats": s["stats"],
                "hide": hides,
            }
        )

    return {
        "summary": summary,
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": [["var(--vio)", "request / flow"], ["var(--ok)", "signal / data"], ["var(--acc)", "model / output"]],
        "chips": chips,
        "learn_checkpoints": learn,
        "steps": steps,
    }


def build_curriculum_records(glossary_records: list[dict]) -> list[dict]:
    records: list[dict] = []
    global_n = 0

    for part_idx, (part_title, chapters) in enumerate(CURRICULUM_TREE):
        part_slug = "intro" if part_title == "Intro" else slugify(part_title.split(": ", 1)[-1])
        local_n = 0
        for chapter_title, titles in chapters:
            for title in titles:
                global_n += 1
                local_n += 1
                slug = slugify(title)
                difficulty = _resolve_difficulty(title, part_title, chapter_title)
                duration = 5 if difficulty == "Advanced" else 4
                is_free = title in FREE_TITLES

                if title == "Welcome":
                    payload = {
                        "summary": "Byte-sized animated lessons taking you from machine learning basics to LLMs and ML system design.",
                        "view_box": "0 0 920 460",
                        "mobile_view_box": "0 0 400 472",
                        "legend": False,
                        "chips": [],
                        "learn_checkpoints": [],
                        "steps": [],
                    }
                elif slug in CUSTOM_LESSONS:
                    spec = CUSTOM_LESSONS[slug]
                    svgs = build_stage_steps(spec["family"], title, [s["name"] for s in spec["steps"]])
                    steps = []
                    for i, s in enumerate(spec["steps"]):
                        d_svg, m_svg, hides = svgs[i]
                        steps.append({**s, "svg": d_svg, "svgM": m_svg, "hide": hides})
                    payload = {
                        "summary": spec["summary"],
                        "view_box": "0 0 920 460",
                        "mobile_view_box": "0 0 400 472",
                        "legend": False if spec["family"] == "scatter" else [["var(--vio)", "request path"], ["var(--ok)", "data / signals"], ["var(--acc)", "ranking / output"]],
                        "chips": spec["chips"],
                        "learn_checkpoints": spec["learn"],
                        "steps": steps,
                    }
                else:
                    payload = _generate_generic_lesson(title, part_title, chapter_title, difficulty)

                # Attach relevant glossary entries (global + lesson-matched)
                lesson_glossary = [
                    {
                        "m": g["aliases_pattern"],
                        "t": g["term"],
                        "d": g["definition"],
                        "slug": g["slug"],
                    }
                    for g in glossary_records
                ]

                records.append(
                    {
                        "slug": slug,
                        "title": title,
                        "short_title": SHORT_LABELS.get(title, title),
                        "part_slug": part_slug,
                        "part_title": part_title,
                        "part_order": part_idx,
                        "chapter_title": chapter_title,
                        "local_order": local_n,
                        "global_order": global_n,
                        "duration_minutes": duration,
                        "difficulty": difficulty,
                        "is_free": is_free,
                        "is_published": True,
                        "summary": payload["summary"],
                        "view_box": payload["view_box"],
                        "mobile_view_box": payload["mobile_view_box"],
                        "legend": payload["legend"],
                        "chips": payload["chips"],
                        "learn_checkpoints": payload["learn_checkpoints"],
                        "steps": payload["steps"],
                        "glossary_terms": lesson_glossary,
                    }
                )
    return records
