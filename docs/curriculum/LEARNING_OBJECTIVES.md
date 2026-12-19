# Complete Learning Objectives Map (`675` Objectives Across `110` Lessons)

Every MLCrunch lesson exposes explicit **You'll learn** checkpoints on both `/curriculum/[part]` (all 107 part lessons) and `/learn/[slug]` (`6` checkboxes tracking `maxStep >= threshold` on free lessons; bulleted preview list on locked lessons).

| Status in ByteML | Count | Notes |
| :--- | :---: | :--- |
| `COMPLETE` | 3 | `how-netflix-picks-your-next-show`, `linear-regression`, `regularization-l1-l2-ridge-lasso` map domain objectives to progressive step thresholds |
| `PARTIALLY_COMPLETE` | 107 | `_generate_generic_lesson()` renders generic 4-item boilerplate outcomes instead of each lesson's 5–6 concrete domain objectives |

## T00: Intro

### L001 — How Netflix Picks Your Next Show (`how-netflix-picks-your-next-show`, Free)
- Why a homepage is a prediction problem
- What data Netflix collects from you
- How users and titles become vectors
- Candidates → ranking → page layout
- How the model trains and improves
- Cold start and the feedback loop

### L002 — How ChatGPT Answers You (`how-chatgpt-answers-you`, Free)
- Why a chatbot is a next-word predictor
- How text becomes tokens and embeddings
- What attention and the Transformer do
- How probabilities turn into one word
- Why it writes one token at a time
- How pretraining and RLHF make it a chatbot

### L003 — How Uber Predicts Your ETA and Price (`how-uber-predicts-your-eta-and-price`, Free)
- Why ETA and price are two prediction problems
- How a road map becomes a graph and a baseline route
- How ML corrects the ETA
- How hexagons and forecasts track demand and supply
- How surge and the final price are computed
- Serving in real time and the feedback loop

## T01: Part 1: Classical Machine Learning

### L004 — Vectors and Matrices (`vectors-and-matrices`, Free)
- What a vector is: a list and a point
- How to measure the distance between two vectors
- What a dot product computes
- Why datasets are matrices (rows = samples)
- How X times w predicts every row, and matching shapes
- What a transpose and XᵀX are

### L005 — Linear Regression (`linear-regression`, Free)
- What model linear regression fits (slope and intercept)
- What a residual is and why we square it
- How MSE scores a line
- How gradient descent finds the best line
- Normal equation versus gradient descent
- The assumptions and why outliers hurt

### L006 — Data, Splits and Baselines (`data-splits-and-baselines`, Free)
- How a table becomes X (features) and y (target)
- Why we split into train, validation and test
- What data leakage is and how it happens
- When to split by time instead of at random
- Why a baseline comes before any model
- How cross-validation gives a stable estimate

### L007 — Regression Metrics and Diagnosis (`regression-metrics-and-diagnosis`, Free)
- How MAE, RMSE and R² differ
- What adjusted R² and MAPE fix, and where they mislead
- How to read a residual plot
- Outliers, leverage and Cook's distance
- Multicollinearity, VIF and the Q-Q plot
- Diagnosing bias versus variance

### L008 — Regularization: L1, L2, Ridge, Lasso (`regularization-l1-l2-ridge-lasso`, Free)
- Why many features overfit
- How a penalty term changes the loss
- Ridge shrinks, lasso zeroes: the geometry
- How weights move as λ grows
- How to choose λ and prepare features
- The Bayesian view: priors behind the penalties

### L009 — Statistics for ML: expectation, variance, CLT, MLE (`statistics-for-ml-expectation-variance-clt-mle`, Pro)
- Compute an expected value by hand
- Explain variance and standard deviation
- Say why an average is noisy and shrinks with more data
- State the central limit theorem and standard error
- Explain likelihood and derive the Gaussian MLE
- Link MLE to squared error (MSE) and cross-entropy

### L010 — Hypothesis Testing and A/B Experiments (`hypothesis-testing-and-a-b-experiments`, Pro)
- State the null and alternative hypotheses
- Compute a z-score and standard error for two proportions
- Interpret a p-value correctly
- Explain Type I and Type II error and power
- Estimate the sample size for an A/B test
- Avoid peeking and multiple-comparison traps

### L011 — Bayesian Inference (`bayesian-inference`, Pro)
- Write Bayes' rule and avoid the base rate trap
- Explain prior, likelihood and posterior in plain words
- Do a Beta-binomial update by adding counts
- Say how more data sharpens the posterior
- Compare MAP and MLE, and link a prior to regularization
- Tell a credible interval from a confidence interval, and use Thompson sampling

### L012 — Information Theory: entropy, KL divergence (`information-theory-entropy-kl-divergence`, Pro)
- Measure surprise in bits
- Compute the entropy of a fair and a biased coin
- Define cross-entropy and KL divergence
- Explain why cross-entropy loss is entropy plus KL
- Link mutual information to information gain in trees
- Recognize perplexity and the ELBO

### L013 — Gaussian Inference (`gaussian-inference`, Pro)
- Read mean, variance and the 68-95-99.7 rule off a bell
- Describe a multivariate Gaussian: covariance ellipse, marginals, conditionals
- Compute Mahalanobis distance and spot an outlier
- Update a belief as a precision-weighted average
- Explain a Gaussian process and its shrinking uncertainty band
- Say why Gaussians appear everywhere: CLT, MLE, Kalman filter

### L014 — Logistic Regression (`logistic-regression`, Pro)
- Why a straight line fails for yes or no answers
- How the sigmoid turns a score into a probability
- How the threshold and decision boundary work
- How to read a weight as log-odds
- How log loss and gradient descent train the model
- The pitfalls interviewers ask about

### L015 — Classification Metrics: precision, recall, AUC (`classification-metrics-precision-recall-auc`, Pro)
- Why accuracy can mislead on rare classes
- Read a confusion matrix: TP, FP, FN, TN
- Compute precision, recall and F1
- How the threshold trades precision for recall
- Read an ROC curve and its AUC
- Pick the right metric for the job

### L016 — Naive Bayes, LDA and KNN (`naive-bayes-lda-and-knn`, Pro)
- Use Bayes rule to classify with a prior and likelihood
- Why naive Bayes is naive, and why it still works
- Fix zero counts with Laplace smoothing
- How LDA gets a straight boundary from shared shapes
- How KNN votes, and how to choose k
- Compare the bias and variance of all three

### L017 — Decision Trees (`decision-trees`, Pro)
- How a tree is a flowchart of yes/no questions
- How Gini impurity scores a group
- How the best split is chosen (information gain)
- How a tree predicts a new example
- Why deep trees overfit
- How depth limits and pruning fix it

### L018 — Random Forest and XGBoost (`random-forest-and-xgboost`, Pro)
- Why one deep tree has high variance
- How bagging averages many trees
- Why random feature subsets help
- What out-of-bag error and importance are
- How boosting fits residuals round by round
- What XGBoost adds, and forest vs boosting

### L019 — SVM and Kernels (`svm-and-kernels`, Pro)
- Why the widest margin is the safest line
- What support vectors are
- The margin formula 2/‖w‖ and the objective
- How soft margin, C and hinge loss work
- Why linear SVMs fail on ring-shaped data
- How the kernel trick and RBF (radial basis function) bend the boundary

### L020 — Beyond Linearity: polynomials, splines, GAMs (`beyond-linearity-polynomials-splines-gams`, Pro)
- Why a straight line can underfit a curve
- Polynomial regression is still linear regression
- Why high degrees overfit and misbehave
- How splines and knots fix it
- What a GAM (generalized additive model) adds for many features
- Choosing flexibility with cross-validation

### L021 — Clustering and Mixture Models: K-means, GMM (`clustering-and-mixture-models-k-means-gmm`, Pro)
- What clustering does without labels
- The K-means assign and update loop
- What inertia is and how to choose k
- Why K-means needs round, similar groups
- Soft assignment with a Gaussian mixture
- How the EM algorithm trains a GMM

### L022 — PCA and Dimensionality Reduction (`pca-and-dimensionality-reduction`, Pro)
- Why correlated features can be compressed
- Why we center and scale first
- What a principal component is
- How projection and covariance eigenvectors work
- How many components to keep
- PCA limits and pitfalls

### L023 — Anomaly Detection (`anomaly-detection`, Pro)
- Why anomalies are hard: rare and unlabeled
- z-score and Mahalanobis distance
- Isolation Forest: odd points are easy to isolate
- Density methods such as LOF (local outlier factor)
- Choosing a threshold
- Evaluating honestly and avoiding pitfalls

### L024 — Text and Ranking: TF-IDF, BM25 (`text-and-ranking-tf-idf-bm25`, Pro)
- Turn text into word counts (bag of words)
- See why raw counts and common words mislead
- Compute IDF and TF-IDF by hand
- Explain BM25 saturation (k1)
- Explain length normalization (b)
- Know where BM25 fits next to neural search

### L025 — Recommender Systems (`recommender-systems`, Pro)
- Why the rating matrix is mostly empty
- Content-based vs collaborative filtering
- User-based vs item-based neighbors
- Latent factors and dot-product predictions
- How matrix factorization is trained
- Implicit feedback and cold start

### L026 — Time Series and Survival Analysis (`time-series-and-survival-analysis`, Pro)
- Split a series into trend, season and noise
- Why stationarity and differencing matter
- Read an ACF and choose ARIMA terms
- Validate forecasts without leaking the future
- Handle censored data with Kaplan-Meier
- Read a hazard ratio from a Cox model

## T02: Part 2: Deep Learning

### L027 — Tensors (`tensors`, Pro)
- Tell a scalar, vector, matrix and tensor apart
- Picture a batch of photos as one rank 4 tensor
- Read a tensor's rank and shape
- Change a whole tensor with one number (broadcasting)
- Change each color with a short list

### L028 — Neurons, Activations and Backprop (`neurons-activations-and-backprop`, Pro)
- Compute one neuron and one layer by hand
- Explain why activations are needed
- Pick the right activation and explain vanishing gradients
- Run a forward pass and compute the loss
- Do backprop as the chain rule, and derive dW = xᵀ dz
- Gradient checking and weight initialization

### L029 — Training an MLP (`training-an-mlp`, Pro)
- The five moves of a training loop
- How mini-batches, epochs and shuffling work
- Why the learning rate matters most
- How a decision boundary becomes curvy
- How to read train versus validation curves
- A debugging checklist for NaN or flat loss

### L030 — PyTorch (`pytorch`, Pro)
- How tensors move between CPU and GPU
- How autograd records and replays operations
- How to write an nn.Module and a DataLoader
- The canonical training loop, line by line
- What train, eval and no_grad each do
- The classic PyTorch bugs and how to spot them

### L031 — JAX and tinygrad (`jax-and-tinygrad`, Pro)
- Why several frameworks exist for the same math
- JAX: NumPy arrays plus grad, jit, vmap, pmap
- Pure functions, immutability and PRNG keys
- What jit does: trace, XLA compile, cache
- vmap and a functional training step
- How tinygrad differs, and when to pick which

### L032 — Optimizers and LR Schedules: SGD, Adam (`optimizers-and-lr-schedules-sgd-adam`, Pro)
- Why plain SGD zigzags in a ravine
- How momentum and RMSProp fix it, and what Adam combines
- Why AdamW and why transformers use it
- Warmup and decay schedules: cosine, step, one-cycle
- Batch size versus learning rate, and gradient clipping
- The memory bill and the classic interview traps

### L033 — Normalization Layers (`normalization-layers`, Pro)
- Why deep nets need normalization, and why BatchNorm really works
- BatchNorm: axes, formula, γ and β
- Train vs eval, and why small batches break BatchNorm
- LayerNorm, and why transformers use it
- GroupNorm and RMSNorm: other axes, other trade-offs
- Pre-norm vs post-norm, and the interview traps

### L034 — Regularization and Losses: dropout, label smoothing (`regularization-and-losses-dropout-label-smoothing`, Pro)
- Spot overfitting and stop early
- Tell L2 loss from weight decay
- Explain dropout and its train/eval scaling
- Use augmentation, mixup and label smoothing
- Choose a loss: MSE, Huber, cross-entropy, focal
- Compute the cross-entropy gradient by hand

### L035 — Training Mechanics: mixed precision, checkpointing (`training-mechanics-mixed-precision-checkpointing`, Pro)
- Read fp32, fp16 and bf16 bit layouts
- Explain loss scaling and why bf16 skips it
- Budget GPU memory for a 1B-parameter model
- Use checkpointing and accumulation to fit more
- Keep the GPU fed with a good data loader
- Resume runs and keep them reproducible

### L036 — Distillation, Pruning and Numerical Stability (`distillation-pruning-and-numerical-stability`, Pro)
- How a student learns from a teacher's soft targets
- What temperature and the distillation loss do
- Magnitude pruning: structured vs unstructured
- Int8 quantization, PTQ vs QAT and a low-rank side trick
- Stable softmax and the log-sum-exp trick
- Clipping, epsilon, fp16 pitfalls and a NaN checklist

### L037 — CNNs: ResNet (`cnns-resnet`, Pro)
- Why dense layers fail on images
- Slide a kernel and compute a feature map
- Predict output size and parameter count
- Pooling, receptive field and the LeNet to ResNet story
- Why residual connections let nets go deep
- 1×1 convs, bottlenecks and transfer learning

### L038 — Classical Computer Vision (`classical-computer-vision`, Pro)
- How images are numbers, and colour spaces
- Blur and Sobel as sliding kernels
- Canny edges and Harris corners
- Match features with SIFT or ORB and fit with RANSAC
- HOG + SVM, optical flow and augmentation
- Why deep learning replaced hand-crafted features

### L039 — Object Detection and Segmentation (`object-detection-and-segmentation`, Pro)
- Tell classification, detection and segmentation apart
- Compute IoU for two boxes by hand
- Explain anchors and two-stage vs one-stage detectors
- Fix class imbalance with focal loss
- Run NMS and compute average precision step by step
- Describe U-Net, Mask R-CNN and Dice loss

### L040 — RNNs, LSTMs and GRUs (`rnns-lstms-and-grus`, Pro)
- Explain why sequences need a model with memory
- Compute an RNN step by hand and unroll it in time
- Explain vanishing and exploding gradients in BPTT
- Draw an LSTM and say why it fixes vanishing gradients
- Compare LSTM and GRU
- Explain seq2seq, teacher forcing and why transformers won

### L041 — Attention (`attention`, Pro)
- Explain the seq2seq bottleneck that attention removes
- Compute attention by hand: scores, softmax, weighted sum
- Say why we divide by √d_k
- Tell self, cross and causal attention apart
- Write the tensor shapes of multi-head attention
- State the O(T²) cost and why positions are needed

### L042 — The Transformer Block (`the-transformer-block`, Pro)
- Trace tokens through embeddings, blocks and the head
- Explain the residual connection around each sublayer
- Say what the FFN does and why it is 4d wide
- Explain LayerNorm and pre-norm vs post-norm
- Tell encoder-only, decoder-only and encoder-decoder apart
- Count the parameters of a block and of a whole model

### L043 — Autoencoders, VAEs, GANs and Contrastive Learning (`autoencoders-vaes-gans-and-contrastive-learning`, Pro)
- Explain the bottleneck and reconstruction loss
- Say why a plain autoencoder cannot generate
- Write the VAE loss and explain reparameterization
- Contrast VAE, GAN and diffusion
- Compute an InfoNCE loss by hand

### L044 — Learning with Fewer Labels (`learning-with-fewer-labels`, Pro)
- Explain why labels are the bottleneck
- Choose linear probe vs fine-tuning
- Describe pseudo-labeling and FixMatch
- Pick what to label with uncertainty and diversity
- Match a technique to your label budget

## T03: Part 3: Large Language Models

### L045 — Tokenization: BPE (`tokenization-bpe`, Pro)
- Say why characters and whole words both fail
- Run the BPE merge loop on a tiny corpus
- Encode a new word with a merge table
- Explain byte-level BPE and special tokens
- Weigh vocab size trade-offs and name the tokenizers
- Predict tokenizer-caused LLM quirks

### L046 — Token Embeddings (`token-embeddings`, Pro)
- Say why ids and one-hot vectors are not enough
- Show one-hot × E is a row lookup
- Read geometry: cosine and king - man + woman
- Explain how embeddings are learned
- Compute the table size and explain weight tying
- Contrast static and contextual embeddings

### L047 — First Language Models: bigram, MLP, perplexity (`first-language-models-bigram-mlp-perplexity`, Pro)
- What a language model is: P(next token | context)
- Build and sample a bigram table from real counts
- Why counting fails: no context, V^n tables
- How an embedding + MLP model fixes it
- Cross-entropy as average negative log-probability
- Perplexity, bits per byte and the train/val gap

### L048 — Build a GPT (`build-a-gpt`, Pro)
- The decoder-only skeleton, end to end
- Token + position embeddings
- Inside one block: attention, MLP, skips, pre-LN
- The causal mask as a triangle
- Final norm, LM head, logits and weight tying
- Teacher forcing and targets shifted by one
- Counting parameters: about 12 · L · d²
- The training loop and one full forward pass
- GPT-2 small as the real-world anchor

### L049 — Decoding and Sampling (`decoding-and-sampling`, Pro)
- Turn logits into probabilities with softmax
- Contrast greedy decoding with sampling
- Predict what temperature does to a distribution
- Apply top-k, top-p and min-p cut-offs by hand
- Explain beam search and why it sounds bland
- Describe the decode loop, stop rules and JSON mode
- Say why temperature 0 is not always deterministic

### L050 — Positions and Long Context: RoPE (`positions-and-long-context-rope`, Pro)
- Explain why attention alone cannot see word order
- Compare sinusoidal, learned absolute, relative and ALiBi
- Show by hand that RoPE scores depend only on distance
- Describe how frequency bands cover near and far positions
- Say why models fail beyond the trained length
- Name PI, NTK-aware and YaRN, and the cost of long context

### L051 — Efficient Attention: Flash, GQA (`efficient-attention-flash-gqa`, Pro)
- Why attention costs T² compute and memory
- Why moving data, not math, is the real bottleneck
- How FlashAttention cuts attention into small tiles
- Why Flash is exact yet faster
- How MQA and GQA shrink the KV cache
- What sliding window, sparse and MLA do

### L052 — State Space Models: Mamba (`state-space-models-mamba`, Pro)
- Why SSMs trade the KV cache for a fixed state
- The recurrence and its convolution view
- Why fixed weights cannot choose what to keep
- How Mamba lets the input choose what to keep
- Parallel scan and the Mamba block
- Where Mamba wins and fails, and why hybrids exist

### L053 — Mixture of Experts (`mixture-of-experts`, Pro)
- Say why the FFN is the part worth replacing
- Draw a router: linear layer, softmax, top-k
- Compute the gates for one token by hand
- Tell total from active parameters
- Explain why MoE is cheap per token but not in memory
- Describe shared and fine-grained experts and where MoE layers sit

### L054 — Training and Serving MoE (`training-and-serving-moe`, Pro)
- Explain expert collapse and why it happens
- Explain the balancing penalty and the z-loss
- Work out a capacity factor and token dropping
- Describe expert parallelism and its all-to-all
- Explain MoE serving: memory, batch size, hot experts
- Say how upcycling and fine-tuning work

### L055 — Pretraining at Scale: scaling laws, distributed training (`pretraining-at-scale-scaling-laws-distributed-training`, Pro)
- How raw web text becomes training tokens
- Estimate compute with a simple rule (6 N D)
- Read a scaling law and the Chinchilla rule
- Why training needs 16 bytes per parameter
- Tell the three ways of splitting a model apart
- Judge a run with MFU and survive loss spikes

### L056 — Supervised Fine-Tuning and LoRA (`supervised-fine-tuning-and-lora`, Pro)
- Tell a base model from an instruct model
- Describe SFT data, chat templates and the loss mask
- Explain why small clean data can beat big noisy data
- Explain why full fine-tuning is so expensive
- Explain LoRA as a frozen matrix plus two thin ones, with real parameter counts
- Cover merging, QLoRA and forgetting

### L057 — Preference Alignment: RLHF, DPO (`preference-alignment-rlhf-dpo`, Pro)
- Explain why SFT alone is not enough
- Describe a preference pair (chosen vs rejected)
- Draw the three RLHF stages
- Explain the reward model's pairwise loss and the leash
- Get the intuition behind DPO and beta
- Compare RLHF with DPO and name the variants

### L058 — RL for LLMs: PPO, GRPO (`rl-for-llms-ppo-grpo`, Pro)
- The LLM as a policy; rollout and reward
- Verifiable rewards (RLVR) versus reward models
- Policy gradient in one line
- PPO: critic, advantage, clip and KL
- GRPO: group-relative advantage, no critic
- R1-style reasoning RL and its pitfalls

### L059 — Evaluating LLMs (`evaluating-llms`, Pro)
- Why grading LLMs is hard
- Perplexity and task benchmarks
- pass@k and contamination
- LLM judges and human arenas
- Golden sets, CI and red teaming
- Calibration, faithfulness, evaluating a chatbot

### L060 — Continual Learning (`continual-learning`, Pro)
- Catastrophic forgetting and why it happens
- Replay and EWC
- Adapters, task vectors and merging
- Data mixing, RAG and knowledge editing
- Stability-plasticity and measuring forgetting

### L061 — Embedding Models, Retrieval and RAG (`embedding-models-retrieval-and-rag`, Pro)
- Explain why LLMs need retrieval and when RAG beats fine-tuning
- Say how embedding models are trained and why cosine finds meaning
- Choose a chunk size and defend the trade-off
- Describe HNSW, IVF and PQ, and compute RRF by hand
- Draw the RAG pipeline and name its failure modes
- Compute recall@k and MRR

### L062 — Agents and Tool Use (`agents-and-tool-use`, Pro)
- Draw the think, act, observe loop and say who runs the tools
- Write a function-calling schema and trace one tool call
- Compare ReAct, plan-then-execute and replanning, and design agent memory
- Compute 0.95^10 and name ways to raise multi-step reliability
- Explain guardrails, sandboxing and prompt injection
- Decide when an agent is the wrong tool

### L063 — Interpretability (`interpretability`, Pro)
- Why we look inside a model
- Probes and why attention is not an explanation
- The residual stream and the logit lens
- Activation patching: testing what is causal
- Superposition, SAEs and steering vectors
- Circuits, induction heads and the limits

### L064 — Multimodal Models (`multimodal-models`, Pro)
- Why an LLM needs an encoder and a connector
- How a ViT turns patches into tokens
- How CLIP aligns images and text
- Projector versus cross-attention fusion
- Audio, native models and token cost
- How to add vision to an LLM and what fails

### L065 — Frontier Architectures (`frontier-architectures`, Pro)
- Name every part of a modern LLM block
- Say what changed from GPT-2 to LLaMA
- Explain why RMSNorm and SwiGLU
- Explain test-time compute and reasoning models
- Compare the three scaling axes
- Describe the stack from data to serving

## T04: Part 4: Diffusion and World Models

### L066 — Diffusion: DDPM to flow matching (`diffusion-ddpm-to-flow-matching`, Pro)
- Write the forward noising formula and compute x_t
- Explain the noise-prediction loss
- Describe DDPM sampling and why it is slow
- Compare U-Net and DiT denoisers
- Explain latent diffusion and guidance
- Contrast DDIM, score and flow matching

### L067 — Video, World Models and Latent Actions (`video-world-models-and-latent-actions`, Pro)
- Explain why video needs spacetime tokens
- Compare per-frame, factorised and full attention
- Describe a world model and Dreamer's RSSM
- Plan with a model using CEM and MPC
- Explain latent actions (Genie) and JEPA
- Name the main failure modes

## T05: Part 5: Reinforcement Learning

### L068 — Bandits (`bandits`, Pro)
- Why explore vs exploit is a real trade-off
- How to estimate arm values and why greedy fails
- How to score a strategy with regret
- Epsilon-greedy, UCB and Thompson sampling
- Contextual bandits, A/B tests and recommenders
- The interview checklist and traps

### L069 — MDPs and Dynamic Programming (`mdps-and-dynamic-programming`, Pro)
- The agent loop and the five parts of an MDP
- Return, discounting and why gamma is below 1
- Policy, V and Q
- Bellman expectation and policy evaluation
- Policy iteration and value iteration
- Why tables stop scaling, and what comes next

### L070 — Monte Carlo, TD Learning and n-step Methods (`monte-carlo-td-learning-and-n-step-methods`, Pro)
- Learn values from sampled experience, no model
- How Monte Carlo averages full returns
- The bias and variance of MC vs TD
- The TD(0) update and the TD error
- SARSA vs Q-learning, on- vs off-policy
- n-step returns and TD(λ) traces

### L071 — Function Approximation (`function-approximation`, Pro)
- Why tables fail and what to do instead
- Value-function approximation and the VE objective
- Linear features and tile coding
- The semi-gradient TD(0) update, by hand
- Neural nets as value functions
- The deadly triad and how DQN copes

### L072 — Planning and Dyna (`planning-and-dyna`, Pro)
- Say why real steps are the bottleneck of model-free RL
- Describe a model as a predictor of (reward, next state)
- Draw the Dyna loop and write Dyna-Q
- Explain why prioritized sweeping beats random replay
- Run the four phases of MCTS with the UCT rule
- Explain stale models and compounding model error

### L073 — Policy Gradients and Actor-Critic (`policy-gradients-and-actor-critic`, Pro)
- Explain why we learn the policy directly
- Compute the REINFORCE gradient for a softmax policy
- Explain reward-to-go and why a baseline stays unbiased
- Draw actor-critic and compute a TD error
- Compute GAE backward in one pass
- Sketch the PPO clip and map RLHF onto RL

### L074 — Deep RL and Self-Play: DQN, AlphaGo (`deep-rl-and-self-play-dqn-alphago`, Pro)
- Explain why Atari needs a network, not a Q-table
- Write the DQN target and loss with real numbers
- Say what replay and the target network each fix
- Explain Double DQN and overestimation
- Describe policy and value heads and PUCT search
- Walk through AlphaZero self-play and MuZero

### L075 — RL Systems and Sim-to-Real (`rl-systems-and-sim-to-real`, Pro)
- Explain why RL is data-hungry and brittle
- Draw an actor-learner setup and explain policy lag and V-trace
- Shape a reward safely and spot reward hacking
- Explain the sim-to-real gap and domain randomization
- Explain why offline RL needs conservatism
- Debug a stuck RL run and answer common interview traps

## T06: Part 6: Graph Neural Networks

### L076 — Graphs as Matrices (`graphs-as-matrices`, Pro)
- Why graphs are not grids or sequences
- Read a graph as adjacency, degree and Laplacian matrices
- Normalize so hubs do not shout
- See random walks and PageRank as repeated matrix steps
- Tell smooth patterns from wiggly ones on a graph
- Tell node, edge and graph level tasks apart

### L077 — Message Passing (`message-passing`, Pro)
- Write a GNN layer as aggregate then update
- Compute a GCN layer by hand
- Relate layers to hops and receptive fields
- Compare GCN, GraphSAGE and GAT aggregation
- Explain over-smoothing and its fixes
- Know what message passing cannot see, and why sum helps
- Batch graphs and read out a graph vector
- Scale past neighbor explosion

### L078 — Node Embeddings and Link Prediction (`node-embeddings-and-link-prediction`, Pro)
- Say why node embeddings beat adjacency rows
- Describe DeepWalk and node2vec walks
- Pull neighbors together and push strangers apart
- Score links with a dot product
- Check results with AUC and hard negatives
- See how embeddings can score facts (TransE)
- Contrast transductive and inductive models
- Name production uses and common traps

## T07: Part 7: Inference Engineering

### L079 — Latency, Throughput and the Roofline (`latency-throughput-and-the-roofline`, Pro)
- Define TTFT, TPOT, end-to-end latency and throughput
- Tell prefill (compute-bound) from decode (memory-bound)
- Think of a busy cook waiting on deliveries (intensity)
- Read a roofline plot and find the ridge point
- Do bytes-per-token math for a real-size model
- Explain what batching and KV reads do to speed

### L080 — KV Cache, Paging, Batching and Scheduling (`kv-cache-paging-batching-and-scheduling`, Pro)
- Count the notes (KV cache) per token and per chat
- Explain fragmentation and why paging fixes it
- Describe paging with a block table, and prefix reuse
- Contrast static and continuous batching
- Explain chunked prefill and its TTFT/TPOT trade
- Describe the scheduler loop and preemption

### L081 — Speculative Decoding (`speculative-decoding`, Pro)
- Explain the draft-and-verify idea and why it is faster
- Walk through accept, reject and the free extra token
- Show why the output stays exactly the big model's
- Estimate tokens per pass and the speedup
- Compare ways to get drafts (small model, extra heads, lookup)
- Say when speculation helps and when it hurts

### L082 — Quantization (`quantization`, Pro)
- Explain why fewer bits make memory-bound decode faster
- Compare FP16, BF16, FP8, INT8 and INT4
- Quantize and dequantize with a scale and zero-point
- Choose per-tensor, per-channel or group scales
- Explain outliers, SmoothQuant, GPTQ and AWQ in plain words
- Pick weight-only, W8A8, FP8 and KV-cache quantization
- Compare PTQ and QAT and how to evaluate

### L083 — Decode Kernels and Fusion (`decode-kernels-and-fusion`, Pro)
- Explain why decode is many tiny kernels
- Compute when launch overhead dominates
- Explain operator fusion and count memory trips
- Describe FlashAttention and online softmax
- Explain Flash-Decoding for long context
- Use CUDA graphs, torch.compile and fused weights
- Know where fusion stops and bytes take over

### L084 — Parallelism and Disaggregation (`parallelism-and-disaggregation`, Pro)
- Compute per-GPU weight memory under tensor parallelism
- Explain 'each GPU does part, then they add up' (2 all-reduces per layer)
- Estimate all-reduce time on NVLink versus InfiniBand
- Compute the pipeline bubble
- Spot expert load imbalance from a token matrix
- Explain ring-style context parallelism
- Decide when prefill-decode disaggregation pays for its KV transfer

### L085 — Serving Operations and MLOps (`serving-operations-and-mlops`, Pro)
- Explain why p99, not the mean, defines an SLO
- Compute cost per million tokens and why utilisation rules it
- Pick an autoscaling signal and plan for load-time lag
- Describe cache-aware routing and multi-LoRA serving
- Ship a model change with shadow, canary and eval gates
- Name the dashboards and failure responses interviewers expect

### L086 — Serving at DeepSeek Scale (`serving-at-deepseek-scale`, Pro)
- Explain why 671B total and 37B active parameters shape the layout
- Compute MLA's KV-cache saving over full attention
- Explain why sparse MoE decode needs huge batches and expert parallelism
- Describe prefill and decode units and redundant experts
- Explain dual micro-batch overlap, FP8 scaling and MTP
- Estimate a service's daily cost from GPUs and tokens

## T08: Part 8: GPU Programming: CUDA and Triton

### L087 — CUDA Basics (`cuda-basics`, Pro)
- Why a GPU beats a CPU on simple, parallel work
- Thread, block and grid, and the index formula
- Read a vector-add kernel line by line
- Host vs device memory and the launch recipe
- Warps and occupancy in plain words
- Check errors and avoid async traps

### L088 — CUDA Intermediate (`cuda-intermediate`, Pro)
- The four memory levels and why they matter
- Coalesced vs strided global loads
- Count the traffic of a naive matmul
- Tiling with shared memory, by the numbers
- Bank conflicts, divergence and warp reductions
- Streams, events and the Nsight profiling loop

### L089 — Attention Kernels and Triton (`attention-kernels-and-triton`, Pro)
- Count the HBM traffic of naive attention
- Tile attention so scores stay in SRAM
- Online softmax with a running max, by hand
- The FlashAttention algorithm and what it saves
- Triton: programs, blocks, masks, fused softmax
- Autotuning and choosing Triton, CUDA or a library

## T09: Part 9: ML Compilers

### L090 — Graph IR, Rewrites and the Scheduler (`graph-ir-rewrites-and-the-scheduler`, Pro)
- Explain eager vs graph mode and why compilers want a graph
- Capture a program as an IR graph (fx, jaxpr, Dynamo)
- Apply folding, DCE, CSE and fusion by hand
- Plan memory with buffer reuse
- Show how op order changes peak memory
- Spot graph breaks and dynamic-shape recompiles

### L091 — Codegen: tiling, GPU mapping (`codegen-tiling-gpu-mapping`, Pro)
- Explain why a naive loop nest wastes memory bandwidth
- Tile loops and compute the saving in loads
- Map tiles to blocks and elements to threads
- Stage data through shared memory and registers
- Say when tensor cores apply
- Describe autotuning and how Inductor emits Triton

## T10: Part 10: AI Safety and Governance

### L092 — Proxies, Privacy, Fairness and Gates (`proxies-privacy-fairness-and-gates`, Pro)
- Name the true goal behind a proxy metric
- Spot proxy features and measure gaps by group
- Apply k-anonymity and explain differential privacy
- Compute fairness metrics from confusion matrices
- Explain why fairness criteria conflict
- Lay out launch gates and the EU AI Act tiers

## T11: Part 11: Toolbox

### L093 — SQL Basics (`sql-basics`, Pro)
- Read tables, keys and a simple SELECT
- Aggregate and GROUP BY
- Tell WHERE from HAVING
- Handle NULL correctly
- Explain the logical execution order
- Use CASE and DISTINCT

### L094 — SQL Intermediate: joins, windows, product metrics (`sql-intermediate-joins-windows-product-metrics`, Pro)
- Pick INNER vs LEFT JOIN and find unmatched rows
- Spot and fix join fan-out
- Structure queries with CTEs and subqueries
- Use window functions to rank and keep rows
- Pull the top-N per group
- Compute running totals, DAU and funnels

### L095 — SQL Hard: retention, streaks (`sql-hard-retention-streaks`, Pro)
- Compute D1 retention without losing users
- Build a retention matrix and read censored cells
- Find streaks with gaps and islands
- Sessionize clicks with LAG and a running sum
- Compute rolling averages and percentiles
- Avoid NOT IN, integer division and fan-out traps

### L096 — pandas (`pandas`, Pro)
- Describe a DataFrame, Series, index and dtypes
- Select rows with loc, iloc and boolean masks
- Use groupby with agg and transform, and map them to SQL
- Merge tables and predict the row count
- Reshape with pivot_table and melt
- Vectorize, handle NaN and dates, and dodge the classic traps

### L097 — Arrays, Strings and Two Pointers (`arrays-strings-and-two-pointers`, Pro)
- Compare algorithms with Big-O and know Python's costs
- Solve sorted-array problems with two pointers
- Edit in place and slide a window over a string
- Answer range queries with prefix sums and a hash map
- Binary search a list, or search on the answer
- Merge intervals and handle strings

### L098 — Hashing, Heaps, Stacks and Queues (`hashing-heaps-stacks-and-queues`, Pro)
- Explain how a hash map finds a key in O(1) and what collisions do
- Use a dict for two-sum, counting and grouping anagrams
- Build an LRU cache from a dict plus an ordered list
- Use heaps for top-k and a running median
- Use a stack for brackets and next-greater problems
- Use a queue or deque for BFS and sliding windows

### L099 — Trees, Linked Lists and Tries (`trees-linked-lists-and-tries`, Pro)
- Name the four tree traversals and write one recursively
- Search, insert and validate a binary search tree
- Find a lowest common ancestor
- Reverse a linked list in place
- Detect a cycle with fast and slow pointers
- Merge sorted lists with a dummy node
- Build a trie for prefix search

### L100 — Graphs, Grids and Dynamic Programming (`graphs-grids-and-dynamic-programming`, Pro)
- Model a problem as a graph and store it as an adjacency list
- Choose BFS, DFS or Dijkstra from the shape of the question
- Order tasks with a topological sort and merge groups with union-find
- Treat a grid as an implicit graph and count islands
- Turn a recursion into memoization or a bottom-up table
- Fill edit distance, knapsack and LIS tables and state their cost

### L101 — Math Drills and Robotics Basics (`math-drills-and-robotics-basics`, Pro)
- Apply Bayes' rule with base rates, in counts and in odds
- Use linearity of expectation and the birthday bound
- Read eigenvalues, rank, SVD and projection from small matrices
- Run a gradient by hand with the chain rule
- Move points between frames with homogeneous transforms
- Explain forward and inverse kinematics, the Kalman filter, PID and SLAM

## T12: Part 12: ML System Design

### L102 — The Interview Framework (`the-interview-framework`, Pro)
- Run a 45-minute design interview in seven rounds
- Ask the clarifying questions that fix scope and scale
- Separate business, ML and guardrail metrics
- Turn raw data into features and a label without leaking
- Pick a baseline and justify model complexity
- Split by time and read slice metrics
- Sketch serving with a latency budget and a capacity estimate
- Phrase trade-offs and avoid the classic mistakes

### L103 — Data Pipelines and Feature Stores (`data-pipelines-and-feature-stores`, Pro)
- Explain why the model is a small part of an ML system
- Choose between batch and streaming pipelines
- Define labels and handle label delay
- Gate bad rows with data quality checks
- Join features as-of the prediction time
- Spot and prevent training-serving skew
- Sketch a feature store and an embedding store

### L104 — Online vs Batch Serving (`online-vs-batch-serving`, Pro)
- Choose batch, online or hybrid serving
- Split a p99 latency budget across a request path
- Design a retrieve-then-rank funnel
- Estimate the gain from caching and the traps it adds
- Explain dynamic batching and model servers
- Plan fallbacks and a circuit breaker
- Release with shadow, canary and rollback

### L105 — A/B Testing and Drift Monitoring (`a-b-testing-and-drift-monitoring`, Pro)
- Randomize users with a stable hash
- Pick primary, secondary and guardrail metrics
- Estimate the sample size for a target lift
- Read a result with its interval and decide
- Avoid peeking and multiple-metric false alarms
- Detect SRM, novelty and interference
- Measure PSI and tell data drift from concept drift

### L106 — Design YouTube/Netflix Recommendations (`design-youtube-netflix-recommendations`, Pro)
- Clarify requirements and pick metrics before architecture
- Size the funnel with back-of-envelope math
- Build labels from impressions and watch time
- Retrieve with a two-tower model and ANN
- Rank with multi-task heads and a blend
- Cover cold start, diversity, serving and evaluation

### L107 — Design Search Ranking (`design-search-ranking`, Pro)
- Pick relevance and behavior metrics, then size the pipeline
- Parse queries and retrieve with BM25 + dense search
- Rank in two stages and measure with NDCG
- Correct position bias with IPW
- Serve with scatter-gather and evaluate safely

### L108 — Design Fraud Detection (`design-fraud-detection`, Pro)
- Pick business and model metrics, not accuracy
- Handle imbalance and delayed labels
- Build velocity and graph features
- Choose thresholds from costs
- Serve, review and adapt to attackers

### L109 — Design Ad Click Prediction (`design-ad-click-prediction`, Pro)
- Rank ads by eCPM = bid × pCTR
- Explain why calibration matters, not only AUC
- Build labels from impression and click logs
- Describe an embedding + FM + MLP CTR model
- Fix the odds after negative downsampling
- Handle delayed labels and serve in about 100 ms
- Evaluate offline and online and name the pitfalls

### L110 — Design a ChatGPT-style RAG Chatbot (`design-a-chatgpt-style-rag-chatbot`, Pro)
- Sketch the offline index and online answer paths
- Chunk documents with overlap and metadata
- Pick embeddings, a vector DB and size the storage
- Combine dense and BM25 search, then rerank
- Budget the prompt tokens and the cost of a chat
- Rewrite follow-up questions and keep memory
- Cut first-token latency with streaming and caches
- Defend against injection, leaks and PII
- Evaluate retrieval and answers separately
