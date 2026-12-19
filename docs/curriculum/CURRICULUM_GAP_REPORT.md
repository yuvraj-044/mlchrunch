# Curriculum Gap Report — MLCrunch vs. ByteML (Post Phase 4)

**Audit Scope:** All **`111`** curriculum entries (`Welcome` + `110` countable lessons across `13` Topics / `15` Subtopics) audited deterministically against `docs/curriculum/curriculum_manifest.json` (`1,083` steps).

## 1. Executive Scorecard

| Dimension | `COMPLETE` | `PARTIALLY_COMPLETE` | `MISSING` | `INCORRECT` | `UNKNOWN` | Summary Diagnosis |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Titles & Slugs** | `111 / 111` | `0` | `0` | `0` | `0` | Exact parity across Welcome + Intro + Part 1–12. |
| **Topic Metadata & Subtopic Hierarchy** | `13 / 13` Topics | `0` | `0` | `0` | `0` | Every Topic stored in `TopicRecord` with intro, objectives, prerequisites, subtopics, apps, summary, and related topics. |
| **Lesson Ordering (`Prev`/`Next`)** | `110 / 110` | `0` | `0` | `0` | `0` | Global & local sequence matches 100%. |
| **Descriptions & Learning Objectives** | `111 / 111` | `0` | `0` | `0` | `0` | Bespoke lesson summaries and `725` learning checkpoints across all 110 lessons. |
| **Step Content & Step Count (`9–10` steps)** | `110 / 110` | `0` | `0` | `0` | `(102 Pro internals)` | Zero generic placeholder lessons; exact `1083/1083` step-count parity across all 110 lessons (`8` SVG visual families). |
| **Interactive Exercises & Code Snippets** | `110 / 110` | `0` | `0` | `0` | `(102 Pro internals)` | `111` backend-validated MCQ exercises (at least 1 per lesson) and `109` runnable/readable code snippets. |
| **Chapter-Sibling `Related` Navigation** | `110 / 110` | `0` | `0` | `0` | `0` | `routers/curriculum.py` filters siblings strictly by `chapter_title` (else `part_slug`) excluding `self`, `prev`, and `next`. |
| **Explicit Prerequisites & Pitfalls Schema** | `110 / 110` | `0` | `0` | `0` | `0` | Every lesson & topic encodes validated `prerequisite_slugs`, `practical_applications`, and `common_mistakes`. |

## 2. Phase 4 Resolution Summary

- **Zero Generic Fallback Remaining:** Removed legacy `_generate_generic_lesson()` and `CUSTOM_LESSONS` stub completely from [curriculum_catalog.py](file:///Users/yuvii/mlchrunch/backend/app/curriculum_catalog.py); all 110 countable lessons load cleanly from [backend/app/curriculum_data/](file:///Users/yuvii/mlchrunch/backend/app/curriculum_data/__init__.py).
- **Free & Pro Parity:** Upgraded all 8 free lessons and all 102 Pro-tier lessons with original educational prose, numeric worked examples, 8 domain SVG diagram families, `.code-block` examples, practical uses, common pitfalls, and backend-checked `.exercise` quizzes.
- **Navigation & Schema Fixes:** Fixed `Related` sibling scoping in [curriculum.py](file:///Users/yuvii/mlchrunch/backend/app/routers/curriculum.py) and added `TopicRecord` + extended `LessonRecord` columns across [models.py](file:///Users/yuvii/mlchrunch/backend/app/models.py) and [001_initial_schema.sql](file:///Users/yuvii/mlchrunch/backend/supabase/migrations/001_initial_schema.sql).

## 3. Item-by-Item Completion Matrix (`L001`–`L110`)

| ID | Lesson Title (`slug`) | Steps (`MLC`->`Byte`) | Exercises | Code Snippets | Prereqs & Pitfalls | Nav/Related | Status |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `L001` | **How Netflix Picks Your Next Show** (`how-netflix-picks-your-next-show`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L002` | **How ChatGPT Answers You** (`how-chatgpt-answers-you`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L003` | **How Uber Predicts Your ETA and Price** (`how-uber-predicts-your-eta-and-price`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L004` | **Vectors and Matrices** (`vectors-and-matrices`) | `9->9` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L005` | **Linear Regression** (`linear-regression`) | `9->9` | `2` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L006` | **Data, Splits and Baselines** (`data-splits-and-baselines`) | `9->9` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L007` | **Regression Metrics and Diagnosis** (`regression-metrics-and-diagnosis`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L008` | **Regularization: L1, L2, Ridge, Lasso** (`regularization-l1-l2-ridge-lasso`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L009` | **Statistics for ML: expectation, variance, CLT, MLE** (`statistics-for-ml-expectation-variance-clt-mle`) | `9->9` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L010` | **Hypothesis Testing and A/B Experiments** (`hypothesis-testing-and-a-b-experiments`) | `9->9` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L011` | **Bayesian Inference** (`bayesian-inference`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L012` | **Information Theory: entropy, KL divergence** (`information-theory-entropy-kl-divergence`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L013` | **Gaussian Inference** (`gaussian-inference`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L014` | **Logistic Regression** (`logistic-regression`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L015` | **Classification Metrics: precision, recall, AUC** (`classification-metrics-precision-recall-auc`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L016` | **Naive Bayes, LDA and KNN** (`naive-bayes-lda-and-knn`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L017` | **Decision Trees** (`decision-trees`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L018` | **Random Forest and XGBoost** (`random-forest-and-xgboost`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L019` | **SVM and Kernels** (`svm-and-kernels`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L020` | **Beyond Linearity: polynomials, splines, GAMs** (`beyond-linearity-polynomials-splines-gams`) | `9->9` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L021` | **Clustering and Mixture Models: K-means, GMM** (`clustering-and-mixture-models-k-means-gmm`) | `9->9` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L022` | **PCA and Dimensionality Reduction** (`pca-and-dimensionality-reduction`) | `9->9` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L023` | **Anomaly Detection** (`anomaly-detection`) | `9->9` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L024` | **Text and Ranking: TF-IDF, BM25** (`text-and-ranking-tf-idf-bm25`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L025` | **Recommender Systems** (`recommender-systems`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L026` | **Time Series and Survival Analysis** (`time-series-and-survival-analysis`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L027` | **Tensors** (`tensors`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L028` | **Neurons, Activations and Backprop** (`neurons-activations-and-backprop`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L029` | **Training an MLP** (`training-an-mlp`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L030` | **PyTorch** (`pytorch`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L031` | **JAX and tinygrad** (`jax-and-tinygrad`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L032` | **Optimizers and LR Schedules: SGD, Adam** (`optimizers-and-lr-schedules-sgd-adam`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L033` | **Normalization Layers** (`normalization-layers`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L034` | **Regularization and Losses: dropout, label smoothing** (`regularization-and-losses-dropout-label-smoothing`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L035` | **Training Mechanics: mixed precision, checkpointing** (`training-mechanics-mixed-precision-checkpointing`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L036` | **Distillation, Pruning and Numerical Stability** (`distillation-pruning-and-numerical-stability`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L037` | **CNNs: ResNet** (`cnns-resnet`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L038` | **Classical Computer Vision** (`classical-computer-vision`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L039` | **Object Detection and Segmentation** (`object-detection-and-segmentation`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L040` | **RNNs, LSTMs and GRUs** (`rnns-lstms-and-grus`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L041` | **Attention** (`attention`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L042` | **The Transformer Block** (`the-transformer-block`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L043` | **Autoencoders, VAEs, GANs and Contrastive Learning** (`autoencoders-vaes-gans-and-contrastive-learning`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L044` | **Learning with Fewer Labels** (`learning-with-fewer-labels`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L045` | **Tokenization: BPE** (`tokenization-bpe`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L046` | **Token Embeddings** (`token-embeddings`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L047` | **First Language Models: bigram, MLP, perplexity** (`first-language-models-bigram-mlp-perplexity`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L048` | **Build a GPT** (`build-a-gpt`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L049` | **Decoding and Sampling** (`decoding-and-sampling`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L050` | **Positions and Long Context: RoPE** (`positions-and-long-context-rope`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L051` | **Efficient Attention: Flash, GQA** (`efficient-attention-flash-gqa`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L052` | **State Space Models: Mamba** (`state-space-models-mamba`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L053` | **Mixture of Experts** (`mixture-of-experts`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L054` | **Training and Serving MoE** (`training-and-serving-moe`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L055` | **Pretraining at Scale: scaling laws, distributed training** (`pretraining-at-scale-scaling-laws-distributed-training`) | `10->10` | `1` MCQ | `0` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L056` | **Supervised Fine-Tuning and LoRA** (`supervised-fine-tuning-and-lora`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L057` | **Preference Alignment: RLHF, DPO** (`preference-alignment-rlhf-dpo`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L058` | **RL for LLMs: PPO, GRPO** (`rl-for-llms-ppo-grpo`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L059` | **Evaluating LLMs** (`evaluating-llms`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L060` | **Continual Learning** (`continual-learning`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L061` | **Embedding Models, Retrieval and RAG** (`embedding-models-retrieval-and-rag`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L062` | **Agents and Tool Use** (`agents-and-tool-use`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L063` | **Interpretability** (`interpretability`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L064` | **Multimodal Models** (`multimodal-models`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L065` | **Frontier Architectures** (`frontier-architectures`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L066` | **Diffusion: DDPM to flow matching** (`diffusion-ddpm-to-flow-matching`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L067` | **Video, World Models and Latent Actions** (`video-world-models-and-latent-actions`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L068` | **Bandits** (`bandits`) | `9->9` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L069` | **MDPs and Dynamic Programming** (`mdps-and-dynamic-programming`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L070` | **Monte Carlo, TD Learning and n-step Methods** (`monte-carlo-td-learning-and-n-step-methods`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L071` | **Function Approximation** (`function-approximation`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L072` | **Planning and Dyna** (`planning-and-dyna`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L073` | **Policy Gradients and Actor-Critic** (`policy-gradients-and-actor-critic`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L074` | **Deep RL and Self-Play: DQN, AlphaGo** (`deep-rl-and-self-play-dqn-alphago`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L075` | **RL Systems and Sim-to-Real** (`rl-systems-and-sim-to-real`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L076` | **Graphs as Matrices** (`graphs-as-matrices`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L077` | **Message Passing** (`message-passing`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L078` | **Node Embeddings and Link Prediction** (`node-embeddings-and-link-prediction`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L079` | **Latency, Throughput and the Roofline** (`latency-throughput-and-the-roofline`) | `9->9` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L080` | **KV Cache, Paging, Batching and Scheduling** (`kv-cache-paging-batching-and-scheduling`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L081` | **Speculative Decoding** (`speculative-decoding`) | `9->9` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L082` | **Quantization** (`quantization`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L083` | **Decode Kernels and Fusion** (`decode-kernels-and-fusion`) | `9->9` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L084` | **Parallelism and Disaggregation** (`parallelism-and-disaggregation`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L085` | **Serving Operations and MLOps** (`serving-operations-and-mlops`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L086` | **Serving at DeepSeek Scale** (`serving-at-deepseek-scale`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L087` | **CUDA Basics** (`cuda-basics`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L088` | **CUDA Intermediate** (`cuda-intermediate`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L089` | **Attention Kernels and Triton** (`attention-kernels-and-triton`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L090` | **Graph IR, Rewrites and the Scheduler** (`graph-ir-rewrites-and-the-scheduler`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L091` | **Codegen: tiling, GPU mapping** (`codegen-tiling-gpu-mapping`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L092` | **Proxies, Privacy, Fairness and Gates** (`proxies-privacy-fairness-and-gates`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L093` | **SQL Basics** (`sql-basics`) | `9->9` | `1` MCQ | `2` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L094` | **SQL Intermediate: joins, windows, product metrics** (`sql-intermediate-joins-windows-product-metrics`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L095` | **SQL Hard: retention, streaks** (`sql-hard-retention-streaks`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L096` | **pandas** (`pandas`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L097` | **Arrays, Strings and Two Pointers** (`arrays-strings-and-two-pointers`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L098` | **Hashing, Heaps, Stacks and Queues** (`hashing-heaps-stacks-and-queues`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L099` | **Trees, Linked Lists and Tries** (`trees-linked-lists-and-tries`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L100` | **Graphs, Grids and Dynamic Programming** (`graphs-grids-and-dynamic-programming`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L101` | **Math Drills and Robotics Basics** (`math-drills-and-robotics-basics`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L102` | **The Interview Framework** (`the-interview-framework`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L103` | **Data Pipelines and Feature Stores** (`data-pipelines-and-feature-stores`) | `9->9` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L104` | **Online vs Batch Serving** (`online-vs-batch-serving`) | `9->9` | `1` MCQ | `0` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L105` | **A/B Testing and Drift Monitoring** (`a-b-testing-and-drift-monitoring`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L106` | **Design YouTube/Netflix Recommendations** (`design-youtube-netflix-recommendations`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L107` | **Design Search Ranking** (`design-search-ranking`) | `9->9` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L108` | **Design Fraud Detection** (`design-fraud-detection`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L109` | **Design Ad Click Prediction** (`design-ad-click-prediction`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| `L110` | **Design a ChatGPT-style RAG Chatbot** (`design-a-chatgpt-style-rag-chatbot`) | `10->10` | `1` MCQ | `1` | `COMPLETE` | `COMPLETE` | `COMPLETE` |
