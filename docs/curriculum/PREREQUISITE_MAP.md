# Prerequisite, Ordering & Related-Topic Map

## 1. Platform Progression Rules (Verified)
- **Hard Locks:** `0`. MLCrunch does **not** block lessons on prior lesson completion (`Free` users can open any of the `8` free lessons out of order; `Pro` users can open all `110`).
- **Intra-Lesson Objective Unlocking:** `You'll learn` checklist items check off monotonically as the learner advances steps (`maxStep = Math.max(prevMax, currentStep)`). Refreshing resets `currentStep = 0`, while lesson completion (`done` array) persists.
- **Linear Sequence (`Previous` / `Next`):** Strict traversal from `L001` (`how-netflix-picks-your-next-show`) through `L110` (`design-a-chatgpt-style-rag-chatbot`), crossing Part boundaries directly (e.g. `L089` `codegen-tiling-gpu-mapping` [Part 9] -> `L090` `proxies-privacy-fairness-and-gates` [Part 10] -> `L091` `sql-basics` [Part 11]). `Welcome` is excluded from `Prev`/`Next` navigation.
- **MLCrunch Sibling `Related` Algorithm (Verified across 102 Locked Pages):** Selects up to `4` sibling lessons within the **same subtopic (`chapter`)** — or **same `part`** if the part has no subtopics — excluding `self`, `Previous`, and `Next`.
- **ByteML Current Gap (`INCORRECT`):** [curriculum.py](file:///Users/yuvii/mlchrunch/backend/app/routers/curriculum.py#L183-L187) currently computes `related` by slicing the first 3 lessons matching `part_slug` globally, ignoring `chapter_title` (so `Bayesian Inference` incorrectly shows `Vectors and Matrices`, `Linear Regression`, `Data Splits` as "Related" instead of `Gaussian Inference`, `Information Theory`). ByteML also lacks an explicit `prerequisite_slugs` field in `LessonRecord` / API payloads.

## 2. Full Lesson Prerequisite & Related-Link Graph (`L001`–`L110`)

> **Legend:** `Prev` / `Next` / `MLCrunch Related` are **observed directly** from live MLCrunch DOMs; `Conceptual Prerequisites` are **pedagogically inferred** from curriculum progression and dependency structure.

| ID | Lesson | Prev (`L#`) | Next (`L#`) | MLCrunch Sibling Related (`Slug`) | Conceptual Prerequisites (Inferred) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `L001` | **How Netflix Picks Your Next Show** | `—` | `L002` | `L003` | None (Entry) |
| `L002` | **How ChatGPT Answers You** | `L001` | `L003` | — | None (Entry) |
| `L003` | **How Uber Predicts Your ETA and Price** | `L002` | `L004` | `L001` | None (Entry) |
| `L004` | **Vectors and Matrices** | `L003` | `L005` | `L006`, `L007`, `L008` | None (Entry) |
| `L005` | **Linear Regression** | `L004` | `L006` | `L007`, `L008` | `L004` |
| `L006` | **Data, Splits and Baselines** | `L005` | `L007` | `L004`, `L008` | `L005` |
| `L007` | **Regression Metrics and Diagnosis** | `L006` | `L008` | `L004`, `L005` | `L006` |
| `L008` | **Regularization: L1, L2, Ridge, Lasso** | `L007` | `L009` | `L004`, `L005`, `L006` | `L007` |
| `L009` | **Statistics for ML: expectation, variance, CLT, MLE** | `L008` | `L010` | `L011`, `L012`, `L013` | `L008` |
| `L010` | **Hypothesis Testing and A/B Experiments** | `L009` | `L011` | `L012`, `L013` | `L009` |
| `L011` | **Bayesian Inference** | `L010` | `L012` | `L009`, `L013` | `L010` |
| `L012` | **Information Theory: entropy, KL divergence** | `L011` | `L013` | `L009`, `L010` | `L011` |
| `L013` | **Gaussian Inference** | `L012` | `L014` | `L009`, `L010`, `L011` | `L012` |
| `L014` | **Logistic Regression** | `L013` | `L015` | `L016`, `L017`, `L018`, `L019` | `L013` |
| `L015` | **Classification Metrics: precision, recall, AUC** | `L014` | `L016` | `L017`, `L018`, `L019` | `L014` |
| `L016` | **Naive Bayes, LDA and KNN** | `L015` | `L017` | `L014`, `L018`, `L019` | `L015` |
| `L017` | **Decision Trees** | `L016` | `L018` | `L014`, `L015`, `L019` | `L016` |
| `L018` | **Random Forest and XGBoost** | `L017` | `L019` | `L014`, `L015`, `L016` | `L017` |
| `L019` | **SVM and Kernels** | `L018` | `L020` | `L014`, `L015`, `L016`, `L017` | `L018` |
| `L020` | **Beyond Linearity: polynomials, splines, GAMs** | `L019` | `L021` | `L022`, `L023`, `L024`, `L025` | `L019` |
| `L021` | **Clustering and Mixture Models: K-means, GMM** | `L020` | `L022` | `L023`, `L024`, `L025`, `L026` | `L020` |
| `L022` | **PCA and Dimensionality Reduction** | `L021` | `L023` | `L020`, `L024`, `L025`, `L026` | `L021` |
| `L023` | **Anomaly Detection** | `L022` | `L024` | `L020`, `L021`, `L025`, `L026` | `L022` |
| `L024` | **Text and Ranking: TF-IDF, BM25** | `L023` | `L025` | `L020`, `L021`, `L022`, `L026` | `L023` |
| `L025` | **Recommender Systems** | `L024` | `L026` | `L020`, `L021`, `L022`, `L023` | `L024` |
| `L026` | **Time Series and Survival Analysis** | `L025` | `L027` | `L020`, `L021`, `L022`, `L023` | `L025` |
| `L027` | **Tensors** | `L026` | `L028` | `L029`, `L030`, `L031` | `L004`, `L005`, `L008` |
| `L028` | **Neurons, Activations and Backprop** | `L027` | `L029` | `L030`, `L031` | `L027` |
| `L029` | **Training an MLP** | `L028` | `L030` | `L027`, `L031` | `L028` |
| `L030` | **PyTorch** | `L029` | `L031` | `L027`, `L028` | `L029` |
| `L031` | **JAX and tinygrad** | `L030` | `L032` | `L027`, `L028`, `L029` | `L030` |
| `L032` | **Optimizers and LR Schedules: SGD, Adam** | `L031` | `L033` | `L034`, `L035`, `L036` | `L031` |
| `L033` | **Normalization Layers** | `L032` | `L034` | `L035`, `L036` | `L032` |
| `L034` | **Regularization and Losses: dropout, label smoothing** | `L033` | `L035` | `L032`, `L036` | `L033` |
| `L035` | **Training Mechanics: mixed precision, checkpointing** | `L034` | `L036` | `L032`, `L033` | `L034` |
| `L036` | **Distillation, Pruning and Numerical Stability** | `L035` | `L037` | `L032`, `L033`, `L034` | `L035` |
| `L037` | **CNNs: ResNet** | `L036` | `L038` | `L039`, `L040`, `L041`, `L042` | `L036` |
| `L038` | **Classical Computer Vision** | `L037` | `L039` | `L040`, `L041`, `L042`, `L043` | `L037` |
| `L039` | **Object Detection and Segmentation** | `L038` | `L040` | `L037`, `L041`, `L042`, `L043` | `L038` |
| `L040` | **RNNs, LSTMs and GRUs** | `L039` | `L041` | `L037`, `L038`, `L042`, `L043` | `L039` |
| `L041` | **Attention** | `L040` | `L042` | `L037`, `L038`, `L039`, `L043` | `L040` |
| `L042` | **The Transformer Block** | `L041` | `L043` | `L037`, `L038`, `L039`, `L040` | `L041` |
| `L043` | **Autoencoders, VAEs, GANs and Contrastive Learning** | `L042` | `L044` | `L037`, `L038`, `L039`, `L040` | `L042` |
| `L044` | **Learning with Fewer Labels** | `L043` | `L045` | `L037`, `L038`, `L039`, `L040` | `L043` |
| `L045` | **Tokenization: BPE** | `L044` | `L046` | `L047`, `L048`, `L049`, `L050` | `L041`, `L042` |
| `L046` | **Token Embeddings** | `L045` | `L047` | `L048`, `L049`, `L050` | `L045` |
| `L047` | **First Language Models: bigram, MLP, perplexity** | `L046` | `L048` | `L045`, `L049`, `L050` | `L046` |
| `L048` | **Build a GPT** | `L047` | `L049` | `L045`, `L046`, `L050` | `L047` |
| `L049` | **Decoding and Sampling** | `L048` | `L050` | `L045`, `L046`, `L047` | `L048` |
| `L050` | **Positions and Long Context: RoPE** | `L049` | `L051` | `L045`, `L046`, `L047`, `L048` | `L049` |
| `L051` | **Efficient Attention: Flash, GQA** | `L050` | `L052` | `L053`, `L054`, `L055` | `L050` |
| `L052` | **State Space Models: Mamba** | `L051` | `L053` | `L054`, `L055` | `L051` |
| `L053` | **Mixture of Experts** | `L052` | `L054` | `L051`, `L055` | `L052` |
| `L054` | **Training and Serving MoE** | `L053` | `L055` | `L051`, `L052` | `L053` |
| `L055` | **Pretraining at Scale: scaling laws, distributed training** | `L054` | `L056` | `L051`, `L052`, `L053` | `L054` |
| `L056` | **Supervised Fine-Tuning and LoRA** | `L055` | `L057` | `L058`, `L059`, `L060` | `L055` |
| `L057` | **Preference Alignment: RLHF, DPO** | `L056` | `L058` | `L059`, `L060` | `L056` |
| `L058` | **RL for LLMs: PPO, GRPO** | `L057` | `L059` | `L056`, `L060` | `L057` |
| `L059` | **Evaluating LLMs** | `L058` | `L060` | `L056`, `L057` | `L058` |
| `L060` | **Continual Learning** | `L059` | `L061` | `L056`, `L057`, `L058` | `L059` |
| `L061` | **Embedding Models, Retrieval and RAG** | `L060` | `L062` | `L063`, `L064`, `L065` | `L060` |
| `L062` | **Agents and Tool Use** | `L061` | `L063` | `L064`, `L065` | `L061` |
| `L063` | **Interpretability** | `L062` | `L064` | `L061`, `L065` | `L062` |
| `L064` | **Multimodal Models** | `L063` | `L065` | `L061`, `L062` | `L063` |
| `L065` | **Frontier Architectures** | `L064` | `L066` | `L061`, `L062`, `L063` | `L064` |
| `L066` | **Diffusion: DDPM to flow matching** | `L065` | `L067` | — | `L043` |
| `L067` | **Video, World Models and Latent Actions** | `L066` | `L068` | — | `L066` |
| `L068` | **Bandits** | `L067` | `L069` | `L070`, `L071`, `L072`, `L073` | `L009`, `L029` |
| `L069` | **MDPs and Dynamic Programming** | `L068` | `L070` | `L071`, `L072`, `L073`, `L074` | `L068` |
| `L070` | **Monte Carlo, TD Learning and n-step Methods** | `L069` | `L071` | `L068`, `L072`, `L073`, `L074` | `L069` |
| `L071` | **Function Approximation** | `L070` | `L072` | `L068`, `L069`, `L073`, `L074` | `L070` |
| `L072` | **Planning and Dyna** | `L071` | `L073` | `L068`, `L069`, `L070`, `L074` | `L071` |
| `L073` | **Policy Gradients and Actor-Critic** | `L072` | `L074` | `L068`, `L069`, `L070`, `L071` | `L072` |
| `L074` | **Deep RL and Self-Play: DQN, AlphaGo** | `L073` | `L075` | `L068`, `L069`, `L070`, `L071` | `L073` |
| `L075` | **RL Systems and Sim-to-Real** | `L074` | `L076` | `L068`, `L069`, `L070`, `L071` | `L074` |
| `L076` | **Graphs as Matrices** | `L075` | `L077` | `L078` | `L004`, `L028` |
| `L077` | **Message Passing** | `L076` | `L078` | — | `L076` |
| `L078` | **Node Embeddings and Link Prediction** | `L077` | `L079` | `L076` | `L077` |
| `L079` | **Latency, Throughput and the Roofline** | `L078` | `L080` | `L081`, `L082`, `L083`, `L084` | `L042`, `L048`, `L051` |
| `L080` | **KV Cache, Paging, Batching and Scheduling** | `L079` | `L081` | `L082`, `L083`, `L084`, `L085` | `L079` |
| `L081` | **Speculative Decoding** | `L080` | `L082` | `L079`, `L083`, `L084`, `L085` | `L080` |
| `L082` | **Quantization** | `L081` | `L083` | `L079`, `L080`, `L084`, `L085` | `L081` |
| `L083` | **Decode Kernels and Fusion** | `L082` | `L084` | `L079`, `L080`, `L081`, `L085` | `L082` |
| `L084` | **Parallelism and Disaggregation** | `L083` | `L085` | `L079`, `L080`, `L081`, `L082` | `L083` |
| `L085` | **Serving Operations and MLOps** | `L084` | `L086` | `L079`, `L080`, `L081`, `L082` | `L084` |
| `L086` | **Serving at DeepSeek Scale** | `L085` | `L087` | `L079`, `L080`, `L081`, `L082` | `L085` |
| `L087` | **CUDA Basics** | `L086` | `L088` | `L089` | `L079` |
| `L088` | **CUDA Intermediate** | `L087` | `L089` | — | `L087` |
| `L089` | **Attention Kernels and Triton** | `L088` | `L090` | `L087` | `L088` |
| `L090` | **Graph IR, Rewrites and the Scheduler** | `L089` | `L091` | — | `L027`, `L087` |
| `L091` | **Codegen: tiling, GPU mapping** | `L090` | `L092` | — | `L090` |
| `L092` | **Proxies, Privacy, Fairness and Gates** | `L091` | `L093` | — | `L059`, `L105` |
| `L093` | **SQL Basics** | `L092` | `L094` | `L095`, `L096` | `L006` |
| `L094` | **SQL Intermediate: joins, windows, product metrics** | `L093` | `L095` | `L096` | `L093` |
| `L095` | **SQL Hard: retention, streaks** | `L094` | `L096` | `L093` | `L094` |
| `L096` | **pandas** | `L095` | `L097` | `L093`, `L094` | `L095` |
| `L097` | **Arrays, Strings and Two Pointers** | `L096` | `L098` | `L099`, `L100`, `L101` | `L096` |
| `L098` | **Hashing, Heaps, Stacks and Queues** | `L097` | `L099` | `L100`, `L101` | `L097` |
| `L099` | **Trees, Linked Lists and Tries** | `L098` | `L100` | `L097`, `L101` | `L098` |
| `L100` | **Graphs, Grids and Dynamic Programming** | `L099` | `L101` | `L097`, `L098` | `L099` |
| `L101` | **Math Drills and Robotics Basics** | `L100` | `L102` | `L097`, `L098`, `L099` | `L100` |
| `L102` | **The Interview Framework** | `L101` | `L103` | `L104`, `L105` | `L006`, `L015` |
| `L103` | **Data Pipelines and Feature Stores** | `L102` | `L104` | `L105` | `L102` |
| `L104` | **Online vs Batch Serving** | `L103` | `L105` | `L102` | `L103` |
| `L105` | **A/B Testing and Drift Monitoring** | `L104` | `L106` | `L102`, `L103` | `L104` |
| `L106` | **Design YouTube/Netflix Recommendations** | `L105` | `L107` | `L108`, `L109`, `L110` | `L001`, `L025`, `L102`, `L103` |
| `L107` | **Design Search Ranking** | `L106` | `L108` | `L109`, `L110` | `L024`, `L102`, `L104` |
| `L108` | **Design Fraud Detection** | `L107` | `L109` | `L106`, `L110` | `L015`, `L023`, `L018`, `L104` |
| `L109` | **Design Ad Click Prediction** | `L108` | `L110` | `L106`, `L107` | `L014`, `L105`, `L104` |
| `L110` | **Design a ChatGPT-style RAG Chatbot** | `L109` | `—` | `L106`, `L107`, `L108` | `L002`, `L061`, `L080`, `L104` |

## 3. Cross-Part Foundation Paths (Inferred Recommended Tracks)
- **Track A (Core Theory -> LLMs):** `L004` Vectors -> `L005` Linear Reg -> `L014` Logistic Reg -> `L028` Backprop -> `L042` Attention -> `L043` Transformer -> `L046`–`L051` Build/Scale GPT -> `L056`–`L060` Alignment & Agents.
- **Track B (LLM Serving & Systems):** `L043` Transformer -> `L052` Flash/GQA -> `L078` Roofline -> `L079` KV Cache & Paging -> `L080`–`L085` Speculative/Quantization/DeepSeek Serving -> `L086`–`L088` CUDA/Triton -> `L089`–`L090` Compilers.
- **Track C (ML Interview & System Design Capstone):** `L001`–`L003` Intro Case Studies + `L093`–`L101` Toolbox (SQL/DSA) + `L102`–`L105` Framework & Serving -> `L106`–`L110` End-to-End Case Studies.
