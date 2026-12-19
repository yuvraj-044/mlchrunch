"""Lessons L014-L019: 1.3 Classification and Tree Models."""

LESSONS_PART_01C: dict[str, dict] = {
    "logistic-regression": {
        "summary": "Classify binary outcomes using log-odds, the sigmoid squashing curve, binary cross-entropy loss, gradient descent, and calibrated decision thresholds.",
        "family": "prob",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["sig", "Sigmoid"], ["odds", "Odds Ratio"], ["loss", "Log Loss"], ["thresh", "Threshold"]],
        "prerequisite_slugs": ["linear-regression", "information-theory-entropy-kl-divergence"],
        "related_slugs": ["classification-metrics-precision-recall-auc", "naive-bayes-lda-and-knn", "decision-trees"],
        "practical_applications": [
            "Click-through rate (pCTR) ad auctions where well-calibrated probabilities multiply directly with bid values",
            "Medical triage & credit default risk baselines needing auditable log-odds feature attribution",
        ],
        "common_mistakes": [
            "Fitting linear regression MSE on 0/1 labels—producing probabilities outside [0, 1] and broken calibration",
            "Forgetting regularization when data is linearly separable—causing weights w -> infinity cleanly",
        ],
        "learn": [
            ["Explain why linear regression fails directly on 0/1 binary classification", 1],
            ["Compute sigmoid(z) = 1 / (1 + e^-z) to map scores cleanly to (0, 1)", 2],
            ["Interpret weights as shifts in log-odds and multiplicative odds ratios", 5],
            ["Derive binary cross-entropy (log loss) and why MSE becomes non-convex with sigmoid", 6],
            ["Train weights with gradient descent (w <- w - lr * X^T (y_hat - y) / N)", 7],
            ["Diagnose non-linear boundaries and separable weight blow-up without L2", 8],
        ],
        "steps": [
            {
                "name": "Problem",
                "tag": "PROBLEM",
                "title": "Will the student pass the exam given study hours?",
                "body": [
                    "We observe study hours <code>x</code> and binary outcome <code>y in {0, 1}</code> (0 = fail, 1 = pass).",
                    "Rather than predicting raw classes blindly, we want well-calibrated pass probabilities <code>P(y=1 | x)</code>."
                ],
                "key": "Classification predicts discrete categories or calibrated class probabilities.",
                "stats": {},
            },
            {
                "name": "Why not OLS?",
                "tag": "PITFALL",
                "title": "Why fitting a straight line directly to 0/1 breaks down",
                "body": [
                    "An unbounded straight line happily predicts <code>y_hat = -0.3</code> or <code>+1.4</code> outside <code>[0, 1]</code>, and shifting one extreme studying outlier tilts the decision boundary absurdly."
                ],
                "key": "Probabilities must live strictly inside (0, 1) with an S-shaped saturation curve.",
                "stats": {},
            },
            {
                "name": "Sigmoid",
                "tag": "MATH",
                "title": "Squash any real score into (0, 1) via the sigmoid function",
                "body": [
                    "Apply <code>sigma(z) = 1 / (1 + exp(-z))</code> where linear logit score <code>z = w · x + b</code>.",
                    "At <code>z = 0</code>, probability equals <code>0.5</code>; as <code>z -> +inf</code>, probability approaches <code>1.0</code> smoothly."
                ],
                "key": "Linear logit z lives in (-inf, +inf); sigmoid maps z monotonically to (0, 1).",
                "stats": {"sig": "1/(1+e^-z)"},
            },
            {
                "name": "Predict flow",
                "tag": "MATH",
                "title": "Compute linear score z, then convert to probability",
                "body": [
                    "With <code>w = 1.5, b = -6.0</code>, a student studying <code>5 hours</code> gets logit <code>z = 1.5*5 - 6 = +1.5</code>.",
                    "Evaluating <code>1 / (1 + e^-1.5) ≈ 0.818</code> gives an <code>81.8%</code> predicted probability of passing."
                ],
                "key": "Logit z = 0 marks the exact 50/50 decision hyperplane where w·x + b = 0.",
                "stats": {},
            },
            {
                "name": "Thresholds",
                "tag": "SYSTEM",
                "title": "Turn continuous probabilities into concrete binary decisions",
                "body": [
                    "Default rule predicts class <code>1</code> if <code>p &gt;= 0.5</code>, yet fraud detection might trigger review at <code>p &gt;= 0.15</code> while automated spam deletion demands <code>p &gt;= 0.90</code>."
                ],
                "key": "Separate probability modeling from threshold choice based on asymmetric business costs.",
                "stats": {"thresh": "0.50 default"},
            },
            {
                "name": "Log-odds weights",
                "tag": "MATH",
                "title": "What a logistic weight w_j actually means (odds ratios)",
                "body": [
                    "Because <code>log(p / (1 - p)) = w · x + b</code>, adding <code>1</code> study hour increases <code>log-odds</code> by <code>w = +1.5</code>, which multiplies the odds <code>p/(1-p)</code> by <code>exp(1.5) ≈ 4.48x</code>!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "A calibrated logistic model predicts log-odds = w1*x1 + b with w1 = +0.693. Increasing x1 by 1 unit (holding b fixed) transforms the odds p/(1-p) by:",
                    "options": [
                        "Doubling the odds (x exp(0.693) = 2.0x)",
                        "Adding +69.3% directly to raw probability p regardless of starting point",
                        "Cutting probability strictly in half",
                        "No change unless threshold shifts"
                    ],
                    "correct_index": 0,
                    "hint": "Recall ln(2) ≈ 0.693 and log(p/(1-p)) = z.",
                    "explanation": "A +0.693 additive shift in log-odds equals multiplying odds p/(1-p) by e^0.693 = 2.0."
                },
                "key": "Weights shift log-odds additively and multiply odds ratios by exp(w_j)—probability shifts themselves depend on starting baseline.",
                "stats": {"odds": "exp(w)"},
            },
            {
                "name": "Log Loss",
                "tag": "MATH",
                "title": "Confident wrong predictions deserve an exponential penalty",
                "body": [
                    "Pairing MSE with sigmoid creates a non-convex wavy surface with flat plateaus. Instead, use Binary Cross-Entropy (Log Loss): <code>-[y*log(p) + (1-y)*log(1-p)]</code>.",
                    "Log loss is strictly convex in <code>(w, b)</code> and climbs steeply toward infinity as confident errors near 1.0 vs true 0."
                ],
                "key": "Binary Cross-Entropy keeps logistic training convex and properly calibrated.",
                "stats": {"loss": "Convex BCE"},
            },
            {
                "name": "Gradient update",
                "tag": "CODE",
                "title": "Clean gradients learn the best weights fast",
                "body": [
                    "Miraculously, the chain-rule gradient of <code>sigmoid + BCE</code> simplifies identically to OLS's residual structure: <code>grad_w = (1/N) * X^T (p_hat - y)</code>!"
                ],
                "code": {
                    "language": "python",
                    "title": "logistic_regression_gd.py",
                    "snippet": "import numpy as np\n\ndef fit_logreg(X, y, lr=0.1, l2=1e-2, steps=400):\n    w, b = np.zeros(X.shape[1]), 0.0\n    for _ in range(steps):\n        z = np.clip(X @ w + b, -30, 30)\n        p = 1.0 / (1.0 + np.exp(-z))\n        err = p - y\n        w -= lr * ((X.T @ err) / len(y) + l2 * w)\n        b -= lr * err.mean()\n    return w, b"
                },
                "key": "Adding L2 shrinkage prevents weights from diverging to infinity on linearly separable data.",
                "stats": {},
            },
            {
                "name": "Limitations",
                "tag": "PITFALL",
                "title": "When pure linear logistic regression struggles",
                "body": [
                    "Because <code>w · x + b = 0</code> draws a flat hyperplane, XOR-like rings or interaction effects fail unless you engineer polynomial crosses or switch to trees/MLPs.",
                    "Always retain L2 regularization—ironically, clean linearly separable classes push unregularized weights to infinity!"
                ],
                "interview": "Explain why unregularized logistic regression diverges on separable data and compare L2 vs polynomial interactions.",
                "key": "Logistic regression yields a linear log-odds boundary; use interaction features, kernels, or GBDTs for curved shapes.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "From raw features to calibrated probabilities",
                "body": [
                    "Linear score z -> sigmoid probability -> convex BCE loss -> calibrated threshold decisions.",
                    "Next in `L015`, see why accuracy misleads on imbalanced datasets and how precision/recall/ROC-AUC evaluate classifiers cleanly."
                ],
                "key": "Pair calibrated probabilities with task-tuned thresholds rather than hardcoding 0.50 everywhere.",
                "stats": {},
            },
        ],
    },
    "classification-metrics-precision-recall-auc": {
        "summary": "Evaluate imbalanced classifiers accurately using confusion matrices, precision, recall, F1, threshold tradeoffs, ROC-AUC, and PR-AUC.",
        "family": "prob",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["prec", "Precision"], ["rec", "Recall"], ["f1", "F1 Score"], ["auc", "ROC / PR-AUC"]],
        "prerequisite_slugs": ["logistic-regression"],
        "related_slugs": ["naive-bayes-lda-and-knn", "decision-trees", "design-fraud-detection"],
        "practical_applications": [
            "Fraud and malware detection where 99.8% accuracy is trivial by predicting all benign",
            "Medical screening & search triage tuning cutoff thresholds independently after training",
        ],
        "common_mistakes": [
            "Reporting 99.5% accuracy on a 0.5% minority fraud set where recall is 0%",
            "Relying solely on ROC-AUC under severe 1000:1 class imbalance instead of inspecting Precision-Recall AUC (PR-AUC)",
        ],
        "learn": [
            ["Explain why raw accuracy fails drastically under class imbalance", 1],
            ["Read all 4 cells of a confusion matrix (TP, FP, FN, TN)", 2],
            ["Contrast Precision (alert trust) against Recall (threat coverage)", 3],
            ["Compute harmonic F1 score and explain why it rejects trivial extremes", 4],
            ["Trace Precision-Recall vs ROC curves as classification thresholds sweep", 6],
            ["Choose between ROC-AUC and PR-AUC for imbalanced production tasks", 8],
        ],
        "steps": [
            {
                "name": "Accuracy trap",
                "tag": "PROBLEM",
                "title": "How a 99% accurate fraud model catches zero fraud",
                "body": [
                    "If only <code>10 / 1,000</code> transactions are fraudulent, a dummy rule predicting <code>\"always legitimate\"</code> scores <code>99.0% accuracy</code> while missing 100% of thieves!"
                ],
                "key": "Raw accuracy breaks whenever positive and negative classes are imbalanced or carry unequal error costs.",
                "stats": {},
            },
            {
                "name": "Confusion matrix",
                "tag": "CONCEPT",
                "title": "Four distinct outcomes inside every confusion matrix",
                "body": [
                    "Compare predicted label vs truth: <code>TP</code> (caught spam), <code>FP</code> (blocked clean receipt—false alarm), <code>FN</code> (missed spam in inbox), <code>TN</code> (clean email passed cleanly)."
                ],
                "key": "Every binary metric combines fractions from these exact four integer counts.",
                "stats": {},
            },
            {
                "name": "Precision",
                "tag": "MATH",
                "title": "Precision = TP / (TP + FP): can we trust positive alerts?",
                "body": [
                    "Among everything flagged positive, precision asks: what fraction actually belongs?",
                    "If a spam filter quarantines 100 emails and 90 are spam, <code>Precision = 90 / 100 = 90%</code>. Crucial whenever false positives anger users (blocking legitimate credit cards)."
                ],
                "key": "Precision measures alert purity: high precision minimizes false alarms.",
                "stats": {"prec": "TP / (TP+FP)"},
            },
            {
                "name": "Recall",
                "tag": "MATH",
                "title": "Recall = TP / (TP + FN): how much real risk did we catch?",
                "body": [
                    "Out of all genuine positive cases, recall asks: how many did we rescue?",
                    "If 120 real spams arrived and 90 got caught (<code>30</code> leaked as FN), <code>Recall = 90 / 120 = 75%</code>. Critical in cancer screening where missed positives cost lives."
                ],
                "key": "Recall measures sensitivity / coverage: high recall minimizes missed detections.",
                "stats": {"rec": "TP / (TP+FN)"},
            },
            {
                "name": "F1 & F-beta",
                "tag": "MATH",
                "title": "Balance both with harmonic mean F1 score",
                "body": [
                    "A simple arithmetic average lets <code>Precision=1.0, Recall=0.02</code> look okay (0.51). Harmonic mean <code>F1 = 2 * P * R / (P + R)</code> collapses near the smaller score (~0.04) unless BOTH P and R are strong!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "A rare-cancer detector flags only 1 unambiguous case correctly (TP=1, FP=0) while missing 99 positive patients (FN=99). What are Precision, Recall, and approximate F1?",
                    "options": [
                        "Precision = 100%, Recall = 1%, F1 ≈ 2.0%",
                        "Precision = 1%, Recall = 100%, F1 ≈ 50.5%",
                        "Precision = 99%, Recall = 99%, F1 = 99%",
                        "Precision = 50%, Recall = 50%, F1 = 50%"
                    ],
                    "correct_index": 0,
                    "hint": "F1 = 2*P*R / (P+R) behaves closely to the weaker metric.",
                    "explanation": "F1 collapses down to 2*1*0.01 / 1.01 ≈ 0.0198, preventing cherry-picking Precision=100% from masking catastrophic Recall."
                },
                "key": "Use F1 for symmetric Precision/Recall balance, or F_beta to weight Recall beta times higher.",
                "stats": {"f1": "2PR/(P+R)"},
            },
            {
                "name": "Thresholding",
                "tag": "CONCEPT",
                "title": "Models emit continuous scores before threshold decisions",
                "body": [
                    "Before applying <code>0.5</code>, a classifier scores emails from <code>0.01</code> to <code>0.99</code>. Ranking quality across scores exists completely separately from picking one threshold."
                ],
                "key": "Score ranking quality determines achievable curves; business cost picks the operating threshold.",
                "stats": {},
            },
            {
                "name": "Sweep curve",
                "tag": "SYSTEM",
                "title": "Lower threshold -> Recall climbs, Precision typically drops",
                "body": [
                    "Dropping threshold from <code>0.8 -> 0.3</code> flags borderline items—catching more true positives (Recall up) while letting more false alarms slip in (Precision down)."
                ],
                "key": "Adjusting thresholds trades Precision against Recall without retraining a single weight.",
                "stats": {},
            },
            {
                "name": "ROC Curve",
                "tag": "MATH",
                "title": "Turn every threshold into a point on the ROC curve",
                "body": [
                    "Plot True Positive Rate (<code>Recall</code>) vs False Positive Rate (<code>FP / (FP + TN)</code>) across all thresholds from <code>1.0 -> 0.0</code>.",
                    "Diagonal equals random coin-flip ranking; hugging the upper-left corner approaches perfect separation."
                ],
                "code": {
                    "language": "python",
                    "title": "classification_curves.py",
                    "snippet": "from sklearn.metrics import roc_auc_score, average_precision_score, precision_recall_fscore_support\n\ndef report_cls(y_true, y_prob, thresh=0.5):\n    p, r, f1, _ = precision_recall_fscore_support(y_true, y_prob >= thresh, average=\"binary\", zero_division=0)\n    return {\"prec\": round(p, 3), \"rec\": round(r, 3), \"f1\": round(f1, 3), \"roc_auc\": round(roc_auc_score(y_true, y_prob), 4), \"pr_auc\": round(average_precision_score(y_true, y_prob), 4)}"
                },
                "key": "Every point on ROC or PR corresponds to one distinct operating threshold.",
                "stats": {},
            },
            {
                "name": "AUC",
                "tag": "MATH",
                "title": "ROC-AUC measures ranking order probability—but watch skew!",
                "body": [
                    "<code>ROC-AUC = 0.92</code> means a random positive ranks higher than a random negative 92% of the time.",
                    "Warning: with 1,000,000 negatives and 1,000 positives, adding 10,000 FP only nudges FPR by 1%, masking terrible Precision. On rare positive tasks, check <code>PR-AUC</code>!"
                ],
                "interview": "Explain the probabilistic ranking interpretation of ROC-AUC and why PR-AUC replaces it under extreme skew.",
                "key": "ROC-AUC ignores class base rates; PR-AUC focuses squarely on minority precision.",
                "stats": {"auc": "PR-AUC for skew"},
            },
            {
                "name": "Metric choice",
                "tag": "RECAP",
                "title": "Match metrics strictly to problem asymmetry",
                "body": [
                    "Balanced classes + ranking -> ROC-AUC. Rare events (fraud, disease, CTR) -> PR-AUC + F_beta + calibrated Log Loss. Strict false-positive budget -> Recall@Precision>=95%."
                ],
                "key": "Pick evaluation metrics from downstream user harm, never from default template convenience.",
                "stats": {},
            },
        ],
    },
    "naive-bayes-lda-and-knn": {
        "summary": "Compare three classic non-logistic classifiers—generative conditional-independence Naive Bayes, covariance-pooled LDA projections, and non-parametric KNN.",
        "family": "prob",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["nb", "Naive Bayes"], ["smooth", "Laplace +alpha"], ["lda", "LDA Axis"], ["knn", "KNN K"]],
        "prerequisite_slugs": ["bayesian-inference", "classification-metrics-precision-recall-auc"],
        "related_slugs": ["logistic-regression", "decision-trees", "svm-and-kernels"],
        "practical_applications": [
            "Ultra-fast multinomial text categorization and baseline spam detection with Naive Bayes",
            "Approximate vector search similarity voting (KNN / RAG classification baselines)",
        ],
        "common_mistakes": [
            "Multiplying raw word probabilities without Laplace (+1) smoothing so a single unseen word zeroes out the entire score",
            "Running unscaled KNN in high dimensions (>50 features) where distance concentration renders all neighbors equidistant",
        ],
        "learn": [
            ["Contrast generative models P(x|y)P(y) vs discriminative models P(y|x)", 1],
            ["Apply Naive Bayes conditional independence to score word lists", 2],
            ["Compute log-probabilities with Laplace add-alpha smoothing safely", 4],
            ["Explain LDA shared-covariance Gaussian boundaries & Fisher projection", 6],
            ["Classify via KNN majority vote and tune hyperparameter K cleanly", 7],
            ["Select between NB, LDA, and KNN based on dimensionality and sample size", 9],
        ],
        "steps": [
            {
                "name": "Three approaches",
                "tag": "CONCEPT",
                "title": "Three distinct philosophies to classify the same email",
                "body": [
                    "Generative (<code>Naive Bayes</code>) learns how each class writes words; linear projection (<code>LDA</code>) models Gaussian class ellipsoids; non-parametric (<code>KNN</code>) skips training weights completely and looks up similar historical neighbors."
                ],
                "key": "Different structural assumptions yield sharply different data efficiency and boundary shapes.",
                "stats": {},
            },
            {
                "name": "Generative Bayes",
                "tag": "MATH",
                "title": "Ask which class best explains the observed email via Bayes",
                "body": [
                    "Instead of fitting <code>P(y|x)</code> directly, generative learners model class prior <code>P(y)</code> and class likelihood <code>P(x|y)</code>, classifying by whichever maximizes <code>P(y) * P(x | y)</code>."
                ],
                "key": "Generative models train faster on tiny datasets by assuming parametric distribution shapes for inputs.",
                "stats": {},
            },
            {
                "name": "Independence",
                "tag": "CONCEPT",
                "title": "The 'Naive' assumption: words given class are independent",
                "body": [
                    "Modeling joint frequencies across a 20,000-word vocabulary would need exponentially many rows. Naive Bayes assumes <code>P(w1, w2, ... | Spam) = prod_j P(w_j | Spam)</code>.",
                    "Despite ignoring grammar correlation, the ranking of posterior scores often stays remarkably accurate!"
                ],
                "key": "Strong conditional independence trades calibrated probability perfection for fast O(N*d) single-pass counting.",
                "stats": {"nb": "O(N*d) count"},
            },
            {
                "name": "By hand",
                "tag": "MATH",
                "title": "Compute Naive Bayes scores in log-space",
                "body": [
                    "Sum logs to avoid floating-point underflow: <code>log P(Spam) + sum log P(word_i | Spam)</code> vs <code>log P(Ham) + ...</code>, winning whichever log-score is higher."
                ],
                "key": "Always accumulate log-probabilities cleanly before exponentiating.",
                "stats": {},
            },
            {
                "name": "Laplace smooth",
                "tag": "PITFALL",
                "title": "Why one unseen word destroys Naive Bayes without Laplace smoothing",
                "body": [
                    "If test message contains <code>\"cryptovault\"</code> seen zero times in Ham, <code>P(\"cryptovault\" | Ham) = 0</code> wipes the entire product to <code>0</code>!",
                    "Add pseudocount <code>alpha = 1</code> to every vocabulary numerator: <code>(count(w, c) + alpha) / (total_words_c + alpha * |V|)</code>."
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does Multinomial Naive Bayes add Laplace smoothing (alpha = 1) to word likelihood estimates?",
                    "options": [
                        "To stop a single previously unseen vocabulary word from multiplying the entire class likelihood to exact zero",
                        "To make weights sparse like L1 Lasso",
                        "To invert the covariance matrix Sigma",
                        "To allow predicting negative probabilities"
                    ],
                    "correct_index": 0,
                    "hint": "Recall P(x|y) = product_j P(w_j | y).",
                    "explanation": "Multiplying by zero kills all other signals; Laplace smoothing guarantees non-zero probability floor for rare/unseen tokens."
                },
                "key": "Add-alpha smoothing prevents brittle zero-probability lockouts on unseen words.",
                "stats": {"smooth": "alpha = 1"},
            },
            {
                "name": "LDA shapes",
                "tag": "MATH",
                "title": "LDA separates classes via shared-covariance Gaussian ellipses",
                "body": [
                    "Linear Discriminant Analysis (<code>LDA</code>) fits one Gaussian ellipse per class sharing a single pooled covariance matrix <code>Sigma</code>.",
                    "Equality of shared covariance cancels quadratic <code>x^T Sigma^(-1) x</code> terms cleanly, leaving a straight linear decision hyperplane!"
                ],
                "key": "Equal class covariance -> Linear Discriminant Analysis (linear boundary); distinct class covariances -> QDA (quadratic boundary).",
                "stats": {"lda": "Shared Sigma"},
            },
            {
                "name": "Fisher axis",
                "tag": "CONCEPT",
                "title": "Project features along maximum class-separation Fisher axis",
                "body": [
                    "Beyond classification, LDA finds supervised projection axes maximizing <code>between-class mean gap / within-class spread</code>—reducing dimensionality specifically for class separability."
                ],
                "key": "Unlike unsupervised PCA (max total variance), LDA projections explicitly maximize label separation.",
                "stats": {},
            },
            {
                "name": "KNN voting",
                "tag": "CONCEPT",
                "title": "KNN lets the K nearest scaled training examples vote",
                "body": [
                    "K-Nearest Neighbors stores the training matrix, scales features, and classifies query <code>x</code> by majority label among its <code>K</code> closest Euclidean points (zero parametric training step!)."
                ],
                "code": {
                    "language": "python",
                    "title": "naive_bayes_and_knn.py",
                    "snippet": "from sklearn.pipeline import make_pipeline\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.neighbors import KNeighborsClassifier\n\n# KNN MUST wrap StandardScaler inside the CV pipeline!\nknn_pipe = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=7, weights=\"distance\"))"
                },
                "key": "KNN is non-parametric and handles curved local boundaries effortlessly when low-dimensional and scaled.",
                "stats": {},
            },
            {
                "name": "Choosing K",
                "tag": "PITFALL",
                "title": "Tiny K overfits islands; huge K washes out boundaries",
                "body": [
                    "<code>K = 1</code> memorizes every noisy outlier island (0 train error, jagged boundary). Huge <code>K</code> approaches predicting global majority frequency.",
                    "Curse of dimensionality: above ~50 features, volume grows exponentially and nearest vs farthest neighbors become nearly equidistant."
                ],
                "key": "Tune odd K via cross-validation and avoid raw Euclidean KNN in high-dimensional noisy tables.",
                "stats": {"knn": "K=5..15 CV"},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Picking among Naive Bayes, LDA, and KNN",
                "body": [
                    "High-dim sparse text -> Naive Bayes. Well-behaved numeric clusters -> LDA. Low-dim curved islands with cheap query budget -> scaled KNN.",
                    "Next in `L017`, explore axis-aligned conditional splitting with Decision Trees."
                ],
                "key": "Match classifier inductive bias cleanly to sparsity, scale, and inference latency limits.",
                "stats": {},
            },
        ],
    },
    "decision-trees": {
        "summary": "Build CART decision trees with greedy Gini impurity and entropy splits, trace root-to-leaf inference, and control variance with depth and pruning.",
        "family": "tree",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["split", "Best Split"], ["gini", "Gini / Entropy"], ["depth", "Max Depth"], ["leaf", "Min Leaf"]],
        "prerequisite_slugs": ["information-theory-entropy-kl-divergence"],
        "related_slugs": ["random-forest-and-xgboost", "logistic-regression", "svm-and-kernels"],
        "practical_applications": [
            "Auditable rule-based credit underwriting and triage trees",
            "Building-block base learners inside Random Forests and Gradient Boosted Trees (XGBoost/LightGBM)",
        ],
        "common_mistakes": [
            "Allowing unpruned trees to grow until every leaf has 1 sample (100% training accuracy, terrible generalization)",
            "Expecting single axis-aligned trees to extrapolate linear trends outside training bounds (leaf outputs plateau flat)",
        ],
        "learn": [
            ["Explain decision trees as nested greedy axis-aligned threshold questions", 1],
            ["Measure group purity using Gini impurity and Shannon entropy", 2],
            ["Compute Information Gain across candidate feature thresholds", 3],
            ["Follow a path from root split to regression mean or classification majority leaf", 5],
            ["Identify deep-tree memorization variance on noisy tabular data", 7],
            ["Control overfitting via max_depth, min_samples_leaf, and cost-complexity pruning", 8],
        ],
        "steps": [
            {
                "name": "Problem",
                "tag": "PROBLEM",
                "title": "Should this loan application be approved?",
                "body": [
                    "Banks weigh threshold rules naturally: <code>credit_score &gt;= 680</code>, <code>debt_to_income &lt; 0.35</code>, <code>income &gt;= $55k</code>.",
                    "A CART decision tree learns the sharpest sequence of yes/no splits directly from labeled loan outcomes—without assuming straight lines or feature scaling!"
                ],
                "key": "Trees handle mixed numeric features, non-linear thresholds, and monotone transforms effortlessly without StandardScaler.",
                "stats": {},
            },
            {
                "name": "First split",
                "tag": "CONCEPT",
                "title": "Partition applicants greedily using one binary question",
                "body": [
                    "Evaluate every column and threshold candidate <code>feature &lt;= t</code>, splitting samples into Left and Right child buckets that isolate approvals from defaults cleanly."
                ],
                "key": "Greedy top-down CART search evaluates all splits locally at each node.",
                "stats": {"split": "score <= 680"},
            },
            {
                "name": "Impurity",
                "tag": "MATH",
                "title": "How mixed is each bucket? Gini impurity vs Entropy",
                "body": [
                    "Suppose a node contains proportion <code>p</code> positives and <code>(1-p)</code> negatives. <code>Gini = 2*p*(1-p)</code> peaks at <code>0.50</code> when mixed 50/50 and drops to <code>0.0</code> when 100% pure.",
                    "Shannon entropy behaves almost identically while costing a logarithm per split."
                ],
                "key": "Both Gini and Entropy score 0 for completely pure buckets and peak at balanced mixtures.",
                "stats": {"gini": "2p(1-p)"},
            },
            {
                "name": "Gain",
                "tag": "MATH",
                "title": "Choose the split removing the most weighted impurity",
                "body": [
                    "Score candidate split by weighted child drop: <code>Gain = Gini(parent) - (n_L/N * Gini(L) + n_R/N * Gini(R))</code>.",
                    "Notice why weighting by <code>n_L/N</code> prevents isolating 1 outlier row just to look artificially pure."
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Parent bucket has 50 pass / 50 fail (Gini = 0.50). Candidate split produces Left: 40 pass / 10 fail (Gini=0.32) and Right: 10 pass / 40 fail (Gini=0.32). What is the weighted Gini impurity reduction (Gain)?",
                    "options": ["0.18", "0.50", "0.32", "0.00"],
                    "correct_index": 0,
                    "hint": "Gain = Parent_Gini - (0.5 * 0.32 + 0.5 * 0.32).",
                    "explanation": "Weighted child Gini = 0.5*0.32 + 0.5*0.32 = 0.32; Gain = 0.50 - 0.32 = 0.18."
                },
                "key": "CART picks whichever (feature, threshold) yields maximal weighted Gini reduction.",
                "stats": {},
            },
            {
                "name": "Recurse",
                "tag": "SYSTEM",
                "title": "Recurse cleanly on Left and Right child groups",
                "body": [
                    "Repeat splitting recursively on child buckets using remaining variance—carving feature space into nested hyper-rectangles.",
                    "For regression trees, replace Gini impurity with Mean Squared Error reduction across splits."
                ],
                "key": "Axis-aligned splits partition space cleanly into rectangular regions.",
                "stats": {},
            },
            {
                "name": "Leaves",
                "tag": "CONCEPT",
                "title": "Leaf regions emit empirical probabilities or averages",
                "body": [
                    "Once splitting halts, a leaf containing <code>18 defaults</code> and <code>2 paid</code> records predicts <code>90% default probability</code> (or leaf average target in regression)."
                ],
                "key": "Regression trees emit piecewise-constant step plateaus—flat outside training bounds.",
                "stats": {},
            },
            {
                "name": "Inference",
                "tag": "SYSTEM",
                "title": "Walk one applicant root-to-leaf in O(depth)",
                "body": [
                    "Serving a new applicant requires merely comparing <code>depth</code> scalar thresholds—running in nanoseconds with crisp auditability."
                ],
                "code": {
                    "language": "python",
                    "title": "decision_tree_gini.py",
                    "snippet": "from sklearn.tree import DecisionTreeClassifier\n\nclf = DecisionTreeClassifier(criterion=\"gini\", max_depth=4, min_samples_leaf=20, random_state=42)\nclf.fit(X_train, y_train)\nprobs = clf.predict_proba(X_val)[:, 1]"
                },
                "key": "Inference evaluates strictly O(depth) branch checks cleanly.",
                "stats": {},
            },
            {
                "name": "Overfit",
                "tag": "PITFALL",
                "title": "When unrestricted trees memorize noisy outliers",
                "body": [
                    "Without stopping rules, a deep tree grows until every single training point sits in its own 1-sample leaf: zero training error, terrible high-variance test splits!",
                    "Furthermore, dropping 5% of rows can flip the root split entirely—creating high instability."
                ],
                "key": "Single deep trees suffer sharp variance—and struggle along 45-degree diagonal boundaries.",
                "stats": {},
            },
            {
                "name": "Pruning",
                "tag": "SYSTEM",
                "title": "Stop early or prune weak subtrees via ccp_alpha",
                "body": [
                    "Pre-pruning caps growth with <code>max_depth</code> (e.g. 3–6), <code>min_samples_leaf</code> (e.g. 15–50), and <code>min_impurity_decrease</code>.",
                    "Post-pruning (cost-complexity <code>ccp_alpha</code>) grows deep and collapses leaves whose test improvement fails penalty threshold."
                ],
                "interview": "Explain why trees don't extrapolate smoothly outside min/max training ranges and why single-tree instability motivates forests.",
                "key": "Pre-pruning + cost-complexity pruning restrain variance; ensembling turns weak trees into state-of-the-art predictors.",
                "stats": {"depth": "max 4..6", "leaf": ">= 20"},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "From interpretable rules to ensemble power",
                "body": [
                    "Greedy purity splits -> leaf probabilities -> instability variance -> ready for Random Forests and XGBoost (`L018`)."
                ],
                "key": "Trees handle interactions and non-linearities natively—and shine brightest when combined in ensembles.",
                "stats": {},
            },
        ],
    },
    "random-forest-and-xgboost": {
        "summary": "Eliminate single-tree variance via Random Forest bagging & feature subsampling, then conquer bias cleanly with Gradient Boosted Trees (XGBoost).",
        "family": "tree",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["trees", "Ensemble"], ["sub", "Col Sample"], ["lr", "Shrinkage lr"], ["mode", "Strategy"]],
        "prerequisite_slugs": ["decision-trees"],
        "related_slugs": ["logistic-regression", "svm-and-kernels", "classification-metrics-precision-recall-auc"],
        "practical_applications": [
            "Structured tabular competitions and industrial pricing, fraud, churn, and ranking engines",
            "Out-of-bag tabular feature importance screening via permutation importance",
        ],
        "common_mistakes": [
            "Growing 1,000 deep XGBoost trees without early_stopping_rounds or shrinkage lr—causing overfitting on noisy targets",
            "Confusing parallel independent bagging (Random Forest reduces variance) with sequential residual boosting (XGBoost reduces bias)",
        ],
        "learn": [
            ["Explain why single trees are fragile and high-variance", 1],
            ["Apply bootstrap row sampling (bagging) to train diverse parallel trees", 2],
            ["Explain why Random Forests randomly subset features at every split to decorrelate trees", 4],
            ["Use free Out-of-Bag (OOB) predictions as built-in validation", 5],
            ["Contrast bagging with sequential residual error fitting in Gradient Boosting", 6],
            ["Explain second-order gradients, shrinkage, and histogram binning inside XGBoost", 8],
        ],
        "steps": [
            {
                "name": "Problem",
                "tag": "PROBLEM",
                "title": "One deep tree learns noise; small data tweaks flip its structure",
                "body": [
                    "A single deep CART tree exhibits huge variance: resampling 10% of training data often alters the root split and reshapes downstream branches completely."
                ],
                "key": "How do we tame noisy tree variance without giving up non-linear power?",
                "stats": {},
            },
            {
                "name": "Bootstrap",
                "tag": "CONCEPT",
                "title": "Bootstrap resampling creates distinct perturbed datasets",
                "body": [
                    "Draw <code>N</code> rows with replacement from <code>N</code> training rows (~63.2% unique rows kept, ~36.8% left out per bootstrap draw).",
                    "Each tree sees slightly varied noisy outliers while preserving overall signal."
                ],
                "key": "Sampling with replacement creates naturally diverse training subsets.",
                "stats": {},
            },
            {
                "name": "Bagging",
                "tag": "SYSTEM",
                "title": "Train dozens of independent deep trees in parallel",
                "body": [
                    "Train <code>B = 100</code> unpruned trees completely independently on separate CPU cores—no sequential waiting needed!"
                ],
                "key": "Parallel independent trees retain low bias while setting up variance cancellation.",
                "stats": {"trees": "100 parallel"},
            },
            {
                "name": "Averaging",
                "tag": "MATH",
                "title": "Averaging independent estimators shrinks variance nicely",
                "body": [
                    "If predictors have variance <code>sigma^2</code> and pairwise correlation <code>rho</code>, average variance equals <code>rho * sigma^2 + (1 - rho)/B * sigma^2</code>.",
                    "More trees drive the second term near zero—leaving correlation <code>rho</code> as the limiting ceiling!"
                ],
                "key": "Averaging uncorrelated noisy errors cancels fluctuations cleanly, bounded strictly by tree-to-tree correlation rho.",
                "stats": {},
            },
            {
                "name": "Feature sub",
                "tag": "MATH",
                "title": "Subset features per split so strong predictors don't dominate every tree",
                "body": [
                    "If one feature is overwhelmingly strong (e.g., <code>income</code>), all 100 bagged trees still pick it at root—keeping correlation <code>rho</code> high.",
                    "<code>Random Forest</code> allows only a random <code>sqrt(d)</code> subset of features at every split—decorrelating trees dramatically!"
                ],
                "key": "max_features = sqrt(d) (classification) or d/3 (regression) breaks single-feature tyranny across trees.",
                "stats": {"sub": "sqrt(d) cols"},
            },
            {
                "name": "OOB score",
                "tag": "SYSTEM",
                "title": "Validate free using Out-Of-Bag (~36.8%) skipped samples",
                "body": [
                    "For every training row <code>i</code>, average predictions strictly across the ~37 trees that NEVER saw row <code>i</code> during bootstrap draw—yielding leak-free <code>oob_score_</code> without needing extra holdout data."
                ],
                "key": "Out-of-bag error estimates generalization across trees automatically at zero split cost.",
                "stats": {},
            },
            {
                "name": "Boosting idea",
                "tag": "CONCEPT",
                "title": "Boosting builds shallow weak trees sequentially to fix mistakes",
                "body": [
                    "Unlike independent parallel forests, <code>Gradient Boosting</code> starts from a constant baseline prediction, then trains Tree 1 on residual errors <code>(y - y_hat)</code>, updates predictions cautiously by learning rate <code>eta</code>, and aims Tree 2 at the remaining errors!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Comparing Random Forest vs Gradient Boosted Trees (XGBoost), which statement accurately describes their primary error-reduction mechanisms?",
                    "options": [
                        "Random Forest averages parallel deep trees to cut variance; XGBoost chains sequential shallow trees on residuals to cut bias",
                        "Random Forest trains shallow depth-2 trees sequentially; XGBoost trains deep trees independently in parallel",
                        "Random Forest cannot handle missing features while XGBoost drops all numeric columns",
                        "Neither can run regression"
                    ],
                    "correct_index": 0,
                    "hint": "Recall Bagging = variance reduction of deep low-bias trees; Boosting = bias reduction of weak shallow trees.",
                    "explanation": "Bagging cuts variance across deep decorrelated trees; sequential gradient boosting iteratively drives down remaining residual bias."
                },
                "key": "Bagging targets variance (deep parallel trees); boosting targets bias (shallow sequential trees).",
                "stats": {"mode": "RF vs GBDT"},
            },
            {
                "name": "Gradient step",
                "tag": "MATH",
                "title": "Fit negative loss gradients (functional gradient descent)",
                "body": [
                    "For MSE loss, negative gradient equals literal residual <code>y - F_{m-1}(x)</code>. For log-loss or Huber, fitting trees directly to negative pseudo-residuals extends boosting cleanly to any smooth differentiable loss!"
                ],
                "key": "Gradient boosting performs gradient descent in function space rather than Euclidean weight space.",
                "stats": {"lr": "eta = 0.05"},
            },
            {
                "name": "XGBoost tricks",
                "tag": "CODE",
                "title": "Why XGBoost & LightGBM dominate tabular ML",
                "body": [
                    "XGBoost speeds up and regularizes boosting using: (1) second-order Taylor Hessians for optimal leaf weights, (2) L2 leaf penalties <code>lambda * sum(w_j^2)</code> + split gamma thresholds, (3) learned default branches for missing values, and (4) histogram quantile binning."
                ],
                "code": {
                    "language": "python",
                    "title": "gbdt_early_stopping.py",
                    "snippet": "from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier\n\nrf = RandomForestClassifier(n_estimators=200, max_features=\"sqrt\", oob_score=True, n_jobs=-1)\ngbdt = HistGradientBoostingClassifier(max_iter=500, learning_rate=0.05, max_leaf_nodes=31, l2_regularization=1.0, early_stopping=True)"
                },
                "key": "Use early stopping on validation loss + small learning rate (0.03–0.1) + shallow trees (depth 4–8).",
                "stats": {},
            },
            {
                "name": "When which?",
                "tag": "RECAP",
                "title": "Random Forest vs. XGBoost/LightGBM in practice",
                "body": [
                    "Need zero-tuning robust baseline or noisy tiny dataset -> Random Forest. Need peak tabular accuracy on tens of thousands to millions of rows -> XGBoost / LightGBM / CatBoost with early stopping."
                ],
                "interview": "Always mention early stopping + colsample_bytree + subsample + L2 lambda when tuning XGBoost overfitting.",
                "key": "Both belong in every ML engineer's first-line tabular toolkit before attempting heavy deep nets.",
                "stats": {},
            },
        ],
    },
    "svm-and-kernels": {
        "summary": "Separate classes with maximum-margin hyperplanes, support vectors, soft-margin C slack, hinge loss, and implicit infinite-dimensional RBF kernels.",
        "family": "scatter",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["marg", "Margin 2/||w||"], ["sv", "Support Vecs"], ["c", "Penalty C"], ["kern", "Kernel Trick"]],
        "prerequisite_slugs": ["vectors-and-matrices", "logistic-regression"],
        "related_slugs": ["random-forest-and-xgboost", "beyond-linearity-polynomials-splines-gams"],
        "practical_applications": [
            "High-dimensional small-sample text, proteomics, and bioinformatics classification",
            "Fast non-linear decision boundaries with RBF kernels on clean small-to-medium numeric tables",
        ],
        "common_mistakes": [
            "Running RBF/Linear SVM without StandardScaler—large-magnitude columns break Euclidean distance kernels completely",
            "Trying exact kernel SVMs on N > 100k rows where quadratic O(N^2..N^3) Gram matrices blow RAM and runtime",
        ],
        "learn": [
            ["Explain why leaving the widest margin improves out-of-sample stability", 1],
            ["Identify support vectors as the sole boundary-defining observations", 2],
            ["Write the maximum-margin objective minimizing 1/2 ||w||^2", 3],
            ["Apply soft-margin slack parameter C and hinge loss cleanly", 4],
            ["Explain how lifting inputs to higher dimensions separates non-linear rings", 6],
            ["Compute RBF / polynomial dot products implicitly via the Kernel Trick", 8],
        ],
        "steps": [
            {
                "name": "Ambiguity",
                "tag": "PROBLEM",
                "title": "Infinitely many lines can separate two clean classes",
                "body": [
                    "Unlike a random separator hugging close to one side, noisy future samples jitter around existing clusters—hugging near points leaves fragile generalization."
                ],
                "key": "Seek the dividing boundary sitting farthest from both classes simultaneously.",
                "stats": {},
            },
            {
                "name": "Max margin",
                "tag": "CONCEPT",
                "title": "Leave the widest possible street (margin) between classes",
                "body": [
                    "Support Vector Machines maximize the perpendicular street width separating the closest positive and negative points."
                ],
                "key": "Wider margins tolerate larger test perturbations cleanly without crossing labels.",
                "stats": {"marg": "Max width"},
            },
            {
                "name": "Support vecs",
                "tag": "CONCEPT",
                "title": "Only the few boundary points determine the boundary",
                "body": [
                    "Points resting directly on the margin gutters are <code>support vectors</code>. Deleting or moving well-classified points miles away leaves the exact SVM boundary completely unchanged!"
                ],
                "key": "SVM memory & decision depend strictly on sparse support vectors rather than averages.",
                "stats": {"sv": "Boundary subset"},
            },
            {
                "name": "Margin math",
                "tag": "MATH",
                "title": "Maximizing margin 2 / ||w|| equals minimizing 1/2 ||w||^2",
                "body": [
                    "Requiring functional margins <code>y_i (w · x_i + b) >= 1</code> gives exact street width <code>2 / ||w||_2</code>—maximizing width simplifies directly into convex quadratic minimization of <code>0.5 * ||w||^2</code>."
                ],
                "key": "Geometric margin width inversely tracks weight norm ||w||—requiring standardized feature scales!",
                "stats": {},
            },
            {
                "name": "Soft margin",
                "tag": "SYSTEM",
                "title": "Allow slack violations C so single outliers don't ruin everything",
                "body": [
                    "Real data overlaps cleanly or has mislabeled points. Soft-margin SVM adds slack penalties scaled by hyperparameter <code>C</code>: large <code>C</code> demands tight strict boundaries (high variance); small <code>C</code> tolerates overlaps for wider smooth streets."
                ],
                "key": "Small C -> wider softer margin (stronger regularization); large C -> narrow strict fit.",
                "stats": {"c": "Tuned via CV"},
            },
            {
                "name": "Hinge loss",
                "tag": "MATH",
                "title": "Hinge loss zeros out safely classified points beyond the margin",
                "body": [
                    "Rewriting soft-margin gives unconstrained loss: <code>mean(max(0, 1 - y_i*(w·x_i + b))) + lambda*||w||^2</code> where <code>y_i in {-1, +1}</code>.",
                    "Any point past margin >= 1 incurs exact zero hinge loss—unlike logistic BCE which still gently nudges distant points."
                ],
                "key": "Hinge loss creates exact support-vector sparsity cleanly.",
                "stats": {},
            },
            {
                "name": "Non-linear rings",
                "tag": "PROBLEM",
                "title": "Concentric rings cannot be sliced by any straight line in 2D",
                "body": [
                    "A bullseye positive ring surrounded by negative points cannot be linearly separated in <code>(x1, x2)</code> space."
                ],
                "key": "Linear boundaries fail on nested radial shapes unless lifted into richer feature coordinates.",
                "stats": {},
            },
            {
                "name": "Higher dim lift",
                "tag": "CONCEPT",
                "title": "Lifting into 3D (x1^2 + x2^2) separates rings with a flat plane",
                "body": [
                    "Adding radius feature <code>z = x1^2 + x2^2</code> lifts inner circle points low and outer ring points high—letting a simple flat horizontal plane slice them cleanly!"
                ],
                "key": "Linear separation in transformed higher dimensions maps back to non-linear curves in raw space.",
                "stats": {},
            },
            {
                "name": "Kernel trick",
                "tag": "CODE",
                "title": "Compute infinite-dimensional dot products via RBF Kernels cleanly",
                "body": [
                    "Because dual SVM depends only on inner products <code>phi(x_i) · phi(x_j)</code>, an <code>RBF kernel</code> <code>K(x, z) = exp(-gamma * ||x - z||^2)</code> evaluates exact infinite-dimensional Taylor projections in microseconds—never allocating infinite feature vectors!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does scikit-learn require wrapping SVC(kernel='rbf') inside StandardScaler, and what happens if gamma is set drastically too high?",
                    "options": [
                        "RBF depends on Euclidean distances ||x - z||^2; huge gamma creates tight spiky islands around each training point (severe overfitting)",
                        "RBF requires integer labels starting at 100; huge gamma shrinks the boundary to a flat plane",
                        "StandardScaler slows down convergence while gamma sets learning rate",
                        "Huge gamma ignores support vectors completely"
                    ],
                    "correct_index": 0,
                    "hint": "Look at K(x, z) = exp(-gamma * ||x - z||^2): when gamma is tiny vs huge, how wide is each point's Gaussian bump?",
                    "explanation": "High gamma shrinks each Gaussian kernel radius tightly around single points, creating overfitting islands; scaling ensures distances reflect equal feature weighting."
                },
                "code": {
                    "language": "python",
                    "title": "svm_rbf_pipeline.py",
                    "snippet": "from sklearn.pipeline import make_pipeline\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.svm import SVC\n\nsvm_clf = make_pipeline(StandardScaler(), SVC(kernel=\"rbf\", C=1.0, gamma=\"scale\", probability=True))"
                },
                "key": "Kernels avoid O(high_dim) explosion while shifting scaling cost to O(N^2..N^3) in sample count N.",
                "stats": {"kern": "RBF / Poly"},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "The complete SVM toolkit and modern tradeoffs",
                "body": [
                    "Max margin + support vectors + C soft margin + hinge loss + scaled RBF kernels.",
                    "Great up to ~20k samples; for millions of rows, prefer LinearSVC/SGD or GBDTs. Next in Chapter `1.4`, go beyond linear boundaries and explore unsupervised learning!"
                ],
                "key": "Standardize -> tune (C, gamma) via CV -> switch to linear/tree models above ~50k rows.",
                "stats": {},
            },
        ],
    },
}
