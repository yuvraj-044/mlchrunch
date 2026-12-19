"""Clean-room Topic specifications for Intro + Parts 1..12."""

TOPICS_CATALOG: dict[str, dict] = {
    "intro": {
        "introduction": (
            "Before diving into equations or matrix notation, step inside three real-world products powered by modern AI. "
            "Each system decomposes an open-ended real-time request into measurable signals, learned scoring models, latency budgets, and feedback loops."
        ),
        "learning_objectives": [
            "Trace an end-to-end production ML pipeline from user action to ranked output or price prediction.",
            "Distinguish cheap candidate generation (retrieval / graph pathing) from expensive deep scoring.",
            "Explain how latency SLOs (<200 ms) shape model architecture choices.",
            "Connect telemetry and online feedback back into dataset training loops.",
        ],
        "prerequisite_slugs": [],
        "subtopics_meta": [],
        "related_topic_slugs": ["classical-machine-learning", "ml-system-design", "large-language-models"],
        "summary": "Three product-first visual walkthroughs showing how recommendation feeds, autoregressive LLMs, and spatiotemporal ETA/pricing engines operate end to end.",
        "practical_applications": [
            "Streaming video homepage personalization and carousel assembly",
            "Conversational LLM token generation, tool orchestration, and KV caching",
            "Real-time mobility ETA estimation and dynamic marketplace pricing",
        ],
    },
    "classical-machine-learning": {
        "introduction": (
            "Classical Machine Learning provides the mathematical bedrock for every predictive system: vector geometry, linear modeling, "
            "leak-free evaluation splits, probabilistic reasoning, GLMs, decision tree ensembles, dimensionality reduction, and ranking."
        ),
        "learning_objectives": [
            "Formulate supervised regression and classification mathematically with vectorized linear algebra and loss functions.",
            "Prevent data leakage using honest train/validation/test, chronological, and grouped cross-validation splits.",
            "Apply Bayes' theorem, statistical hypothesis tests, and information-theoretic divergence to uncertainty estimation.",
            "Build and diagnose generalized linear models, tree ensembles (Random Forest, XGBoost), kernel SVMs, clusters, PCA, and rankers.",
        ],
        "prerequisite_slugs": ["how-netflix-picks-your-next-show", "how-uber-predicts-your-eta-and-price"],
        "subtopics_meta": [
            {
                "title": "1.1 Regression Basics",
                "description": "Vector representations, linear prediction, honest validation splits, residual diagnostics, and L1/L2 shrinkage.",
            },
            {
                "title": "1.2 Statistics and Bayesian Thinking",
                "description": "Expectation, variance, maximum likelihood, A/B hypothesis testing, Bayes updating, entropy/KL divergence, and Gaussians.",
            },
            {
                "title": "1.3 Classification and Tree Models",
                "description": "Logistic calibration, precision/recall/PR-AUC thresholds, generative vs instance learners, CART trees, bagging/boosting, and margins.",
            },
            {
                "title": "1.4 Unsupervised, Ranking and Time Series",
                "description": "Splines & GAMs, K-Means/GMM clustering, PCA projection, anomaly scores, BM25 ranking, collaborative filtering, and forecasting.",
            },
        ],
        "related_topic_slugs": ["deep-learning", "toolbox", "ml-system-design"],
        "summary": "23 foundational lessons covering tabular prediction, probabilistic modeling, tree ensembles, unsupervised clustering, search ranking, and temporal forecasting.",
        "practical_applications": [
            "Tabular credit scoring, click-through calibration, and fraud detection with XGBoost",
            "Experimentation platforms using rigorous A/B power and sequential guardrails",
            "Hybrid BM25 sparse search and matrix-factorization candidate generation",
        ],
    },
    "deep-learning": {
        "introduction": (
            "Deep Learning replaces manual feature engineering with multi-layer differentiable programs trained by reverse-mode automatic differentiation. "
            "Master tensor memory layouts, modern optimizers, normalization stability, residual CNNs, LSTMs, Self-Attention, VAEs/GANs, and label-efficient SSL."
        ),
        "learning_objectives": [
            "Trace forward activations and exact chain-rule gradients through computational graphs.",
            "Stabilize deep optimization using AdamW, warmup/cosine schedules, Pre-LN LayerNorm/RMSNorm, residuals, and AMP mixed precision.",
            "Contrast inductive biases across Convnets (spatial locality), RNNs (sequential recurrence), and Transformers (pairwise attention).",
            "Train generative and self-supervised representations via VAEs, GANs, contrastive InfoNCE, and parameter-efficient adaptation.",
        ],
        "prerequisite_slugs": ["vectors-and-matrices", "linear-regression", "logistic-regression"],
        "subtopics_meta": [
            {
                "title": "2.1 Neural Network Foundations",
                "description": "Dense multidimensional tensors, non-linearities, backprop computation graphs, MLP training loops, PyTorch eager/compile, and JAX/tinygrad.",
            },
            {
                "title": "2.2 Training Deep Networks",
                "description": "Momentum/AdamW optimization, BatchNorm/LayerNorm/RMSNorm, dropout & label smoothing, BF16/activation checkpointing, and compression.",
            },
            {
                "title": "2.3 Vision, Sequences and Representation Learning",
                "description": "Residual CNNs, classical keypoints, YOLO/DETR/Mask-RCNN, LSTMs/GRUs, scaled dot-product attention, Transformers, VAEs/GANs, and SSL.",
            },
        ],
        "related_topic_slugs": ["classical-machine-learning", "large-language-models", "diffusion-and-world-models"],
        "summary": "18 progressive lessons from tensor stride mechanics and backpropagation up to Transformers, representation learning, and mixed-precision training.",
        "practical_applications": [
            "Multi-GPU deep model training in PyTorch and JAX using BF16 and gradient checkpointing",
            "Computer vision backbones for defect detection, medical segmentation, and autonomous perception",
            "Self-supervised dual encoders powering semantic image and multimodal search",
        ],
    },
    "large-language-models": {
        "introduction": (
            "Explore every architectural layer of frontier Large Language Models: byte-pair tokenization, RoPE positional rotations, FlashAttention IO-tiling, "
            "Grouped-Query Attention, Mixture-of-Experts routing, Chinchilla scaling laws, 3D parallelism, LoRA/DPO/GRPO alignment, RAG, and agentic tool loops."
        ),
        "learning_objectives": [
            "Build an autoregressive decoder-only Transformer end to end from BPE tokenization through causal masked training.",
            "Eliminate HBM bottlenecks with FlashAttention tiling, GQA/MQA KV sharing, Mamba state spaces, and sparse MoE capacity.",
            "Design post-training pipelines with LoRA adapters, Bradley-Terry reward modeling, DPO, and verifiable-reward RL (GRPO).",
            "Evaluate, steer, and deploy LLMs responsibly with hybrid RAG retrieval, tool calling, multimodal projection, and benchmarks.",
        ],
        "prerequisite_slugs": ["the-transformer-block", "attention", "optimizers-and-lr-schedules-sgd-adam"],
        "subtopics_meta": [
            {
                "title": "3.1 Building a Language Model",
                "description": "BPE subword splits, tied input/output embeddings, bigram-to-MLP evolution, GPT block anatomy, nucleus/top-p sampling, and RoPE.",
            },
            {
                "title": "3.2 Modern Architectures and Scaling",
                "description": "IO-aware FlashAttention & GQA, selective Mamba SSMs, top-k MoE routers, load-balancing auxiliary losses, Chinchilla laws & Megatron-LM.",
            },
            {
                "title": "3.3 Post-Training and Alignment",
                "description": "Instruction tuning & LoRA/QLoRA, RLHF/PPO & closed-form DPO, outcome-based GRPO for reasoning, contaminated-free benchmarks, and continual updates.",
            },
            {
                "title": "3.4 LLM Applications and Frontiers",
                "description": "Bi-encoder RAG + cross-encoder reranking, ReAct function calling, sparse autoencoders/mechanistic interp, VLMs, and reasoning/diffusion trends.",
            },
        ],
        "related_topic_slugs": ["inference-engineering", "deep-learning", "ai-safety-and-governance"],
        "summary": "21 deep technical lessons covering pretraining mechanics, sparse/efficient sequence architectures, reasoning alignment (RLHF/DPO/GRPO), and production RAG agents.",
        "practical_applications": [
            "Custom domain adaptation of open-weights LLMs via QLoRA and DPO",
            "High-accuracy citation-grounded RAG chatbots and verifiable tool-use agents",
            "Reasoning model post-training using GRPO over deterministic code and math checks",
        ],
    },
    "diffusion-and-world-models": {
        "introduction": (
            "Understand how continuous generative models synthesize photorealistic images, consistent video, and simulated physical environments by inverting "
            "stochastic noise schedules or learning straight-line ODE vector fields via flow matching and latent dynamics."
        ),
        "learning_objectives": [
            "Contrast DDPM variance-preserving noise schedules with Rectified Flow continuous velocity fields and classifier-free guidance.",
            "Explain Diffusion Transformers (DiT) and 3D spacetime VAEs for coherent video generation.",
            "Connect latent dynamics and discrete/continuous latent action models (JEPA, Genie) to interactive world simulation.",
        ],
        "prerequisite_slugs": ["autoencoders-vaes-gans-and-contrastive-learning", "the-transformer-block"],
        "subtopics_meta": [],
        "related_topic_slugs": ["deep-learning", "reinforcement-learning", "inference-engineering"],
        "summary": "2 specialized lessons connecting score-based denoising, Classifier-Free Guidance, flow matching, spacetime VAEs, and action-conditioned world models.",
        "practical_applications": [
            "Text-to-image and spatial-temporal video generation pipelines using DiT and flow matching",
            "Learned robotics physics simulators and model-based rollout planning in latent space",
        ],
    },
    "reinforcement-learning": {
        "introduction": (
            "Unlike supervised datasets with fixed ground-truth labels, Reinforcement Learning agents choose actions in sequential environments, "
            "balancing exploration against exploitation to maximize cumulative discounted return under delayed, stochastic feedback."
        ),
        "learning_objectives": [
            "Solve explore-exploit dilemmas using UCB bounds, Thompson sampling, and contextual bandits.",
            "Formulate Markov Decision Processes, Bellman optimality equations, Monte Carlo returns, TD bootstrapping, and Q-learning.",
            "Scale control with function approximation, Dyna model-based planning, REINFORCE/PPO actor-critic, MCTS self-play, and sim-to-real transfer.",
        ],
        "prerequisite_slugs": ["statistics-for-ml-expectation-variance-clt-mle", "training-an-mlp"],
        "subtopics_meta": [],
        "related_topic_slugs": ["large-language-models", "diffusion-and-world-models", "classical-machine-learning"],
        "summary": "8 sequenced lessons progressing from multi-armed bandits and tabular MDPs through deep actor-critic, AlphaGo self-play, and robotic sim-to-real transfer.",
        "practical_applications": [
            "Contextual recommendation exploration and automated pricing bandits",
            "Reasoning LLM fine-tuning (PPO / GRPO) and real-time game/robotics control policies",
        ],
    },
    "graph-neural-networks": {
        "introduction": (
            "Real-world entities—molecules, fraud rings, road networks, citations—form irregular relational graphs rather than fixed grids or sequences. "
            "Learn sparse adjacency algebra, permutation-equivariant message passing, oversmoothing remedies, and scalable link prediction."
        ),
        "learning_objectives": [
            "Represent graphs via CSR sparse adjacency matrices, degree matrices, and spectral Laplacians.",
            "Implement GCN, GraphSAGE neighbor sampling, and GAT attention aggregation without oversmoothing.",
            "Predict molecular properties, fraud clusters, and knowledge-graph links using structural features and negative sampling.",
        ],
        "prerequisite_slugs": ["vectors-and-matrices", "neurons-activations-and-backprop"],
        "subtopics_meta": [],
        "related_topic_slugs": ["deep-learning", "toolbox", "ml-system-design"],
        "summary": "3 focused lessons teaching sparse graph matrix math, message passing architectures (GCN/GAT/GraphSAGE), and industrial fraud/rec link prediction.",
        "practical_applications": [
            "Anti-money-laundering & coordinated payment fraud ring detection",
            "ETA road-segment speed estimation and drug-target affinity modeling",
        ],
    },
    "inference-engineering": {
        "introduction": (
            "Training happens once; inference runs billions of times. Master GPU roofline economics separating compute-bound prefill from "
            "memory-bandwidth-bound decode, PagedAttention KV management, speculative verification, quantization, disaggregation, and multi-node DeepSeek serving."
        ),
        "learning_objectives": [
            "Diagnose whether a workload is FLOP-bound or HBM-bandwidth-bound via arithmetic intensity.",
            "Scale serving throughput using continuous iteration-level batching, PagedAttention block tables, and chunked prefill.",
            "Accelerate generation without accuracy collapse via speculative drafting, INT8/FP4 quantization, RMSNorm/RoPE kernel fusion, and prefill/decode disaggregation.",
        ],
        "prerequisite_slugs": ["the-transformer-block", "efficient-attention-flash-gqa"],
        "subtopics_meta": [],
        "related_topic_slugs": ["gpu-programming-cuda-and-triton", "large-language-models", "ml-compilers"],
        "summary": "8 production engineering lessons unpacking modern LLM serving engines (vLLM, SGLang, TensorRT-LLM, DeepSeek architecture).",
        "practical_applications": [
            "Cutting $/million-token inference cost by 4–10x while hitting strict TTFT and TPOT SLOs",
            "Deploying Mixture-of-Experts and Multi-Head Latent Attention (MLA) clusters across H100/B200 pods",
        ],
    },
    "gpu-programming-cuda-and-triton": {
        "introduction": (
            "Understand what happens inside GPU Streaming Multiprocessors (SMs) when tensor ops execute. Learn thread-block grid hierarchies, "
            "coalesced HBM bursts, shared-memory tiling, bank-conflict elimination, Tensor Core MMA primitives, and Pythonic block kernels in Triton."
        ),
        "learning_objectives": [
            "Design 2D/3D CUDA thread blocks that hide HBM latency via warp scheduling and coalesced 128-byte transactions.",
            "Accelerate matrix multiplication and reductions by staging reusable tiles inside fast on-chip SRAM without bank conflicts.",
            "Implement FlashAttention-style online-softmax fused kernels cleanly in OpenAI Triton.",
        ],
        "prerequisite_slugs": ["latency-throughput-and-the-roofline", "tensors"],
        "subtopics_meta": [],
        "related_topic_slugs": ["inference-engineering", "ml-compilers", "deep-learning"],
        "summary": "3 hands-on hardware lessons descending from warp/memory basics through SRAM shared tiling to fused Triton attention kernels.",
        "practical_applications": [
            "Writing custom fused LoRA, RMSNorm, quantized GEMM, and custom attention kernels",
            "Profiling Nsight Compute stall reasons (memory throttle, barrier wait, register spill)",
        ],
    },
    "ml-compilers": {
        "introduction": (
            "Bridge high-level PyTorch models and low-level GPU assembly. Explore how compilers like torch.compile/Inductor, XLA, and MLIR "
            "capture FX/SSA graph IR, prove algebraic & layout rewrites, fuse pointwise chains, and emit tiled machine code automatically."
        ),
        "learning_objectives": [
            "Trace graph capture (dynamo/tracing), static SSA representation, algebraic constant folding, and vertical/horizontal operator fusion.",
            "Apply polyhedral loop tiling, vectorization, memory planning/buffer aliasing, and GPU shared-memory lowering passes.",
            "Debug graph breaks, dynamic shape recompilation, and autotuning tradeoffs cleanly in torch.compile / Inductor.",
        ],
        "prerequisite_slugs": ["pytorch", "cuda-basics"],
        "subtopics_meta": [],
        "related_topic_slugs": ["gpu-programming-cuda-and-triton", "inference-engineering", "deep-learning"],
        "summary": "2 deep systems lessons covering compiler intermediate representations, fusion heuristics, loop scheduling, and automated GPU codegen.",
        "practical_applications": [
            "Eliminating Python overhead and intermediate tensor allocations via torch.compile & CUDA Graphs",
            "Targeting heterogeneous accelerators (TPUs, NPUs, GPUs) through shared MLIR dialects",
        ],
    },
    "ai-safety-and-governance": {
        "introduction": (
            "As autonomous models gain access to tools, user data, and critical decisions, reward misspecification, prompt injection, "
            "membership inference leakage, and demographic proxy bias become first-class engineering risks requiring measurable automated gates."
        ),
        "learning_objectives": [
            "Diagnose Goodhart proxy gaming, sycophancy, and specification loopholes before production release.",
            "Implement differential privacy noise bounds, PII redaction, fairness auditing tradeoffs, and layered red-team release gates.",
            "Align model capability scaling with reproducible evaluation harnesses, audit logging, and rollback safety protocols.",
        ],
        "prerequisite_slugs": ["evaluating-llms", "a-b-testing-and-drift-monitoring"],
        "subtopics_meta": [],
        "related_topic_slugs": ["large-language-models", "ml-system-design"],
        "summary": "A comprehensive risk-engineering framework linking alignment proxies, differential privacy, fairness impossibility theorems, and CI/CD release gates.",
        "practical_applications": [
            "Pre-deployment red-teaming and automated jailbreak/injection regression suites",
            "Fairness calibration audits and GDPR/PII leakage prevention in enterprise AI",
        ],
    },
    "toolbox": {
        "introduction": (
            "Strong ML engineers fluency-check data manipulation, SQL analytics, vectorized pandas, algorithmic complexity, and robotics geometry effortlessly. "
            "Drill SQL window/retention patterns alongside foundational DSA templates and Kalman/SE(3) control math."
        ),
        "learning_objectives": [
            "Write analytical SQL queries with joins, CTEs, window ranking, sessionization, and cohort retention.",
            "Vectorize aggregations, time-indexed joins, and clean transformations in pandas without slow row loops.",
            "Solve coding interview problems cleanly across arrays, heaps, trees/tries, graphs/DP, and 3D transform drills.",
        ],
        "prerequisite_slugs": ["data-splits-and-baselines"],
        "subtopics_meta": [
            {
                "title": "11.1 SQL and pandas",
                "description": "Relational filtering/joins, analytical window functions, complex user retention cohorts, and memory-safe vectorized pandas.",
            },
            {
                "title": "11.2 Algorithms and Math",
                "description": "Two-pointer/sliding windows, heap/stack invariants, tree/trie traversals, BFS/DFS/DP tables, and SVD/Bayes/SE(3) math drills.",
            },
        ],
        "related_topic_slugs": ["classical-machine-learning", "ml-system-design", "reinforcement-learning"],
        "summary": "9 high-yield engineering drill lessons uniting analytical SQL/pandas mastery with core DSA and applied ML/robotics math.",
        "practical_applications": [
            "Building leak-free SQL training labels and rolling point-in-time feature aggregations",
            "Passing ML coding screens covering vector search structures, beam search DP, and streaming heaps",
        ],
    },
    "ml-system-design": {
        "introduction": (
            "Synthesize theory, data infrastructure, serving SLOs, experimentation, and product judgment into complete architectures. "
            "Master a structured 45-minute design framework and walk through five canonical real-world systems."
        ),
        "learning_objectives": [
            "Drive ML system design interviews systematically: metrics -> data/features -> modeling funnel -> serving SLOs -> monitoring.",
            "Design point-in-time offline/online feature stores, batch vs real-time inference tiers, A/B experiments, and drift detectors.",
            "Architect end-to-end production RecSys, web search ranking, low-latency fraud, calibrated ad CTR, and hybrid RAG assistants.",
        ],
        "prerequisite_slugs": ["data-splits-and-baselines", "classification-metrics-precision-recall-auc"],
        "subtopics_meta": [
            {
                "title": "12.1 Framework and Building Blocks",
                "description": "Interview pacing, streaming vs batch feature stores preventing train-serve skew, serving patterns, and experiment guardrails.",
            },
            {
                "title": "12.2 Interview Case Studies",
                "description": "Deep architectural blueprints for Recommendations, Search Ranking, Fraud Detection, Ad CTR Calibration, and Enterprise RAG.",
            },
        ],
        "related_topic_slugs": ["intro", "classical-machine-learning", "inference-engineering"],
        "summary": "9 architectural lessons uniting feature infrastructure, experimentation rigor, and five end-to-end production ML system blueprints.",
        "practical_applications": [
            "Designing multi-stage retrieval-and-ranking pipelines under sub-100ms tail-latency budgets",
            "Building calibrated auction CTR systems, streaming anti-fraud detectors, and grounded RAG platforms",
        ],
    },
}
