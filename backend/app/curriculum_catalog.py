"""Clean-room 110-lesson + Intro curriculum catalog for ByteML.

Generates all 12 Parts + Intro (111 entries total including Welcome) with
original explanations, mathematical takeaways, interview angles, stat chips,
learning checkpoints, and cumulative SVG diagrams.
"""

import re
from .curriculum_data import ALL_LESSON_SPECS, TOPICS_CATALOG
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
                        "prerequisite_slugs": [],
                        "related_slugs": [
                            "how-netflix-picks-your-next-show",
                            "how-chatgpt-answers-you",
                            "how-uber-predicts-your-eta-and-price",
                        ],
                        "practical_applications": [],
                        "common_mistakes": [],
                    }
                else:
                    if slug not in ALL_LESSON_SPECS:
                        raise KeyError(f"Missing bespoke lesson specification for slug={slug!r}")
                    spec = ALL_LESSON_SPECS[slug]
                    svgs = build_stage_steps(spec["family"], title, [s["name"] for s in spec["steps"]])
                    steps = []
                    for i, s in enumerate(spec["steps"]):
                        d_svg, m_svg, hides = svgs[i]
                        steps.append(
                            {
                                **s,
                                "stats": s.get("stats", {}),
                                "svg": d_svg,
                                "svgM": m_svg,
                                "hide": hides,
                            }
                        )
                    payload = {
                        "summary": spec["summary"],
                        "view_box": spec.get("view_box", "0 0 920 460"),
                        "mobile_view_box": spec.get("mobile_view_box", "0 0 400 472"),
                        "legend": spec["legend"]
                        if "legend" in spec
                        else (
                            False
                            if spec["family"] == "scatter"
                            else [["var(--vio)", "request path"], ["var(--ok)", "data / signals"], ["var(--acc)", "ranking / output"]]
                        ),
                        "chips": spec["chips"],
                        "learn_checkpoints": spec["learn"],
                        "steps": steps,
                        "prerequisite_slugs": spec.get("prerequisite_slugs", []),
                        "related_slugs": spec.get("related_slugs", []),
                        "practical_applications": spec.get("practical_applications", []),
                        "common_mistakes": spec.get("common_mistakes", []),
                    }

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
                        "prerequisite_slugs": payload["prerequisite_slugs"],
                        "related_slugs": payload["related_slugs"],
                        "practical_applications": payload["practical_applications"],
                        "common_mistakes": payload["common_mistakes"],
                    }
                )
    return records


def build_topic_records() -> list[dict]:
    """Return structured topic metadata records for all 13 Curriculum Topics (Intro + Parts 1..12)."""
    topic_rows: list[dict] = []
    for part_idx, (part_title, chapters) in enumerate(CURRICULUM_TREE):
        part_slug = "intro" if part_title == "Intro" else slugify(part_title.split(": ", 1)[-1])
        meta = TOPICS_CATALOG.get(part_slug, {})
        fallback_subtopics = [
            {"title": ch_title, "description": ""}
            for ch_title, _titles in chapters
            if ch_title
        ]
        topic_rows.append(
            {
                "part_slug": part_slug,
                "part_title": part_title,
                "part_order": part_idx,
                "introduction": meta.get("introduction", ""),
                "learning_objectives": meta.get("learning_objectives", []),
                "prerequisite_slugs": meta.get("prerequisite_slugs", []),
                "subtopics_meta": meta.get("subtopics_meta") or fallback_subtopics,
                "related_topic_slugs": meta.get("related_topic_slugs", []),
                "summary": meta.get("summary", ""),
                "practical_applications": meta.get("practical_applications", []),
            }
        )
    return topic_rows
