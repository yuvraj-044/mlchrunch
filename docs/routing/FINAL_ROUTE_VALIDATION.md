# Final Route & Learning Path Validation Report

**Audit Date:** 2026-12-20  
**Scope:** Complete Phase 5 repair & exhaustive validation of all ByteML Next.js App Router pages, FastAPI curriculum/subtopic/lesson/glossary APIs, breadcrumbs, sidebar tree links, `?step=` history state, and branded 404 handling.

## 1. Repaired Routing & Navigation Architecture

| Area | Root Cause Found | Fix Implemented | File(s) |
| :--- | :--- | :--- | :--- |
| **Missing Subtopic Routes** | Numbered subtopics (`1.1`–`12.2`) had no dedicated pages or APIs and were unlinked `<h2>`/`<h3>` labels. | Added `/curriculum/[part]/[subtopic]` SSR page + `GET /api/v1/curriculum/{part_slug}/{subtopic_slug}` with `prev_subtopic`/`next_subtopic` navigation and strict parent-part 404 validation. | [page.tsx](file:///Users/yuvii/mlchrunch/frontend/src/app/curriculum/%5Bpart%5D/%5Bsubtopic%5D/page.tsx), [curriculum.py](file:///Users/yuvii/mlchrunch/backend/app/routers/curriculum.py) |
| **Missing Custom 404 Page** | `notFound()` fell back to Next.js unstyled default page. | Added branded ByteML 404 page with recovery links to `/`, `/curriculum`, and `/glossary`. | [not-found.tsx](file:///Users/yuvii/mlchrunch/frontend/src/app/not-found.tsx) |
| **`/learn/welcome` Broken Fallback** | Visiting `/learn/welcome` rendered `"This lesson is coming soon"`. | Redirected `/learn/welcome` cleanly to `/` in SSR lesson route (`redirect("/")`). | [page.tsx](file:///Users/yuvii/mlchrunch/frontend/src/app/learn/%5Bslug%5D/page.tsx) |
| **Locked Outline Missing Breadcrumbs** | `GET /api/v1/lessons/{slug}` omitted `part_slug`, `chapter_title`, `chapter_slug` when locked, and `CourseSidebar` intercepted locked links with `e.preventDefault()`. | Added full slug metadata on locked responses, added breadcrumbs to `LessonPlayer` & `LessonClient`, and let sidebar links open `/learn/[slug]` directly so locked previews, Back/Forward, and Refresh all work. | [LessonPlayer.tsx](file:///Users/yuvii/mlchrunch/frontend/src/components/LessonPlayer.tsx), [LessonClient.tsx](file:///Users/yuvii/mlchrunch/frontend/src/components/LessonClient.tsx), [CourseSidebar.tsx](file:///Users/yuvii/mlchrunch/frontend/src/components/CourseSidebar.tsx) |
| **Step URL State & History** | Active step was stored only in React state; browser Refresh snapped back to Step 1 and Back exited the lesson. | Synced `?step=1..N` via `window.history.pushState` + `popstate` handler and added clickable Previous/Next Lesson bar inside `LessonPlayer`. | [LessonPlayer.tsx](file:///Users/yuvii/mlchrunch/frontend/src/components/LessonPlayer.tsx) |
| **Fragile Index State & Checkout Return** | `CourseSidebar` keyed open parts by array index `pIdx`; sandbox checkout hardcoded return slug. | Keyed `openMap` by stable `part.part_slug`, keyed subtopics by `chapter_slug`, and threaded `?next=/learn/<slug>` safely through `PaywallModal` -> `/checkout/sandbox`. | [CourseSidebar.tsx](file:///Users/yuvii/mlchrunch/frontend/src/components/CourseSidebar.tsx), [PaywallModal.tsx](file:///Users/yuvii/mlchrunch/frontend/src/components/PaywallModal.tsx), [page.tsx](file:///Users/yuvii/mlchrunch/frontend/src/app/checkout/sandbox/page.tsx) |
| **Topic/Curriculum Index Links** | `Intro` heading on `/curriculum` was unlinked and `/curriculum/[part]` lacked Prev/Next Topic links. | Linked `Intro` & all subtopics on `/curriculum`, added Prev/Next Topic navigation on `/curriculum/[part]`, and fixed `WelcomeView` copy (`9–10 short steps`). | [page.tsx](file:///Users/yuvii/mlchrunch/frontend/src/app/curriculum/page.tsx), [page.tsx](file:///Users/yuvii/mlchrunch/frontend/src/app/curriculum/%5Bpart%5D/page.tsx), [WelcomeView.tsx](file:///Users/yuvii/mlchrunch/frontend/src/components/WelcomeView.tsx) |

## 2. Live SSR & API Route Validation Summary

| Route Class | Expected | Verified | Result |
| :--- | :---: | :---: | :--- |
| Static & Application Routes (`/`, `/curriculum`, `/glossary`, `/ai-tutor`, `/workspace`, `/history`, `/integrations`, `/settings`, `/login`, `/register`, `/privacy`, `/refund`, `/terms`) | 13 | 13 | HTTP `200` (100%) |
| Welcome Alias (`/learn/welcome`) | 1 | 1 | HTTP `307` -> `/` |
| Topic Pages (`/curriculum/[part]`) | 13 | 13 | HTTP `200` + API `200` + Prev/Next Topic verified |
| Subtopic Pages (`/curriculum/[part]/[subtopic]`) | 15 | 15 | HTTP `200` + API `200` + Prev/Next Subtopic & exact lessons verified |
| Lesson Pages (`/learn/[slug]`) | 110 | 110 | HTTP `200` + API `200` + exact manifest Prev/Next chain verified |
| Glossary Letter Pages (`/glossary/[0-9, a..z]`) | 27 | 27 | HTTP `200` (100%) |
| Invalid / Cross-Parent 404 Routes | 6 | 6 | HTTP `404` + branded `404 — Not Found` UI (`0` 500s) |

## 3. Verified Topic & Subtopic Inventory

| Route | Title | Type |
| :--- | :--- | :--- |
| `/curriculum/intro` | Intro | Topic |
| `/curriculum/classical-machine-learning` | Part 1: Classical Machine Learning | Topic |
| `/curriculum/deep-learning` | Part 2: Deep Learning | Topic |
| `/curriculum/large-language-models` | Part 3: Large Language Models | Topic |
| `/curriculum/diffusion-and-world-models` | Part 4: Diffusion and World Models | Topic |
| `/curriculum/reinforcement-learning` | Part 5: Reinforcement Learning | Topic |
| `/curriculum/graph-neural-networks` | Part 6: Graph Neural Networks | Topic |
| `/curriculum/inference-engineering` | Part 7: Inference Engineering | Topic |
| `/curriculum/gpu-programming-cuda-and-triton` | Part 8: GPU Programming: CUDA and Triton | Topic |
| `/curriculum/ml-compilers` | Part 9: ML Compilers | Topic |
| `/curriculum/ai-safety-and-governance` | Part 10: AI Safety and Governance | Topic |
| `/curriculum/toolbox` | Part 11: Toolbox | Topic |
| `/curriculum/ml-system-design` | Part 12: ML System Design | Topic |
| `/curriculum/classical-machine-learning/1-1-regression-basics` | 1.1 Regression Basics | Subtopic (5 lessons) |
| `/curriculum/classical-machine-learning/1-2-statistics-and-bayesian-thinking` | 1.2 Statistics and Bayesian Thinking | Subtopic (5 lessons) |
| `/curriculum/classical-machine-learning/1-3-classification-and-tree-models` | 1.3 Classification and Tree Models | Subtopic (6 lessons) |
| `/curriculum/classical-machine-learning/1-4-unsupervised-ranking-and-time-series` | 1.4 Unsupervised, Ranking and Time Series | Subtopic (7 lessons) |
| `/curriculum/deep-learning/2-1-neural-network-foundations` | 2.1 Neural Network Foundations | Subtopic (5 lessons) |
| `/curriculum/deep-learning/2-2-training-deep-networks` | 2.2 Training Deep Networks | Subtopic (5 lessons) |
| `/curriculum/deep-learning/2-3-vision-sequences-and-representation-learning` | 2.3 Vision, Sequences and Representation Learning | Subtopic (8 lessons) |
| `/curriculum/large-language-models/3-1-building-a-language-model` | 3.1 Building a Language Model | Subtopic (6 lessons) |
| `/curriculum/large-language-models/3-2-modern-architectures-and-scaling` | 3.2 Modern Architectures and Scaling | Subtopic (5 lessons) |
| `/curriculum/large-language-models/3-3-post-training-and-alignment` | 3.3 Post-Training and Alignment | Subtopic (5 lessons) |
| `/curriculum/large-language-models/3-4-llm-applications-and-frontiers` | 3.4 LLM Applications and Frontiers | Subtopic (5 lessons) |
| `/curriculum/toolbox/11-1-sql-and-pandas` | 11.1 SQL and pandas | Subtopic (4 lessons) |
| `/curriculum/toolbox/11-2-algorithms-and-math` | 11.2 Algorithms and Math | Subtopic (5 lessons) |
| `/curriculum/ml-system-design/12-1-framework-and-building-blocks` | 12.1 Framework and Building Blocks | Subtopic (4 lessons) |
| `/curriculum/ml-system-design/12-2-interview-case-studies` | 12.2 Interview Case Studies | Subtopic (5 lessons) |

## 4. Verified Lesson Routes (`L001`–`L110`)

| # | Route | Title | Parent Topic |
| :---: | :--- | :--- | :--- |
| 1 | `/learn/how-netflix-picks-your-next-show` | How Netflix Picks Your Next Show | `intro` |
| 2 | `/learn/how-chatgpt-answers-you` | How ChatGPT Answers You | `intro` |
| 3 | `/learn/how-uber-predicts-your-eta-and-price` | How Uber Predicts Your ETA and Price | `intro` |
| 4 | `/learn/vectors-and-matrices` | Vectors and Matrices | `classical-machine-learning` |
| 5 | `/learn/linear-regression` | Linear Regression | `classical-machine-learning` |
| 6 | `/learn/data-splits-and-baselines` | Data, Splits and Baselines | `classical-machine-learning` |
| 7 | `/learn/regression-metrics-and-diagnosis` | Regression Metrics and Diagnosis | `classical-machine-learning` |
| 8 | `/learn/regularization-l1-l2-ridge-lasso` | Regularization: L1, L2, Ridge, Lasso | `classical-machine-learning` |
| 9 | `/learn/statistics-for-ml-expectation-variance-clt-mle` | Statistics for ML: expectation, variance, CLT, MLE | `classical-machine-learning` |
| 10 | `/learn/hypothesis-testing-and-a-b-experiments` | Hypothesis Testing and A/B Experiments | `classical-machine-learning` |
| 11 | `/learn/bayesian-inference` | Bayesian Inference | `classical-machine-learning` |
| 12 | `/learn/information-theory-entropy-kl-divergence` | Information Theory: entropy, KL divergence | `classical-machine-learning` |
| 13 | `/learn/gaussian-inference` | Gaussian Inference | `classical-machine-learning` |
| 14 | `/learn/logistic-regression` | Logistic Regression | `classical-machine-learning` |
| 15 | `/learn/classification-metrics-precision-recall-auc` | Classification Metrics: precision, recall, AUC | `classical-machine-learning` |
| 16 | `/learn/naive-bayes-lda-and-knn` | Naive Bayes, LDA and KNN | `classical-machine-learning` |
| 17 | `/learn/decision-trees` | Decision Trees | `classical-machine-learning` |
| 18 | `/learn/random-forest-and-xgboost` | Random Forest and XGBoost | `classical-machine-learning` |
| 19 | `/learn/svm-and-kernels` | SVM and Kernels | `classical-machine-learning` |
| 20 | `/learn/beyond-linearity-polynomials-splines-gams` | Beyond Linearity: polynomials, splines, GAMs | `classical-machine-learning` |
| 21 | `/learn/clustering-and-mixture-models-k-means-gmm` | Clustering and Mixture Models: K-means, GMM | `classical-machine-learning` |
| 22 | `/learn/pca-and-dimensionality-reduction` | PCA and Dimensionality Reduction | `classical-machine-learning` |
| 23 | `/learn/anomaly-detection` | Anomaly Detection | `classical-machine-learning` |
| 24 | `/learn/text-and-ranking-tf-idf-bm25` | Text and Ranking: TF-IDF, BM25 | `classical-machine-learning` |
| 25 | `/learn/recommender-systems` | Recommender Systems | `classical-machine-learning` |
| 26 | `/learn/time-series-and-survival-analysis` | Time Series and Survival Analysis | `classical-machine-learning` |
| 27 | `/learn/tensors` | Tensors | `deep-learning` |
| 28 | `/learn/neurons-activations-and-backprop` | Neurons, Activations and Backprop | `deep-learning` |
| 29 | `/learn/training-an-mlp` | Training an MLP | `deep-learning` |
| 30 | `/learn/pytorch` | PyTorch | `deep-learning` |
| 31 | `/learn/jax-and-tinygrad` | JAX and tinygrad | `deep-learning` |
| 32 | `/learn/optimizers-and-lr-schedules-sgd-adam` | Optimizers and LR Schedules: SGD, Adam | `deep-learning` |
| 33 | `/learn/normalization-layers` | Normalization Layers | `deep-learning` |
| 34 | `/learn/regularization-and-losses-dropout-label-smoothing` | Regularization and Losses: dropout, label smoothing | `deep-learning` |
| 35 | `/learn/training-mechanics-mixed-precision-checkpointing` | Training Mechanics: mixed precision, checkpointing | `deep-learning` |
| 36 | `/learn/distillation-pruning-and-numerical-stability` | Distillation, Pruning and Numerical Stability | `deep-learning` |
| 37 | `/learn/cnns-resnet` | CNNs: ResNet | `deep-learning` |
| 38 | `/learn/classical-computer-vision` | Classical Computer Vision | `deep-learning` |
| 39 | `/learn/object-detection-and-segmentation` | Object Detection and Segmentation | `deep-learning` |
| 40 | `/learn/rnns-lstms-and-grus` | RNNs, LSTMs and GRUs | `deep-learning` |
| 41 | `/learn/attention` | Attention | `deep-learning` |
| 42 | `/learn/the-transformer-block` | The Transformer Block | `deep-learning` |
| 43 | `/learn/autoencoders-vaes-gans-and-contrastive-learning` | Autoencoders, VAEs, GANs and Contrastive Learning | `deep-learning` |
| 44 | `/learn/learning-with-fewer-labels` | Learning with Fewer Labels | `deep-learning` |
| 45 | `/learn/tokenization-bpe` | Tokenization: BPE | `large-language-models` |
| 46 | `/learn/token-embeddings` | Token Embeddings | `large-language-models` |
| 47 | `/learn/first-language-models-bigram-mlp-perplexity` | First Language Models: bigram, MLP, perplexity | `large-language-models` |
| 48 | `/learn/build-a-gpt` | Build a GPT | `large-language-models` |
| 49 | `/learn/decoding-and-sampling` | Decoding and Sampling | `large-language-models` |
| 50 | `/learn/positions-and-long-context-rope` | Positions and Long Context: RoPE | `large-language-models` |
| 51 | `/learn/efficient-attention-flash-gqa` | Efficient Attention: Flash, GQA | `large-language-models` |
| 52 | `/learn/state-space-models-mamba` | State Space Models: Mamba | `large-language-models` |
| 53 | `/learn/mixture-of-experts` | Mixture of Experts | `large-language-models` |
| 54 | `/learn/training-and-serving-moe` | Training and Serving MoE | `large-language-models` |
| 55 | `/learn/pretraining-at-scale-scaling-laws-distributed-training` | Pretraining at Scale: scaling laws, distributed training | `large-language-models` |
| 56 | `/learn/supervised-fine-tuning-and-lora` | Supervised Fine-Tuning and LoRA | `large-language-models` |
| 57 | `/learn/preference-alignment-rlhf-dpo` | Preference Alignment: RLHF, DPO | `large-language-models` |
| 58 | `/learn/rl-for-llms-ppo-grpo` | RL for LLMs: PPO, GRPO | `large-language-models` |
| 59 | `/learn/evaluating-llms` | Evaluating LLMs | `large-language-models` |
| 60 | `/learn/continual-learning` | Continual Learning | `large-language-models` |
| 61 | `/learn/embedding-models-retrieval-and-rag` | Embedding Models, Retrieval and RAG | `large-language-models` |
| 62 | `/learn/agents-and-tool-use` | Agents and Tool Use | `large-language-models` |
| 63 | `/learn/interpretability` | Interpretability | `large-language-models` |
| 64 | `/learn/multimodal-models` | Multimodal Models | `large-language-models` |
| 65 | `/learn/frontier-architectures` | Frontier Architectures | `large-language-models` |
| 66 | `/learn/diffusion-ddpm-to-flow-matching` | Diffusion: DDPM to flow matching | `diffusion-and-world-models` |
| 67 | `/learn/video-world-models-and-latent-actions` | Video, World Models and Latent Actions | `diffusion-and-world-models` |
| 68 | `/learn/bandits` | Bandits | `reinforcement-learning` |
| 69 | `/learn/mdps-and-dynamic-programming` | MDPs and Dynamic Programming | `reinforcement-learning` |
| 70 | `/learn/monte-carlo-td-learning-and-n-step-methods` | Monte Carlo, TD Learning and n-step Methods | `reinforcement-learning` |
| 71 | `/learn/function-approximation` | Function Approximation | `reinforcement-learning` |
| 72 | `/learn/planning-and-dyna` | Planning and Dyna | `reinforcement-learning` |
| 73 | `/learn/policy-gradients-and-actor-critic` | Policy Gradients and Actor-Critic | `reinforcement-learning` |
| 74 | `/learn/deep-rl-and-self-play-dqn-alphago` | Deep RL and Self-Play: DQN, AlphaGo | `reinforcement-learning` |
| 75 | `/learn/rl-systems-and-sim-to-real` | RL Systems and Sim-to-Real | `reinforcement-learning` |
| 76 | `/learn/graphs-as-matrices` | Graphs as Matrices | `graph-neural-networks` |
| 77 | `/learn/message-passing` | Message Passing | `graph-neural-networks` |
| 78 | `/learn/node-embeddings-and-link-prediction` | Node Embeddings and Link Prediction | `graph-neural-networks` |
| 79 | `/learn/latency-throughput-and-the-roofline` | Latency, Throughput and the Roofline | `inference-engineering` |
| 80 | `/learn/kv-cache-paging-batching-and-scheduling` | KV Cache, Paging, Batching and Scheduling | `inference-engineering` |
| 81 | `/learn/speculative-decoding` | Speculative Decoding | `inference-engineering` |
| 82 | `/learn/quantization` | Quantization | `inference-engineering` |
| 83 | `/learn/decode-kernels-and-fusion` | Decode Kernels and Fusion | `inference-engineering` |
| 84 | `/learn/parallelism-and-disaggregation` | Parallelism and Disaggregation | `inference-engineering` |
| 85 | `/learn/serving-operations-and-mlops` | Serving Operations and MLOps | `inference-engineering` |
| 86 | `/learn/serving-at-deepseek-scale` | Serving at DeepSeek Scale | `inference-engineering` |
| 87 | `/learn/cuda-basics` | CUDA Basics | `gpu-programming-cuda-and-triton` |
| 88 | `/learn/cuda-intermediate` | CUDA Intermediate | `gpu-programming-cuda-and-triton` |
| 89 | `/learn/attention-kernels-and-triton` | Attention Kernels and Triton | `gpu-programming-cuda-and-triton` |
| 90 | `/learn/graph-ir-rewrites-and-the-scheduler` | Graph IR, Rewrites and the Scheduler | `ml-compilers` |
| 91 | `/learn/codegen-tiling-gpu-mapping` | Codegen: tiling, GPU mapping | `ml-compilers` |
| 92 | `/learn/proxies-privacy-fairness-and-gates` | Proxies, Privacy, Fairness and Gates | `ai-safety-and-governance` |
| 93 | `/learn/sql-basics` | SQL Basics | `toolbox` |
| 94 | `/learn/sql-intermediate-joins-windows-product-metrics` | SQL Intermediate: joins, windows, product metrics | `toolbox` |
| 95 | `/learn/sql-hard-retention-streaks` | SQL Hard: retention, streaks | `toolbox` |
| 96 | `/learn/pandas` | pandas | `toolbox` |
| 97 | `/learn/arrays-strings-and-two-pointers` | Arrays, Strings and Two Pointers | `toolbox` |
| 98 | `/learn/hashing-heaps-stacks-and-queues` | Hashing, Heaps, Stacks and Queues | `toolbox` |
| 99 | `/learn/trees-linked-lists-and-tries` | Trees, Linked Lists and Tries | `toolbox` |
| 100 | `/learn/graphs-grids-and-dynamic-programming` | Graphs, Grids and Dynamic Programming | `toolbox` |
| 101 | `/learn/math-drills-and-robotics-basics` | Math Drills and Robotics Basics | `toolbox` |
| 102 | `/learn/the-interview-framework` | The Interview Framework | `ml-system-design` |
| 103 | `/learn/data-pipelines-and-feature-stores` | Data Pipelines and Feature Stores | `ml-system-design` |
| 104 | `/learn/online-vs-batch-serving` | Online vs Batch Serving | `ml-system-design` |
| 105 | `/learn/a-b-testing-and-drift-monitoring` | A/B Testing and Drift Monitoring | `ml-system-design` |
| 106 | `/learn/design-youtube-netflix-recommendations` | Design YouTube/Netflix Recommendations | `ml-system-design` |
| 107 | `/learn/design-search-ranking` | Design Search Ranking | `ml-system-design` |
| 108 | `/learn/design-fraud-detection` | Design Fraud Detection | `ml-system-design` |
| 109 | `/learn/design-ad-click-prediction` | Design Ad Click Prediction | `ml-system-design` |
| 110 | `/learn/design-a-chatgpt-style-rag-chatbot` | Design a ChatGPT-style RAG Chatbot | `ml-system-design` |
