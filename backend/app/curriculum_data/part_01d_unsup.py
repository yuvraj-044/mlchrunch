"""Lessons L020-L026: 1.4 Unsupervised, Ranking and Time Series."""

LESSONS_PART_01D: dict[str, dict] = {
    "beyond-linearity-polynomials-splines-gams": {
        "summary": "Model smooth non-linear patterns via polynomial bases, piecewise B-splines, and additive Generalized Additive Models (GAMs) validated cleanly.",
        "family": "scatter",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["deg", "Basis Degree"], ["knots", "Spline Knots"], ["gam", "Additive f_j"], ["cv", "CV Error"]],
        "prerequisite_slugs": ["svm-and-kernels", "regularization-l1-l2-ridge-lasso"],
        "related_slugs": ["clustering-and-mixture-models-k-means-gmm", "pca-and-dimensionality-reduction", "decision-trees"],
        "practical_applications": [
            "Age/seasonal risk curves in insurance pricing where global interpretability stays mandatory",
            "Dose-response biological curves capturing diminishing returns without black-box neural nets",
        ],
        "common_mistakes": [
            "Fitting degree-8 global polynomials that oscillate wildly near boundaries (Runge phenomenon) instead of natural cubic splines",
            "Extrapolating polynomial features beyond the training range where x^4 explodes steeply",
        ],
        "learn": [
            ["Identify non-linear relationships where straight lines systematically underfit", 1],
            ["Create polynomial basis expansions while keeping the model linear in weights", 2],
            ["Explain Runge boundary oscillation and global sensitivity of high-degree polynomials", 4],
            ["Build smooth piecewise cubic splines anchored cleanly at knots", 5],
            ["Combine per-feature smooth terms into Generalized Additive Models (GAMs)", 6],
            ["Select polynomial degree or spline smoothness strictly via validation error", 7],
        ],
        "steps": [
            {
                "name": "Curved reality",
                "tag": "PROBLEM",
                "title": "Not every real relationship follows a straight line",
                "body": [
                    "Marketing diminishing returns, engine fuel efficiency vs speed, and home price vs neighborhood commute all bend smoothly rather than rising forever linearly.",
                    "Forcing a straight line leaves systematic U-shaped residual errors."
                ],
                "key": "Non-linear feature curves require basis transformations or non-linear estimators.",
                "stats": {},
            },
            {
                "name": "Bend features",
                "tag": "CONCEPT",
                "title": "Feed bent engineered columns like x^2 and x^3 into regression",
                "body": [
                    "Instead of changing the solver, append squared column <code>x^2</code> alongside <code>x</code>: <code>y_hat = b + w_1*x + w_2*x^2</code>.",
                    "Even though the predicted curve bends nicely over <code>x</code>, the optimization remains purely linear in parameters <code>w</code>!"
                ],
                "key": "Polynomial regression stays convex OLS/Ridge because parameters w still multiply precomputed columns linearly.",
                "stats": {"deg": "deg = 2..3"},
            },
            {
                "name": "More columns",
                "tag": "MATH",
                "title": "Same linear machinery, wider transformed matrix Phi(X)",
                "body": [
                    "Standardize <code>x</code> first, apply <code>PolynomialFeatures(degree=d)</code>, and fit regularized Ridge regression inside a Pipeline."
                ],
                "key": "Basis expansion turns non-linear curves into standard linear regression in feature space Phi(X).",
                "stats": {},
            },
            {
                "name": "Over-flex",
                "tag": "PITFALL",
                "title": "High-degree polynomials overfit noise wiggles sharply",
                "body": [
                    "Fitting degree-9 through 12 training points hits nearly every point cleanly—then swings violently between observations on validation data."
                ],
                "key": "Flexibility lowers training bias at the direct expense of explosion in variance.",
                "stats": {},
            },
            {
                "name": "Global wiggle",
                "tag": "PITFALL",
                "title": "Runge instability: one outlier bends a global polynomial everywhere",
                "body": [
                    "Because global terms <code>x^6</code> span the full domain, nudging a single extreme observation at <code>x = 10</code> whips tail estimates wildly at <code>x = 1</code>!"
                ],
                "key": "Global polynomials couple faraway regions together dangerously—especially near data boundaries.",
                "stats": {},
            },
            {
                "name": "Cubic splines",
                "tag": "SYSTEM",
                "title": "Splines glue local piecewise cubics smoothly at knots",
                "body": [
                    "Partition the axis at quantiles called <code>knots</code>. Fit separate low-degree (cubic) segments locally inside each region while constraining values, first, and second derivatives to match seamlessly across knots.",
                    "<code>Natural splines</code> enforce straight linear tails past edge knots, preventing boundary blow-up cleanly!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why do natural cubic splines outperform high-degree global polynomials on smooth tabular risk curves?",
                    "options": [
                        "Knots localize wiggle to each segment while natural linear boundary tails stop extreme extrapolation blow-up",
                        "Splines eliminate all regression parameters mathematically",
                        "Polynomials only work when targets are integers",
                        "Splines ignore feature scaling completely"
                    ],
                    "correct_index": 0,
                    "hint": "Recall global coupling (Runge phenomenon) vs local piecewise smoothness.",
                    "explanation": "Splines confine flexibility locally between knots and stay linear beyond edge knots, keeping tails calm."
                },
                "key": "Piecewise splines isolate local curvature safely without destabilizing far tails.",
                "stats": {"knots": "4 quantiles"},
            },
            {
                "name": "GAMs",
                "tag": "CONCEPT",
                "title": "GAMs give each feature its own smooth additive shape",
                "body": [
                    "Generalized Additive Models sum separate smooth splines per feature: <code>g(y_hat) = b + f_1(x_1) + f_2(x_2) + ... + f_d(x_d)</code>.",
                    "Each partial dependence plot <code>f_j(x_j)</code> remains inspectable line-by-line for regulators!"
                ],
                "code": {
                    "language": "python",
                    "title": "spline_ridge_pipeline.py",
                    "snippet": "from sklearn.pipeline import make_pipeline\nfrom sklearn.preprocessing import SplineTransformer, StandardScaler\nfrom sklearn.linear_model import RidgeCV\n\nmodel = make_pipeline(StandardScaler(), SplineTransformer(n_knots=5, degree=3), RidgeCV(alphas=[0.1, 1.0, 10.0]))"
                },
                "key": "GAMs trade deep cross-interactions for rich non-linear feature curves with crystal-clear additive interpretability.",
                "stats": {"gam": "sum f_j(x_j)"},
            },
            {
                "name": "CV tuning",
                "tag": "SYSTEM",
                "title": "Let cross-validation select knot count and penalty strength",
                "body": [
                    "Tune knot count alongside Ridge L2 penalty via 5-fold CV so smooth curves generalize without hand-guessing."
                ],
                "key": "Use smoothing penalties + CV rather than manually tuning dozens of knot coordinates.",
                "stats": {"cv": "Smoothness CV"},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "From rigid straight lines to smooth calibrated curves",
                "body": [
                    "Polynomial basis -> natural cubic splines -> additive GAMs. Next in `L021`, discover hidden customer groups with zero labels using K-Means and GMMs!"
                ],
                "key": "Natural splines + additive GAMs bridge linear interpretability and curved reality safely.",
                "stats": {},
            },
        ],
    },
    "clustering-and-mixture-models-k-means-gmm": {
        "summary": "Discover unlabeled segments via Lloyd's K-Means algorithm, elbow/silhouette selection, soft Gaussian Mixture Models, and Expectation-Maximization (EM).",
        "family": "prob",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["k", "Clusters K"], ["inertia", "Inertia"], ["em", "EM Mode"], ["sil", "Silhouette"]],
        "prerequisite_slugs": ["vectors-and-matrices", "gaussian-inference"],
        "related_slugs": ["pca-and-dimensionality-reduction", "anomaly-detection", "beyond-linearity-polynomials-splines-gams"],
        "practical_applications": [
            "Customer behavioral segmentation, color palette quantization, and Product-Quantization vector indexes",
            "Multimodal anomaly baselines modeling soft elliptical sub-populations via GMMs",
        ],
        "common_mistakes": [
            "Forgetting StandardScaler before K-Means so high-variance units dominate centroid assignments",
            "Choosing K purely by minimizing inertia (which decreases monotonically to 0 at K = N)",
        ],
        "learn": [
            ["Frame unsupervised clustering when no ground-truth target labels exist", 1],
            ["Trace K-Means alternating assignment and centroid-update steps cleanly", 3],
            ["Diagnose local minima and why K-Means++ smart initialization helps", 4],
            ["Pick K using elbow curves, silhouette scores, or BIC on GMMs", 5],
            ["Contrast hard spherical K-Means against soft elliptical GMMs", 6],
            ["Explain Expectation-Maximization (E-step responsibilities, M-step refits)", 7],
        ],
        "steps": [
            {
                "name": "Unlabeled groups",
                "tag": "PROBLEM",
                "title": "Find distinct customer segments when no labels exist",
                "body": [
                    "E-commerce users vary across annual spend and visit frequency, yet nobody tagged them in advance.",
                    "Unsupervised clustering groups observations purely by geometric similarity in feature space."
                ],
                "key": "Without target y, unsupervised methods reveal intrinsic density structure inside X.",
                "stats": {},
            },
            {
                "name": "Choose K",
                "tag": "CONCEPT",
                "title": "Place K cluster centers (centroids) via K-Means++",
                "body": [
                    "Random initial seeds risk placing two centroids in the same clump. <code>K-Means++</code> picks the first seed randomly, then chooses subsequent seeds with probability proportional to squared distance from already placed centroids."
                ],
                "key": "K-Means++ spreads initial seeds cleanly and avoids poor local optima.",
                "stats": {"k": "K = 3"},
            },
            {
                "name": "Assign step",
                "tag": "SYSTEM",
                "title": "Assign each customer to its nearest Euclidean centroid",
                "body": [
                    "Standardize features first so spend in dollars doesn't dwarf frequency! Compute distance from every scaled customer to all <code>K</code> centers, assigning each customer strictly to cluster <code>argmin_k ||x_i - mu_k||^2</code>."
                ],
                "key": "Hard Voronoi partitions carve space cleanly via straight perpendicular bisectors.",
                "stats": {},
            },
            {
                "name": "Update step",
                "tag": "MATH",
                "title": "Move each centroid to the arithmetic mean of assigned members",
                "body": [
                    "Recompute center <code>mu_k = mean(x_i in cluster_k)</code>. Mathematically, the sample mean uniquely minimizes sum of squared Euclidean deviations within each bucket!"
                ],
                "key": "Every Assign and Update iteration lowers total Within-Cluster Sum of Squares (inertia) monotonically.",
                "stats": {"inertia": "Strictly drops"},
            },
            {
                "name": "Converge",
                "tag": "SYSTEM",
                "title": "Repeat until cluster memberships stop changing",
                "body": [
                    "Finite number of partitions guarantees finite convergence to a local minimum. Run multiple restarts (<code>n_init=10</code>) and pick the lowest final inertia."
                ],
                "key": "K-Means is O(iterations * N * K * d)—scaling effortlessly to millions of rows.",
                "stats": {},
            },
            {
                "name": "How many K?",
                "tag": "DIAGNOSIS",
                "title": "Selecting K without falling into inertia=0 overfitting",
                "body": [
                    "Inertia drops strictly as <code>K -> N</code>, hitting 0 when every point is its own island!",
                    "Inspect the <code>Elbow curve</code> marginal drop, measure <code>Silhouette score</code> (cohesion vs separation in [-1, +1]), or minimize probabilistic <code>BIC</code>."
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why can't you simply pick the cluster count K that minimizes K-Means training inertia (WCSS)?",
                    "options": [
                        "Inertia shrinks strictly monotonically as K grows, reaching exact zero when K equals the sample count N",
                        "Inertia becomes negative once K exceeds 10",
                        "Larger K leaves centroids identical to K = 1",
                        "K-Means requires K to equal dimensionality d"
                    ],
                    "correct_index": 0,
                    "hint": "Every point sitting in its own singleton cluster has zero squared distance to its centroid!",
                    "explanation": "Training inertia rewards extreme fragmentation; look for an elbow, maximize Silhouette score, or check downstream task utility / GMM BIC."
                },
                "key": "Use Silhouette score, elbow inflection, GMM BIC, or business granularity—never naive minimum inertia.",
                "stats": {"sil": "+0.62"},
            },
            {
                "name": "Soft overlap",
                "tag": "CONCEPT",
                "title": "When stretched ovals overlap: hard spheres break down",
                "body": [
                    "K-Means assumes roughly equal-radius spherical blobs. Stretched diagonal ellipses or unequal cluster sizes slice awkwardly under raw Euclidean bisectors.",
                    "A <code>Gaussian Mixture Model (GMM)</code> assigns continuous probabilities (e.g. <code>72% VIP, 28% Seasonal</code>) using full elliptical covariances."
                ],
                "key": "GMM generalizes K-Means to soft assignments and anisotropic cluster shapes.",
                "stats": {},
            },
            {
                "name": "EM algorithm",
                "tag": "MATH",
                "title": "Fitting GMMs seamlessly with Expectation-Maximization (EM)",
                "body": [
                    "<code>E-step:</code> compute continuous Bayesian responsibility <code>gamma_{ik}</code> for how well component <code>k</code> explains point <code>i</code>. <code>M-step:</code> update mixing weight <code>pi_k</code>, mean <code>mu_k</code>, and covariance <code>Sigma_k</code> weighted by <code>gamma_{ik}</code>!"
                ],
                "code": {
                    "language": "python",
                    "title": "kmeans_and_gmm.py",
                    "snippet": "from sklearn.preprocessing import StandardScaler\nfrom sklearn.cluster import KMeans\nfrom sklearn.mixture import GaussianMixture\n\nX_s = StandardScaler().fit_transform(X)\nkm = KMeans(n_clusters=3, n_init=\"auto\", random_state=42).fit(X_s)\ngmm = GaussianMixture(n_components=3, covariance_type=\"full\", random_state=42).fit(X_s)\nsoft_probs = gmm.predict_proba(X_s)  # shape (N, 3)"
                },
                "key": "Notice Lloyd's K-Means is simply hard-assignment spherical-covariance EM!",
                "stats": {"em": "Soft E/M steps"},
            },
            {
                "name": "Comparison",
                "tag": "RECAP",
                "title": "Choosing between K-Means, GMM, and density clustering",
                "body": [
                    "Spherical massive scale -> K-Means / MiniBatchKMeans. Overlapping tilted ellipses + uncertainty / BIC -> GMM. Arbitrary non-convex rings + outlier rejection -> HDBSCAN.",
                    "Next in `L022`, compress correlated dimensions cleanly via PCA."
                ],
                "key": "Always standardize numeric units first; pick clustering family by expected geometry and uncertainty needs.",
                "stats": {},
            },
        ],
    },
    "pca-and-dimensionality-reduction": {
        "summary": "Compress correlated high-dimensional datasets onto orthogonal maximum-variance axes via eigenvectors and SVD while tracking explained variance.",
        "family": "matrix",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["orig", "Input Dim d"], ["k", "Components k"], ["var", "Var Retained"], ["svd", "Method"]],
        "prerequisite_slugs": ["vectors-and-matrices", "clustering-and-mixture-models-k-means-gmm"],
        "related_slugs": ["beyond-linearity-polynomials-splines-gams", "anomaly-detection", "gaussian-inference"],
        "practical_applications": [
            "Compressing dense 1536-dim embeddings or high-dimensional sensor arrays before fast nearest-neighbor search",
            "Removing severe multicollinearity and accelerating downstream visualization (2D/3D plots)",
        ],
        "common_mistakes": [
            "Running PCA on unstandardized features where large-unit variance overwhelms every principal component",
            "Assuming top-variance PCs automatically carry the strongest supervised predictive signal for label y",
        ],
        "learn": [
            ["Explain why redundant correlated features inflate storage and model variance", 1],
            ["Standardize features to zero mean and unit variance before PCA", 2],
            ["Identify orthogonal principal components maximizing retained variance (minimum reconstruction MSE)", 3],
            ["Connect PCA eigenvectors of covariance cleanly to numerical SVD", 5],
            ["Use cumulative explained variance scree curves to select component count k", 6],
            ["Recognize when unsupervised max variance discards low-variance discriminative signal", 8],
        ],
        "steps": [
            {
                "name": "Redundancy",
                "tag": "PROBLEM",
                "title": "Two correlated features often tell one underlying story",
                "body": [
                    "Tracking both square footage and total room count creates points lying nearly along one tilted diagonal corridor—doubling feature columns without doubling true signal."
                ],
                "key": "Correlated dimensions waste memory, hide geometry, and destabilize downstream linear weights.",
                "stats": {"orig": "d cols"},
            },
            {
                "name": "Standardize",
                "tag": "PITFALL",
                "title": "Standardize first—or raw units dictate every principal axis!",
                "body": [
                    "Without scaling, price in dollars (variance <code>10^10</code>) crushes bedroom count (variance <code>1</code>)—forcing PC1 exclusively onto price regardless of correlation structure.",
                    "Subtract training mean and divide by std dev inside your pipeline first."
                ],
                "key": "Mean-centering is required by PCA math; unit-variance scaling equalizes heterogeneous feature units.",
                "stats": {},
            },
            {
                "name": "Max variance",
                "tag": "CONCEPT",
                "title": "Rotate axes to point along maximum spread (and min reconstruction error)",
                "body": [
                    "<code>PC1</code> is the unit vector maximizing projected data variance—equivalently minimizing sum of squared perpendicular reconstruction errors onto the line!",
                    "<code>PC2</code> points strictly orthogonal (<code>PC1 · PC2 = 0</code>) along the next largest remaining spread."
                ],
                "key": "Max variance projection and minimum L2 reconstruction error produce the exact same principal axes.",
                "stats": {},
            },
            {
                "name": "Compress",
                "tag": "MATH",
                "title": "Project each 2D sample onto PC1 via a dot product",
                "body": [
                    "Multiply centered matrix <code>X_c</code> of shape <code>(N, d)</code> by top-k loadings matrix <code>V_k</code> of shape <code>(d, k)</code>: <code>Z = X_c @ V_k</code>, shrinking storage from <code>d</code> numbers down to <code>k</code> uncorrelated coordinates!"
                ],
                "key": "Compressed principal coordinates Z are completely linearly uncorrelated by construction.",
                "stats": {"k": "k << d"},
            },
            {
                "name": "SVD math",
                "tag": "MATH",
                "title": "Where eigenvectors come from: X^T X eigendecomposition & SVD",
                "body": [
                    "Principal axes are eigenvectors of sample covariance matrix <code>(1/N) X_c^T X_c</code> sorted by eigenvalues (variances along each axis).",
                    "In practice, scikit-learn calls Singular Value Decomposition (<code>X_c = U Sigma V^T</code>) directly to avoid squaring condition numbers numerically."
                ],
                "key": "SVD computes exact principal vectors safely without ever explicitly forming X^T X.",
                "stats": {"svd": "Centered SVD"},
            },
            {
                "name": "Scree curve",
                "tag": "SYSTEM",
                "title": "Choose k via cumulative explained variance ratio (e.g., 95%)",
                "body": [
                    "Sum sorted eigenvalue ratios <code>sum_{i=1}^k lambda_i / sum_j lambda_j</code>. Passing <code>PCA(n_components=0.95)</code> automatically keeps just enough dimensions to explain <code>95%</code> variance."
                ],
                "code": {
                    "language": "python",
                    "title": "pca_compression.py",
                    "snippet": "from sklearn.pipeline import make_pipeline\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.decomposition import PCA\n\npca_pipe = make_pipeline(StandardScaler(), PCA(n_components=0.95, random_state=42))\nZ_train = pca_pipe.fit_transform(X_train)\nZ_val = pca_pipe.transform(X_val)"
                },
                "key": "Fit StandardScaler and PCA strictly on training rows before transforming validation/test splits.",
                "stats": {"var": ">= 95%"},
            },
            {
                "name": "Workflow",
                "tag": "SYSTEM",
                "title": "Four clean steps to compress any dataset safely",
                "body": [
                    "(1) Standardize using train stats -> (2) compute top k right singular vectors -> (3) project <code>Z = X_s @ V_k</code> -> (4) reconstruct approximations via <code>Z @ V_k^T</code> when needed."
                ],
                "key": "Keep PCA strictly linear, orthogonal, and leak-free inside Pipelines.",
                "stats": {},
            },
            {
                "name": "Blind spot",
                "tag": "PITFALL",
                "title": "High variance does NOT guarantee supervised predictive relevance",
                "body": [
                    "Because PCA ignores target labels <code>y</code> completely, subtle tiny-variance directions that separate cancer vs healthy cells cleanly can be discarded inside dropped PCs while large background lighting variations dominate PC1!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why can dropping low-variance PCA components sometimes HURT downstream classification accuracy noticeably?",
                    "options": [
                        "PCA ranks directions strictly by input variance without checking target y, so subtle label-discriminating signals may live in discarded low-variance axes",
                        "PCA always rotates classes into identical coordinates",
                        "PCA can only compress categorical strings",
                        "Explained variance ratio drops to zero after StandardScaler"
                    ],
                    "correct_index": 0,
                    "hint": "Remember PCA is completely unsupervised—it never looks at y.",
                    "explanation": "Unsupervised high variance != label informativeness; validate downstream accuracy before keeping reduced components, or consider supervised PLS/LDA."
                },
                "key": "PCA preserves global variance, not supervised decision boundaries—use UMAP/t-SNE purely for visualization and supervised learners directly when labels exist.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Keep compact orthogonal structure, lose redundancy",
                "body": [
                    "Standardize -> SVD eigenvectors -> cumulative variance cutoff -> check downstream task sensitivity.",
                    "Next in `L023`, hunt rare structural outliers cleanly with Anomaly Detection."
                ],
                "key": "PCA speeds indexing and tames wide multicollinearity while demanding careful scale & leakage discipline.",
                "stats": {},
            },
        ],
    },
    "anomaly-detection": {
        "summary": "Detect unexpected anomalies using statistical z-scores, multivariate Mahalanobis ellipsoids, Isolation Forest tree depths, and Local Outlier Factor density ratios.",
        "family": "prob",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["z", "Z-Score"], ["iso", "Isolation Depth"], ["lof", "LOF Density"], ["alert", "Alert Rate"]],
        "prerequisite_slugs": ["gaussian-inference", "clustering-and-mixture-models-k-means-gmm", "pca-and-dimensionality-reduction"],
        "related_slugs": ["classification-metrics-precision-recall-auc", "a-b-testing-and-drift-monitoring"],
        "practical_applications": [
            "Real-time credit card hijack, server latency spike, and industrial sensor fault alerting",
            "Pre-training dataset hygiene filtering corrupted telemetry outliers",
        ],
        "common_mistakes": [
            "Using univariate z-scores independently on correlated sensors (missing off-diagonal anomalies like hot CPU with 0% load)",
            "Flooding on-call teams with false-positive alerts by picking contamination thresholds without human review budgets",
        ],
        "learn": [
            ["Explain why supervised classifiers struggle on never-seen novel anomaly shapes", 1],
            ["Apply univariate z-scores vs multivariate Mahalanobis distance safely", 2],
            ["Explain why Isolation Forests slice anomalies near root with short path lengths", 4],
            ["Detect varying-density local neighborhood outliers with Local Outlier Factor (LOF)", 6],
            ["Set alert contamination thresholds aligned to operational review budgets & PR-AUC", 7],
        ],
        "steps": [
            {
                "name": "Problem",
                "tag": "PROBLEM",
                "title": "Spotting the observation that breaks normal behavior",
                "body": [
                    "Attackers invent unseen fraud tactics continuously, and sensors fail in unpredictable ways—making purely supervised labels brittle against novel anomalies.",
                    "Unsupervised / semi-supervised anomaly detection models normal density directly and flags extreme deviations."
                ],
                "key": "Anomalies are rare AND structurally diverse—modeling normalcy generalizes better to unknown failures.",
                "stats": {},
            },
            {
                "name": "Z-scores",
                "tag": "MATH",
                "title": "Measure univariate distance via robust MAD / z-scores",
                "body": [
                    "Compute distance in standard deviations: <code>z = |x - mu| / sigma</code> (or robust median/MAD when severe corruption skews sample mean!).",
                    "Works fast on 1D latency traces—yet misses combinations that look valid individually."
                ],
                "key": "1D z-scores inspect axes independently and ignore joint correlations.",
                "stats": {"z": "> 3 sigma"},
            },
            {
                "name": "Shape ellipse",
                "tag": "MATH",
                "title": "Joint anomalies need multivariate covariance geometry",
                "body": [
                    "A server showing <code>15% CPU</code> AND <code>8,000 ms latency</code> sits inside normal univariate ranges—yet violates covariance tightly!",
                    "Mahalanobis ellipsoid scores flag combinations sitting perpendicular to normal joint behavior."
                ],
                "key": "Always check joint feature relationships rather than only single-column threshold alarms.",
                "stats": {},
            },
            {
                "name": "Isolation idea",
                "tag": "CONCEPT",
                "title": "Few and different: anomalies isolate fast in random trees",
                "body": [
                    "Pick random feature + random split range recursively. Crowded normal points require dozens of deep cuts to isolate alone; far-flung anomalies get isolated cleanly in just <code>2 or 3</code> lucky top cuts!"
                ],
                "key": "Shorter average isolation path length directly implies stronger global anomaly status.",
                "stats": {},
            },
            {
                "name": "Isolation score",
                "tag": "CODE",
                "title": "Turning average tree depth into calibrated Isolation Forest scores",
                "body": [
                    "Average isolation depth across <code>100</code> random trees and normalize against binary-tree depth expectations—avoiding distance scaling pitfalls and handling wide tabular features smoothly!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Inside an Isolation Forest, why do anomalous points receive shorter average tree path lengths than normal points?",
                    "options": [
                        "Random recursive splits separate sparse outliers near empty outskirts quickly near the root, whereas dense normal clouds need many cuts",
                        "Isolation Forest fits a deep neural decoder per point",
                        "Anomalies are duplicated 10x inside bootstrap samples",
                        "Path length strictly measures L2 distance from origin [0, 0]"
                    ],
                    "correct_index": 0,
                    "hint": "Think geometrically: how many random box slices isolate a lone dot far away vs one inside a tight cluster of 500 dots?",
                    "explanation": "Being 'few and different' means fewer random partitions separate outliers cleanly—yielding crisp shallow path lengths."
                },
                "code": {
                    "language": "python",
                    "title": "isolation_and_lof.py",
                    "snippet": "from sklearn.ensemble import IsolationForest\nfrom sklearn.neighbors import LocalOutlierFactor\n\niso = IsolationForest(n_estimators=200, contamination=0.01, random_state=42).fit(X_train)\nlof = LocalOutlierFactor(n_neighbors=20, novelty=True).fit(X_train_scaled)"
                },
                "key": "Isolation Forests scale O(n log n) cleanly on global tabular anomalies with minimal assumptions.",
                "stats": {"iso": "Short root depth"},
            },
            {
                "name": "Local density",
                "tag": "CONCEPT",
                "title": "Compare local neighborhood density using LOF",
                "body": [
                    "What if city users form a dense tight clump while rural users spread far apart cleanly? A rural neighbor sits far in raw distance, yet matches its sparse neighborhood density!",
                    "<code>Local Outlier Factor (LOF)</code> flags points whose local density is markedly thinner than their <code>k</code> nearest neighbors."
                ],
                "key": "LOF catches subtle anomalies hugging near a dense cluster that global methods overlook.",
                "stats": {"lof": "Density ratio"},
            },
            {
                "name": "Alert budget",
                "tag": "SYSTEM",
                "title": "Threshold alarms by operational review capacity, not fixed guesses",
                "body": [
                    "Remember Bayes' base-rate trap (`L011`): at 0.1% true anomaly rate, a 2% false-positive rate floods investigators with 95% junk alerts!",
                    "Rank continuous anomaly scores and calibrate cutoffs against exact analyst review capacity and labeled validation PR-AUC."
                ],
                "key": "Set thresholds from verified precision vs analyst fatigue—not arbitrary hyperparameter guesses.",
                "stats": {"alert": "Top 0.5% queue"},
            },
            {
                "name": "Drifting normal",
                "tag": "PITFALL",
                "title": "Keep detectors useful as normal baselines shift seasonally",
                "body": [
                    "Holiday shopping spikes look anomalous compared to calm February baselines! Retrain on rolling windows and track precision over reviewed alerts continuously."
                ],
                "interview": "Explain how to evaluate an anomaly detector cleanly using small seeded synthetic/historical labeled holdouts.",
                "key": "Monitor seasonal baseline drift and alert precision continuously.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Match anomaly detector geometry to your failure modes",
                "body": [
                    "1D spikes -> robust MAD z-score. Gaussian multi-sensor -> Mahalanobis. High-dim global tabular -> Isolation Forest. Mixed-density clusters -> scaled LOF.",
                    "Next in `L024`, rank unstructured search documents with TF-IDF and BM25!"
                ],
                "key": "Combine density baselines with analyst feedback loops so rare anomaly alerts stay actionable.",
                "stats": {},
            },
        ],
    },
    "text-and-ranking-tf-idf-bm25": {
        "summary": "Score lexical search relevance with sparse term-frequency, inverse document frequency, BM25 length/saturation dampening, and hybrid neural reranking.",
        "family": "matrix",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["tf", "Term Freq"], ["idf", "Rarity IDF"], ["bm25", "BM25 k1/b"], ["pipe", "Hybrid Pipe"]],
        "prerequisite_slugs": ["vectors-and-matrices"],
        "related_slugs": ["recommender-systems", "embedding-models-retrieval-and-rag", "design-search-ranking"],
        "practical_applications": [
            "Product catalog search engines, exact SKU/error-code lookup, and enterprise RAG lexical retrieval",
            "First-stage hybrid retrieval fused with dense embeddings via Reciprocal Rank Fusion (RRF)",
        ],
        "common_mistakes": [
            "Using pure raw term count where keyword-stuffed spam pages beat authentic concise answers",
            "Replacing lexical BM25 entirely with dense embeddings and breaking exact SKU, acronym, or identifier matches",
        ],
        "learn": [
            ["Represent documents inside sparse Bag-of-Words term-frequency vectors", 1],
            ["Downweight ultra-common stop words using Inverse Document Frequency (IDF)", 3],
            ["Combine TF and IDF for domain relevance scoring", 5],
            ["Apply BM25 k1 sublinear saturation to stop keyword stuffing", 6],
            ["Normalize unfairly long documents cleanly with BM25 length parameter b", 7],
            ["Fuse sparse BM25 exact recall with dense embedding semantic search", 8],
        ],
        "steps": [
            {
                "name": "Search goal",
                "tag": "PROBLEM",
                "title": "Which page out of millions best answers \"wood-fired pizza crust\"?",
                "body": [
                    "Fast search engines scan millions of pages in milliseconds using inverted indexes matching exact query tokens—while ranking genuinely helpful documents to slot #1."
                ],
                "key": "Lexical search matches exact words fast; weighting turns matches into accurate relevance rankings.",
                "stats": {},
            },
            {
                "name": "Bag of Words",
                "tag": "CONCEPT",
                "title": "Turn documents into sparse word-count vectors",
                "body": [
                    "Map vocabulary words to column indices and count appearances per document. Most entries are zeros, so inverted lists store only non-zero postings compactly."
                ],
                "key": "Inverted indexes jump straight from query words to matching documents in sub-milliseconds.",
                "stats": {"tf": "Sparse counts"},
            },
            {
                "name": "Query match",
                "tag": "MATH",
                "title": "Score documents by summing matching term weights",
                "body": [
                    "Compute dot product between sparse query vector and document counts: matching <code>\"pizza\"</code> and <code>\"crust\"</code> scores higher than matching <code>\"pizza\"</code> alone."
                ],
                "key": "Overlap across multiple query keywords raises confidence rapidly.",
                "stats": {},
            },
            {
                "name": "Common traps",
                "tag": "PITFALL",
                "title": "Stop words like \"the\" and \"for\" mislead raw frequency matching",
                "body": [
                    "A long rambling essay containing <code>\"the\"</code> 90 times beats a concise page containing <code>\"wood-fired\"</code> twice unless we penalize overly frequent words."
                ],
                "key": "Frequency alone rewards bloated filler over distinctive topic keywords.",
                "stats": {},
            },
            {
                "name": "IDF rarity",
                "tag": "MATH",
                "title": "Inverse Document Frequency boosts rare informative words",
                "body": [
                    "Compute <code>IDF(t) = log(N / df_t)</code> across <code>N</code> corpus docs where <code>df_t</code> contain term <code>t</code>. Words in 90% of pages get tiny IDF; rare technical keywords (<code>\"HNSW\"</code>, <code>\"wood-fired\"</code>) earn high IDF."
                ],
                "key": "IDF measures term specificity across the entire document collection.",
                "stats": {"idf": "log(N / df_t)"},
            },
            {
                "name": "TF-IDF",
                "tag": "MATH",
                "title": "Combine local relevance (TF) with global rarity (IDF)",
                "body": [
                    "<code>TF-IDF(t, d) = TF(t, d) * IDF(t)</code>: peaks when a rare distinctive keyword appears prominently inside one document."
                ],
                "key": "TF-IDF transforms raw counts into normalized semantic-topic fingerprints.",
                "stats": {},
            },
            {
                "name": "BM25 saturation",
                "tag": "MATH",
                "title": "BM25 prevents keyword stuffing (50x repeats != 50x relevance)",
                "body": [
                    "Seeing <code>\"pizza\"</code> 4 times vs 1 confirms topic focus; seeing it 50 times in footer spam should NOT multiply score by 12x!",
                    "BM25 applies saturating curve <code>(tf * (k1 + 1)) / (tf + k1)</code> (<code>k1 ≈ 1.2..2.0</code>), flattening returns smoothly after a handful of mentions."
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "In BM25 scoring, what specific flaw in pure TF-IDF does parameter k1 fix?",
                    "options": [
                        "Linear TF scaling—k1 applies diminishing returns so repeating a word 50 times stops boosting score indefinitely",
                        "Out-of-vocabulary byte splitting",
                        "Cross-attention quadratic memory",
                        "Document length penalization when documents share identical length"
                    ],
                    "correct_index": 0,
                    "hint": "Look at (tf*(k1+1)) / (tf + k1) as tf gets large—it asymptotes strictly at (k1 + 1).",
                    "explanation": "BM25 term-frequency saturation caps maximum score contribution regardless of keyword stuffing."
                },
                "key": "Sublinear saturation stops SEO keyword spamming from dominating relevance.",
                "stats": {"bm25": "k1=1.5, b=0.75"},
            },
            {
                "name": "Doc length",
                "tag": "SYSTEM",
                "title": "Normalize for document length cleanly using BM25 b",
                "body": [
                    "A 5,000-word book naturally mentions a word more times by accident than a crisp 200-word FAQ. Parameter <code>b in [0, 1]</code> (typically <code>0.75</code>) scales term threshold up relative to <code>doc_len / avg_doc_len</code>."
                ],
                "code": {
                    "language": "python",
                    "title": "bm25_scorer.py",
                    "snippet": "import math\n\ndef bm25_term_score(tf: int, df: int, n_docs: int, doc_len: int, avg_len: float, k1=1.5, b=0.75) -> float:\n    idf = math.log((n_docs - df + 0.5) / (df + 0.5) + 1.0)\n    denom = tf + k1 * (1.0 - b + b * (doc_len / max(avg_len, 1.0)))\n    return idf * (tf * (k1 + 1.0)) / max(denom, 1e-9)"
                },
                "key": "Parameter b distinguishes an authentic concise hit from bloated verbose pages.",
                "stats": {},
            },
            {
                "name": "Hybrid search",
                "tag": "SYSTEM",
                "title": "Fuse exact lexical BM25 with dense semantic embeddings",
                "body": [
                    "BM25 nails exact model IDs (<code>\"RTX 5090\"</code>) while dense embeddings catch synonyms (<code>\"GPU memory bandwidth\"</code>). Combining both via Reciprocal Rank Fusion + cross-encoder reranking powers modern search & RAG."
                ],
                "interview": "Always advocate hybrid sparse (BM25) + dense (embeddings) retrieval before expensive cross-encoder reranking.",
                "key": "Dense embeddings never obsolete BM25—the two have complementary failure modes.",
                "stats": {"pipe": "BM25 + Dense + Rerank"},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "End-to-end modern search ranking pipeline",
                "body": [
                    "Inverted index -> BM25 saturation & length norm + dense ANN -> rank fusion -> deep reranking.",
                    "Next in `L025`, uncover latent taste dimensions inside Recommender Systems."
                ],
                "key": "BM25 remains the indispensable fast lexical backbone of production retrieval.",
                "stats": {},
            },
        ],
    },
    "recommender-systems": {
        "summary": "Factorize sparse rating and click matrices into latent user/item taste embeddings using SVD/ALS, BPR implicit ranking, and hybrid cold-start models.",
        "family": "matrix",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["sparse", "Sparsity"], ["k", "Latent Factors"], ["dot", "u_i · v_j"], ["loss", "Implicit Loss"]],
        "prerequisite_slugs": ["pca-and-dimensionality-reduction", "text-and-ranking-tf-idf-bm25"],
        "related_slugs": ["how-netflix-picks-your-next-show", "design-youtube-netflix-recommendations"],
        "practical_applications": [
            "Collaborative filtering candidate generation across streaming, music, and e-commerce feeds",
            "Two-tower neural generalization incorporating contextual time and item side features",
        ],
        "common_mistakes": [
            "Filling unrated sparse entries with zeros inside explicit SVD—treating 'never seen' identically to 'hated with zero stars'",
            "Evaluating explicit star-rating RMSE rather than ranking metrics (Recall@K, NDCG@K) on implicit click logs",
        ],
        "learn": [
            ["Explain the sparse user-item interaction matrix completion problem", 1],
            ["Contrast content-based filtering against collaborative filtering", 2],
            ["Trace user-based vs item-based kNN similarity recommendations", 3],
            ["Factorize sparse ratings into dense latent vectors U and V via alternating optimization", 5],
            ["Formulate user/item biases plus dot products r_hat = mu + b_u + b_i + p_u · q_i", 6],
            ["Adapt matrix factorization cleanly from explicit ratings to implicit BPR/weighted logs", 8],
        ],
        "steps": [
            {
                "name": "Missing grid",
                "tag": "PROBLEM",
                "title": "Predict ratings across a 99% empty user-by-movie grid",
                "body": [
                    "Millions of users watch dozens of movies each—leaving <code>&gt;99%</code> of cells unobserved. Our goal: predict unseen preference scores to surface compelling discoveries."
                ],
                "key": "Recommendation boils down to generalizing across a massive sparse interaction matrix.",
                "stats": {"sparse": "99%+ empty"},
            },
            {
                "name": "Two paths",
                "tag": "CONCEPT",
                "title": "Content-based metadata vs collaborative wisdom of crowds",
                "body": [
                    "Content-based matching compares explicit genre/director tags (<code>\"you watched sci-fi\"</code>). Collaborative filtering ignores tags completely—discovering nuanced taste links purely from co-watching patterns across users."
                ],
                "key": "Collaborative patterns uncover surprising cross-genre tastes metadata tags never encode.",
                "stats": {},
            },
            {
                "name": "User-User",
                "tag": "MATH",
                "title": "Find taste twins who rated common movies similarly",
                "body": [
                    "Find neighbors sharing Ann's past ratings by centered cosine similarity, then average their scores for unseen films. Breaks down cleanly as user counts hit millions."
                ],
                "key": "Neighborhood memory methods struggle when user tastes shift dynamically at internet scale.",
                "stats": {},
            },
            {
                "name": "Item-Item",
                "tag": "SYSTEM",
                "title": "Item-Item similarity scales cleanly and handles drift slower",
                "body": [
                    "Flip perspectives: movies change slower than ephemeral user sessions! Precompute item-to-item similarity (\"viewers of Jaws also loved Alien\") for rock-solid fast retrieval."
                ],
                "key": "Item-item similarity underpins classic \"Customers also bought\" tables reliably.",
                "stats": {},
            },
            {
                "name": "Latent factors",
                "tag": "CONCEPT",
                "title": "Compress taste into K hidden embedding dimensions",
                "body": [
                    "Represent every user <code>u</code> by hidden coordinates <code>p_u in R^K</code> (e.g. K=64 axes like dark-gritty vs family-comedy) and every item <code>i</code> by <code>q_i in R^K</code> automatically from interaction data."
                ],
                "key": "Factor models learn low-rank shared structure without manually labeling latent themes.",
                "stats": {"k": "K = 64 dims"},
            },
            {
                "name": "Dot product",
                "tag": "MATH",
                "title": "Predict affinity via biases plus embedding dot product",
                "body": [
                    "Account for global mean <code>mu</code>, harsh/generous raters <code>b_u</code>, universally acclaimed classics <code>b_i</code>, and personal interaction dot product: <code>r_hat_{ui} = mu + b_u + b_i + p_u · q_i</code>."
                ],
                "key": "Separating global biases frees latent vectors p_u, q_i to encode pure residual affinity.",
                "stats": {"dot": "mu+bu+bi+p·q"},
            },
            {
                "name": "ALS / SGD",
                "tag": "CODE",
                "title": "Learn U and V strictly across observed pairs with L2 penalties",
                "body": [
                    "Optimize ONLY over actually observed <code>(u, i)</code> pairs—never treat missing cells as zero stars! Alternate solving U fixed V and V fixed U (<code>ALS</code>) or run mini-batch SGD with L2 shrinkage."
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does explicit Matrix Factorization train only over observed (user, item) ratings instead of filling empty grid entries with zero?",
                    "options": [
                        "Unseen items simply lack feedback yet—replacing missing entries with 0 treats unviewed items identically to 0-star hatred",
                        "NumPy cannot store floating-point zeros inside dense arrays",
                        "Zero entries prevent gradient descent from computing dot products",
                        "Observed entries are guaranteed to equal 5.0"
                    ],
                    "correct_index": 0,
                    "hint": "Have you hated every movie you haven't watched yet?",
                    "explanation": "Missing interactions are predominantly unexposed items, not explicit negatives; implicit pipelines instead use confidence weighting or negative sampling."
                },
                "code": {
                    "language": "python",
                    "title": "mf_sgd_step.py",
                    "snippet": "import numpy as np\n\ndef mf_update(p_u, q_i, err, lr=0.02, reg=0.05):\n    # Update user & item embeddings on one observed error err = r_ui - (p_u @ q_i)\n    p_next = p_u + lr * (err * q_i - reg * p_u)\n    q_next = q_i + lr * (err * p_u - reg * q_i)\n    return p_next, q_next"
                },
                "key": "ALS parallelizes cleanly over billion-edge graphs while SGD pairs naturally with side features.",
                "stats": {},
            },
            {
                "name": "Implicit BPR",
                "tag": "SYSTEM",
                "title": "Adapt to implicit clicks/views using Bayesian Personalized Ranking",
                "body": [
                    "When only clicks exist, treat clicked items <code>i</code> as preferred over sampled unseen negatives <code>j</code>, maximizing pairwise margin log-sigmoid(<code>score(u,i) - score(u,j)</code>) directly optimizing ranking order (<code>AUC / NDCG</code>)."
                ],
                "key": "Pairwise BPR/InfoNCE losses align training directly with top-K ranked slates.",
                "stats": {"loss": "Pairwise BPR"},
            },
            {
                "name": "Cold start",
                "tag": "PITFALL",
                "title": "Cold users/items break pure ID embeddings—blend side features",
                "body": [
                    "A brand-new item ID has an untrained random embedding! Replacing raw ID lookup tables with Two-Tower neural encoders reading genre/title/demographics generates rich vectors instantly on day zero."
                ],
                "key": "Feature-driven two-tower encoders seamlessly subsume matrix factorization when side features exist.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "From missing sparse cells to real-time personalized feeds",
                "body": [
                    "Sparse grid -> bias-centered latent factorization -> implicit BPR / Two-Tower ANN -> multi-stage ranking.",
                    "Next in `L026`, forecast evolving sequential series and time-to-event churn!"
                ],
                "key": "Matrix factorization remains the foundational embedding geometry inside modern neural recommenders.",
                "stats": {},
            },
        ],
    },
    "time-series-and-survival-analysis": {
        "summary": "Decompose temporal trends and seasonality, build ARIMA autoregressive forecasts with walk-forward backtesting, and model customer churn survival curves cleanly.",
        "family": "scatter",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["decomp", "Trend+Season"], ["arima", "ARIMA(p,d,q)"], ["cv", "Walk-Forward"], ["surv", "Survival S(t)"]],
        "prerequisite_slugs": ["data-splits-and-baselines", "regression-metrics-and-diagnosis"],
        "related_slugs": ["rnns-lstms-and-grus", "how-uber-predicts-your-eta-and-price", "a-b-testing-and-drift-monitoring"],
        "practical_applications": [
            "Retail demand inventory replenishment, cloud compute capacity autoscaling, and traffic ETAs",
            "SaaS subscription retention forecasting and medical time-to-event right-censored trials",
        ],
        "common_mistakes": [
            "Using random k-fold CV on time series—leaking future patterns upstream into historical training windows",
            "Dropping right-censored active subscribers in churn modeling instead of keeping censored duration data via Kaplan-Meier / Cox models",
        ],
        "learn": [
            ["Decompose a time series cleanly into trend, seasonality, and residual noise", 1],
            ["Achieve stationarity via differencing (d) and log transforms before modeling", 2],
            ["Interpret Autoregressive (AR), Differencing (I), and Moving Average (MA) components", 4],
            ["Validate forecasts strictly chronologically via expanding walk-forward splits", 5],
            ["Handle right-censored retention timelines using Kaplan-Meier survival curves", 7],
            ["Estimate proportional hazards feature multipliers for cancellation risk", 8],
        ],
        "steps": [
            {
                "name": "Forecast goal",
                "tag": "PROBLEM",
                "title": "Predict next six months of sales—and when users churn",
                "body": [
                    "Temporal ML solves two distinct questions: (1) forecasting aggregate future numbers (<code>y_{t+h}</code>), and (2) predicting *how long* until an individual event occurs (cancellation or hardware failure)."
                ],
                "key": "Respecting causal time direction is the non-negotiable rule in both domains.",
                "stats": {},
            },
            {
                "name": "Decompose",
                "tag": "CONCEPT",
                "title": "Separate Trend, Seasonality, and Residual irregularity",
                "body": [
                    "Monthly retail demand combines long-term growth (<code>Trend</code>), repeating holiday cycles (<code>Seasonality</code>), and unpredictable shocks (<code>Residual</code>)."
                ],
                "key": "Explicitly removing trend and seasonality reveals clearer stationary autocorrelation structure.",
                "stats": {"decomp": "T + S + E"},
            },
            {
                "name": "Stationarity",
                "tag": "MATH",
                "title": "Stabilize drifting levels via differencing: delta_t = y_t - y_{t-1}",
                "body": [
                    "Models predicting raw ever-growing revenue extrapolate terribly on upward levels. Subtracting yesterday's value (<code>d=1</code> differencing) models steady predictable growth rates instead."
                ],
                "key": "Stationary series maintain consistent mean and variance across time.",
                "stats": {},
            },
            {
                "name": "Autoregression",
                "tag": "MATH",
                "title": "AR(p): predict today linearly from the last p observations",
                "body": [
                    "An <code>AR(2)</code> term weights yesterday's and two-days-ago's shifted values: <code>y_t = c + phi_1 y_{t-1} + phi_2 y_{t-2} + eps_t</code>."
                ],
                "key": "AR models exploit inertia and momentum across recent time lags.",
                "stats": {},
            },
            {
                "name": "ARIMA",
                "tag": "SYSTEM",
                "title": "Combine AR lags, Differencing I(d), and Moving Average shocks MA(q)",
                "body": [
                    "<code>MA(q)</code> folds in past forecast shocks <code>theta * eps_{t-1}</code> alongside <code>AR(p)</code> on differenced series <code>ARIMA(p, d, q)</code>—or seasonal lags in <code>SARIMA</code>. Modern pipelines also feed lag + calendar features directly into GBDTs!"
                ],
                "key": "ARIMA(p, d, q) blends lagged outcomes, differencing stability, and past error corrections concisely.",
                "stats": {"arima": "AR + I + MA"},
            },
            {
                "name": "Walk-forward CV",
                "tag": "PITFALL",
                "title": "Never shuffle randomly: evaluate strictly with rolling expanding splits",
                "body": [
                    "Train on <code>[Jan..Jun]</code> -> test <code>Jul</code>; expand train <code>[Jan..Jul]</code> -> test <code>Aug</code>. Every lag/rolling feature must strictly use <code>shift(1+)</code> past observations!"
                ],
                "code": {
                    "language": "python",
                    "title": "walk_forward_split.py",
                    "snippet": "from sklearn.model_selection import TimeSeriesSplit\n\ntscv = TimeSeriesSplit(n_splits=5, gap=0)\nfor fold, (tr_idx, va_idx) in enumerate(tscv.split(y)):\n    assert tr_idx.max() < va_idx.min()  # strict past -> future invariant"
                },
                "key": "Random shuffling ruins forecasting backtests completely; enforce causal gap discipline.",
                "stats": {"cv": "TimeSeriesSplit"},
            },
            {
                "name": "Censoring trap",
                "tag": "PROBLEM",
                "title": "Survival analysis: modeling churn when half of users are still subscribed",
                "body": [
                    "Suppose Sarah joined 4 months ago and hasn't canceled yet. Dropping her loses healthy subscriber data; calling her churn time \"4 months\" wrongly marks a loyal user as canceled!",
                    "Sarah is <code>right-censored</code>: we know strictly that she survived <code>&gt;= 4 months</code>."
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does dropping still-active ('right-censored') subscribers from a churn dataset bias average tenure estimates sharply downward?",
                    "options": [
                        "Remaining loyal customers systematically drop out of the data, leaving only early churners in the calculation",
                        "Active customers always cancel within 24 hours",
                        "Censoring multiplies variance by zero",
                        "Kaplan-Meier cannot evaluate binary churn events"
                    ],
                    "correct_index": 0,
                    "hint": "Who gets kept if you drop everyone still alive at study end?",
                    "explanation": "Filtering to only observed churners throws out your healthiest long-lived accounts; survival curves retain active exposure time up to censoring."
                },
                "key": "Survival modeling extracts true retention information safely from un-churned active subjects.",
                "stats": {},
            },
            {
                "name": "Kaplan-Meier",
                "tag": "MATH",
                "title": "Kaplan-Meier survival curve tracks conditional retention S(t)",
                "body": [
                    "At each observed churn month <code>t</code>, compute hazard <code>events_t / at_risk_t</code> and multiply survival probabilities <code>S(t) = prod (1 - d_j / n_j)</code>—dropping censored individuals gently out of future risk sets without falsely counting them as failures."
                ],
                "key": "Kaplan-Meier produces an exact non-parametric retention curve handling variable join dates cleanly.",
                "stats": {"surv": "S(t) step curve"},
            },
            {
                "name": "Cox hazards",
                "tag": "MATH",
                "title": "Which customer attributes accelerate hazard risk (Cox model)?",
                "body": [
                    "<code>Cox Proportional Hazards</code> models relative risk multipliers <code>h(t | x) = h_0(t) * exp(w · x)</code>—letting e.g. monthly billing triple baseline cancellation hazard vs annual contracts cleanly."
                ],
                "interview": "Explain right-censoring and Hazard Ratios clearly when asked about subscription LTV or predictive maintenance.",
                "key": "Cox PH handles right censoring while identifying actionable drivers of churn timing.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Part 1 Complete: Forecasting values & modeling time-to-event",
                "body": [
                    "Time series forecasts aggregate trajectories cleanly via walk-forward splits; Survival models time-to-event cleanly without censoring bias.",
                    "Next, enter Part 2: Deep Learning starting with `L027 Tensors`!"
                ],
                "key": "Respect temporal direction and censoring in both forecasting and customer retention.",
                "stats": {},
            },
        ],
    },
}
