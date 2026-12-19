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
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["n", "Samples"], ["w", "Slope w"], ["b", "Intercept b"], ["rmse", "RMSE"]],
        "learn": [
            ["How linear regression maps features to continuous targets via slope and intercept", 1],
            ["Why residuals are squared in Mean Squared Error (MSE)", 5],
            ["How gradient descent steps down the convex loss bowl", 6],
            ["When to use the normal equation vs iterative optimization", 7],
            ["How to implement OLS and test parameter intuition in Python", 8],
        ],
        "steps": [
            {
                "name": "Problem",
                "tag": "PROBLEM",
                "title": "Predicting a continuous price from house size",
                "body": [
                    "Suppose we record historical sales of 8 homes, plotting square footage <code>x</code> on the horizontal axis and sale price <code>y</code> on the vertical axis.",
                    "Because larger homes tend to command higher prices, we want a continuous regression rule instead of discrete buckets."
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
                    "A 1D linear model predicts <code>y_hat = w * x + b</code>, where slope <code>w</code> controls steepness and intercept <code>b</code> sets the baseline when <code>x = 0</code>.",
                    "Infinite candidate lines cross the scatter plot—training means choosing the pair <code>(w, b)</code> that fits the observed data best."
                ],
                "key": "Training linear regression means finding optimal learned parameters w and b rather than hardcoding heuristics.",
                "interview": "Features are observed inputs; weights w and bias b are learned parameters.",
                "stats": {},
            },
            {
                "name": "Fitted line",
                "tag": "MATH",
                "title": "Interpreting slope w = 100 and intercept b = 50",
                "body": [
                    "With fitted parameters <code>price = 100 * size_k + 50</code>, every extra 1,000 square feet adds $100k to the predicted sale price.",
                    "For a 2,500 sqft home (<code>x = 2.5</code>), the model outputs <code>100 * 2.5 + 50 = $300k</code>."
                ],
                "key": "Slope measures marginal sensitivity per unit change in a feature while holding other features fixed.",
                "interview": "In multiple regression, collinearity can destabilize individual coefficient signs even when predictions look good.",
                "stats": {"w": "100", "b": "50"},
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Using price = 100 * size_k + 50 ($k), what does the model predict for a 3,200 sqft house (size_k = 3.2)?",
                    "options": ["$270k", "$320k", "$370k", "$420k"],
                    "correct_index": 2,
                    "hint": "Substitute x = 3.2 into 100 * x + 50.",
                    "explanation": "100 * 3.2 + 50 = 320 + 50 = $370k."
                },
            },
            {
                "name": "Residuals",
                "tag": "MATH",
                "title": "Measuring error with signed residuals",
                "body": [
                    "For each home <code>i</code>, the residual <code>e_i = y_i - y_hat_i</code> is the signed vertical miss between the true sale price and the fitted line.",
                    "Positive residuals lie above the line (under-prediction) and negative residuals lie below it (over-prediction)."
                ],
                "key": "If you summed raw residuals directly, positive and negative errors would cancel out.",
                "stats": {},
            },
            {
                "name": "MSE Loss",
                "tag": "MATH",
                "title": "Squaring residuals creates a smooth convex objective",
                "body": [
                    "Mean Squared Error computes <code>MSE = (1/N) * sum((y_i - y_hat_i)^2)</code>, making every term non-negative and penalizing large misses quadratically.",
                    "Taking the square root yields <code>RMSE = sqrt(MSE)</code> back in original dollar units."
                ],
                "key": "MSE equals average squared error; RMSE restores the original target units ($k).",
                "interview": "Minimizing MSE corresponds to Maximum Likelihood Estimation under Gaussian i.i.d. residual noise.",
                "stats": {"rmse": "$20k"},
            },
            {
                "name": "Gradient step",
                "tag": "SYSTEM",
                "title": "Stepping down the convex MSE bowl with gradient descent",
                "body": [
                    "Because MSE is quadratic in <code>(w, b)</code>, its loss surface is a single smooth bowl with one global minimum.",
                    "Each step nudges parameters opposite the slope: <code>w <- w - lr * dL/dw</code> and <code>b <- b - lr * dL/db</code>."
                ],
                "key": "A well-tuned learning rate shrinks loss monotonically; too large a rate overshoots and diverges.",
                "interview": "Always mention feature scaling: unscaled features stretch the bowl into narrow ellipses and slow GD.",
                "stats": {},
            },
            {
                "name": "Normal eq.",
                "tag": "MATH",
                "title": "Direct closed-form solution via matrix projection",
                "body": [
                    "Setting <code>grad_w MSE = 0</code> yields the Normal Equation: <code>w* = (X^T X)^(-1) X^T y</code>.",
                    "It solves in one shot in <code>O(d^3)</code> without choosing a learning rate, provided <code>d</code> (features) fits comfortably in memory."
                ],
                "key": "Use the normal equation (or QR/SVD) for small dense matrices; use SGD/Adam when n or d is huge.",
                "stats": {},
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does standard gradient descent often replace (X^T X)^(-1) X^T y when d = 50,000 features?",
                    "options": [
                        "Matrix inversion costs O(d^3) time and O(d^2) memory, which explodes at high dimension",
                        "The normal equation only works for binary classification targets",
                        "Gradient descent ignores outliers automatically",
                        "The normal equation requires a learning rate schedule"
                    ],
                    "correct_index": 0,
                    "hint": "Think about the cost of forming and inverting a 50,000 x 50,000 matrix.",
                    "explanation": "Inverting X^T X scales cubically O(d^3) in feature count and quadratically in memory, whereas SGD scales linearly per step."
                },
            },
            {
                "name": "Code idea",
                "tag": "CODE",
                "title": "Gradient descent & Normal Equation in 14 lines of NumPy",
                "body": [
                    "Notice how directly the math translates into vectorized NumPy: predictions, residuals, gradients, and weight updates each take one line.",
                    "In production libraries like scikit-learn, <code>LinearRegression</code> delegates to LAPACK SVD rather than explicit matrix inversion for numerical stability."
                ],
                "code": {
                    "language": "python",
                    "title": "linear_regression_gd.py",
                    "snippet": "import numpy as np\n\ndef fit_gd(X, y, lr=0.05, steps=500):\n    w = np.zeros(X.shape[1])\n    b = 0.0\n    for _ in range(steps):\n        err = (X @ w + b) - y\n        w -= lr * (2 / len(y)) * (X.T @ err)\n        b -= lr * (2 / len(y)) * err.mean()\n    return w, b"
                },
                "key": "Vectorized dot products X @ w replace Python loops across all samples simultaneously.",
                "stats": {},
            },
            {
                "name": "Assumptions",
                "tag": "RECAP",
                "title": "Linearity, outliers, and held-out generalization",
                "body": [
                    "OLS assumes linear additive structure, independent errors, and roughly constant residual variance (homoscedasticity).",
                    "Because squared residuals amplify extreme points, inspect residual plots and switch to Huber loss or regularization when outliers or collinearity appear."
                ],
                "key": "Pair RMSE with MAE and check held-out residuals before shipping any linear model.",
                "interview": "Mention Huber loss as a smooth bridge between L2 (MSE) sensitivity and L1 (MAE) outlier robustness.",
                "stats": {},
            },
        ],
    },
    "how-netflix-picks-your-next-show": {
        "summary": "Build a multi-stage recommendation pipeline from raw click events and 15,000 titles down to personalized homepage rows.",
        "family": "pipeline",
        "view_box": "0 0 920 520",
        "mobile_view_box": "0 0 400 472",
        "legend": [["var(--vio)", "request / flow"], ["var(--ok)", "signals / data"], ["var(--acc)", "ranking / output"]],
        "chips": [["cat", "Catalog"], ["sig", "Signals"], ["cand", "Candidates"], ["rank", "Ranked"], ["lat", "Latency"]],
        "learn": [
            ["Why large-scale recommendation splits into retrieval and ranking stages", 1],
            ["How implicit signals (watch completion, skips) train user/item embeddings", 2],
            ["How two-tower ANN retrieval narrows 15,000 titles in under 15 ms", 4],
            ["How cold start, artwork personalization, and diversity re-ranking work", 6],
            ["How online telemetry closes the continuous feedback loop", 9],
        ],
        "steps": [
            {
                "name": "The problem",
                "tag": "PROBLEM",
                "title": "15,000 titles narrowed to ~40 personalized rows",
                "body": [
                    "Every time a viewer opens the app, the system must select and order roughly 40 rows from a catalog of <code>15,000+</code> titles within a strict <code>&lt; 200 ms</code> tail-latency budget.",
                    "Running a deep neural network across all 15,000 items for every single request would blow the latency budget immediately."
                ],
                "key": "Production recommendation decomposes into fast candidate funnel stages.",
                "interview": "Start system design answers by framing catalog scale, QPS, and tail latency SLOs.",
                "stats": {"cat": "15,000"},
            },
            {
                "name": "Signals",
                "tag": "CONCEPT",
                "title": "Implicit feedback outweighs sparse star ratings",
                "body": [
                    "Viewers rarely submit explicit ratings, but every play start, completion percentage, rewind, search query, and quick 90-second abandon emits dense telemetry.",
                    "Watch completion and repeat binges become strong positive labels while immediate skips signal negative fit."
                ],
                "key": "Completion rate and session retention provide 100x more training signal than thumbs-up clicks.",
                "interview": "Call out position bias: top-left thumbnails get clicked merely by placement unless debiasing is modeled.",
                "stats": {"sig": "Completion %"},
            },
            {
                "name": "Features",
                "tag": "SYSTEM",
                "title": "Offline catalog vs. real-time session context",
                "body": [
                    "Static item metadata (genre, cast, pacing, release year) updates slowly in batch pipelines, while session context (device, time of day, last 3 plays) arrives in real time.",
                    "Feature stores precompute embeddings offline so online serving only reads lightweight lookup keys."
                ],
                "key": "Splitting slow item features from fast session features keeps inference under tens of milliseconds.",
                "stats": {},
            },
            {
                "name": "Retrieval",
                "tag": "SYSTEM",
                "title": "Two-tower retrieval filters 15,000 -> 500 candidates",
                "body": [
                    "A User Tower maps viewer history into vector <code>u</code>, while an Item Tower embeds title attributes into vector <code>v</code>.",
                    "Approximate Nearest Neighbor (ANN / HNSW / IVF) search returns the top <code>500</code> candidates by dot product <code>u · v</code> in under 15 ms."
                ],
                "key": "Precomputing all item vectors offline turns millions of comparisons into one fast ANN index lookup.",
                "interview": "Combine dense two-tower embeddings with sparse co-visitation lists for complementary recall.",
                "stats": {"cand": "500"},
            },
            {
                "name": "Ranking",
                "tag": "MATH",
                "title": "Multi-task scoring narrows 500 -> 40 top candidates",
                "body": [
                    "Once down to 500 candidates, a richer deep ranker computes explicit user-item cross features (affinity to director, binge probability, recency).",
                    "Multi-head outputs predict <code>P(play)</code>, expected watch duration, and multi-episode retention."
                ],
                "key": "Expensive feature crosses run only on the 500-item candidate funnel.",
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does the ranking stage score 500 retrieved candidates instead of all 15,000 catalog items?",
                    "options": [
                        "So heavy cross-features and multi-head neural scoring finish inside the <200 ms latency budget",
                        "Because ANN indexes cannot return more than 500 items mathematically",
                        "To avoid logging impressions to the feedback store",
                        "Because users only watch 500 shows per year"
                    ],
                    "correct_index": 0,
                    "hint": "Recall the compute tradeoff between lightweight inner-product retrieval and heavy cross-feature ranking.",
                    "explanation": "Filtering to 500 candidates cuts ranking compute by 30x+, keeping expensive cross-feature scoring within strict tail-latency SLOs."
                },
                "stats": {"rank": "40 rows"},
            },
            {
                "name": "Cold start",
                "tag": "CONCEPT",
                "title": "Bootstrapping brand-new releases and new viewers",
                "body": [
                    "Newly dropped shows have zero watch logs, and brand-new subscribers lack history.",
                    "Content-based embeddings (synopsis text, trailer frames, cast graphs) plus contextual bandits explore small traffic slices safely."
                ],
                "key": "Content features and bandit exploration avoid starvation for new titles.",
                "interview": "Describe separate warm-item and cold-item candidate generators merged before ranking.",
                "stats": {},
            },
            {
                "name": "Diversity",
                "tag": "SYSTEM",
                "title": "Slate assembly and row-level diversity constraints",
                "body": [
                    "Even if a viewer loves sci-fi thrillers, filling 10 rows with near-identical movies hurts discovery.",
                    "A re-ranker applies Maximal Marginal Relevance (MMR) or submodular rules to balance genres, fresh drops, and continue-watching."
                ],
                "key": "Greedy top-K pointwise sorting ignores overlap; listwise re-ranking optimizes the full homepage slate.",
                "stats": {},
            },
            {
                "name": "Artwork",
                "tag": "CONCEPT",
                "title": "Contextual thumbnail personalization",
                "body": [
                    "One movie often has multiple artwork stills emphasizing comedy, romance, or action.",
                    "Contextual bandits match thumbnail art to each viewer's affinity without misrepresenting the title."
                ],
                "key": "Presentation and explanation (why you see a show) strongly shape user trust and click-through.",
                "stats": {},
            },
            {
                "name": "Serving SLO",
                "tag": "SYSTEM",
                "title": "Precomputation fallbacks keep latency under 200 ms",
                "body": [
                    "If downstream ranking services spike under peak evening load, edge caches serve precomputed tier-1 slates seamlessly.",
                    "Shadow deploys and canary rollouts measure online p99 latency alongside offline NDCG."
                ],
                "key": "Graceful degradation guarantees the homepage renders fast even when a deep scorer times out.",
                "stats": {"lat": "140 ms"},
            },
            {
                "name": "Feedback",
                "tag": "RECAP",
                "title": "Closing the loop: telemetry to offline/online eval",
                "body": [
                    "Impressions, scrolls, and playback durations stream into event logs, refreshing user vectors and training datasets daily.",
                    "Every architectural change must move online guardrails like stream starts and long-term retention—not just offline AUC."
                ],
                "key": "End-to-end RecSys closes the loop: retrieval -> ranking -> diversity -> serving -> telemetry.",
                "interview": "Always contrast offline NDCG@K against online A/B retention and calibration checks.",
                "stats": {},
            },
        ],
    },
    "regularization-l1-l2-ridge-lasso": {
        "summary": "Prevent overfitting and tame large weights with Ridge (L2) and Lasso (L1) regularization penalties.",
        "family": "scatter",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["l2", "Ridge (L2)"], ["l1", "Lasso (L1)"], ["lam", "Lambda"], ["nz", "Sparsity"]],
        "learn": [
            ["Why unregularized high-degree fits memorize training noise", 1],
            ["How adding a weight-norm penalty biases parameters gently toward zero", 3],
            ["Why Ridge (L2) shrinks weights proportionally while Lasso (L1) zeros them out", 5],
            ["How cross-validation selects regularization strength lambda", 7],
            ["How Ridge and Lasso compare in scikit-learn", 8],
        ],
        "steps": [
            {
                "name": "Overfitting",
                "tag": "PROBLEM",
                "title": "When flexible weights chase noisy wiggles",
                "body": [
                    "Given noisy observations and correlated features, unregularized OLS can explode opposing coefficients (e.g. <code>w1 = +950, w2 = -948</code>) just to shave training MSE.",
                    "Train error drops near zero while validation error spikes sharply."
                ],
                "key": "Wildly large cancelling weights are a classic symptom of variance / overfitting.",
                "stats": {"l2": "Off"},
            },
            {
                "name": "Bias-variance",
                "tag": "CONCEPT",
                "title": "Trading tiny bias for huge variance reduction",
                "body": [
                    "Instead of changing the data, we penalize model complexity inside the training objective.",
                    "Constrain weight magnitude slightly so tiny noisy fluctuations in <code>x</code> cannot swing predictions wildly."
                ],
                "key": "Regularization dampens sensitivity to noisy or collinear input features.",
                "stats": {},
            },
            {
                "name": "Objective",
                "tag": "MATH",
                "title": "Adding a norm penalty weighted by lambda",
                "body": [
                    "We minimize <code>Loss = MSE(w, b) + lambda * Penalty(w)</code>. Notice bias <code>b</code> is left unpenalized.",
                    "Hyperparameter <code>lambda</code> controls how aggressively we compress weight magnitudes."
                ],
                "key": "Leave intercept b unpenalized so predictions can still shift freely to the target mean.",
                "stats": {"lam": "0.1 -> 10"},
            },
            {
                "name": "Ridge (L2)",
                "tag": "MATH",
                "title": "Squared weight penalty shrinks collinear features together",
                "body": [
                    "Ridge regression adds <code>lambda * sum(w_j^2)</code>. Its closed-form becomes <code>(X^T X + lambda * I)^(-1) X^T y</code>.",
                    "Adding <code>lambda * I</code> guarantees the matrix is invertible even when columns are perfectly correlated."
                ],
                "key": "L2 pulls all coefficients smoothly toward zero and splits weight evenly across correlated features.",
                "stats": {"l2": "Dense small w"},
            },
            {
                "name": "Lasso (L1)",
                "tag": "MATH",
                "title": "Absolute-value penalty snaps weak features to exact zero",
                "body": [
                    "Lasso adds <code>lambda * sum(|w_j|)</code>. Geometrically, the diamond L1 constraint ball has sharp corners on the coordinate axes.",
                    "MSE level contours tend to hit those corners first, zeroing out redundant weights cleanly."
                ],
                "key": "L1 performs automatic feature selection by driving irrelevant coefficients to exact 0.",
                "stats": {"l1": "Sparse", "nz": "Top features"},
            },
            {
                "name": "Comparison",
                "tag": "CONCEPT",
                "title": "Geometric intuition: circle (L2) vs. diamond (L1)",
                "body": [
                    "Every point on a smooth L2 circle has non-zero coordinates almost everywhere; L2 shrinks fast when weights are large, slowly near zero.",
                    "L1 applies a constant gradient magnitude <code>lambda</code> all the way down to zero, snapping small weights off."
                ],
                "key": "Choose Ridge when many small features matter; choose Lasso when only a sparse subset drives signal.",
                "exercise": {
                    "kind": "mcq",
                    "prompt": "You have 1,000 noisy features, only 12 of which truly predict house price, and want the model to discard irrelevant columns cleanly. Which penalty helps most?",
                    "options": [
                        "Lasso (L1) because its diamond constraint corners drive weak weights to exact zero",
                        "OLS (lambda = 0) to maximize training R^2",
                        "Penalizing only the bias term b instead of w",
                        "Increasing the learning rate without changing the loss"
                    ],
                    "correct_index": 0,
                    "hint": "Recall which norm yields exact sparsity at axis corners.",
                    "explanation": "L1 regularization has corners aligned with coordinate axes, producing exact-zero weights for irrelevant features."
                },
                "stats": {},
            },
            {
                "name": "Scaling rule",
                "tag": "SYSTEM",
                "title": "Why you MUST standardize features before Ridge or Lasso",
                "body": [
                    "Measuring size in square feet vs. square meters scales <code>w</code> by 10x—even though the physical relationship is identical.",
                    "If you skip standardization, penalty <code>lambda * w^2</code> punishes tiny-scale features unfairly."
                ],
                "key": "Always wrap Ridge/Lasso with StandardScaler inside a cross-validation pipeline.",
                "interview": "Fit StandardScaler on each training fold separately—never fit on train+val before splitting.",
                "stats": {},
            },
            {
                "name": "ElasticNet",
                "tag": "SYSTEM",
                "title": "Combining L1 and L2 for correlated feature groups",
                "body": [
                    "If two useful features are highly correlated, pure Lasso picks one arbitrarily and zeroes the other.",
                    "ElasticNet adds <code>alpha * L1 + (1 - alpha) * L2</code> to get both sparsity and grouped stability."
                ],
                "key": "ElasticNet captures L1 sparsity while retaining L2 grouping for correlated predictors.",
                "stats": {},
            },
            {
                "name": "Code idea",
                "tag": "CODE",
                "title": "Pipeline with StandardScaler and Ridge/Lasso",
                "body": [
                    "Wrapping preprocessing inside <code>make_pipeline</code> prevents validation leakage automatically during k-fold CV.",
                    "Inspect <code>coef_</code> afterward to verify which features Lasso kept vs. zeroed out."
                ],
                "code": {
                    "language": "python",
                    "title": "regularized_pipeline.py",
                    "snippet": "from sklearn.pipeline import make_pipeline\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.linear_model import RidgeCV, LassoCV\n\nridge = make_pipeline(StandardScaler(), RidgeCV(alphas=[0.1, 1.0, 10.0]))\nlasso = make_pipeline(StandardScaler(), LassoCV(cv=5, random_state=42))\nridge.fit(X_train, y_train)\nlasso.fit(X_train, y_train)"
                },
                "key": "Fit scalers inside scikit-learn Pipelines so CV folds never leak test statistics.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Production checklist for linear regularization",
                "body": [
                    "Standardize numeric features, tune <code>lambda</code> on held-out folds via log-spaced grid search, and inspect non-zero weights.",
                    "Compare validation error against unregularized OLS to confirm overfitting variance actually dropped."
                ],
                "key": "L2 stabilizes weights smoothly; L1 compresses weak weights to exact zero; ElasticNet blends both.",
                "stats": {},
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
                        "view_box": spec.get("view_box", "0 0 920 460"),
                        "mobile_view_box": spec.get("mobile_view_box", "0 0 400 472"),
                        "legend": spec["legend"] if "legend" in spec else (False if spec["family"] == "scatter" else [["var(--vio)", "request path"], ["var(--ok)", "data / signals"], ["var(--acc)", "ranking / output"]]),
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
