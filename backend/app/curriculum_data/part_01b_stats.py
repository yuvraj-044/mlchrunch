"""Lessons L009-L013: 1.2 Statistics and Bayesian Thinking."""

LESSONS_PART_01B: dict[str, dict] = {
    "statistics-for-ml-expectation-variance-clt-mle": {
        "summary": "Build intuition for expectation, variance, standard error, the Central Limit Theorem, and Maximum Likelihood Estimation—and derive MSE & cross-entropy.",
        "family": "prob",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["ev", "E[X]"], ["sd", "Std Dev"], ["se", "Std Error"], ["mle", "MLE Target"]],
        "prerequisite_slugs": ["regularization-l1-l2-ridge-lasso"],
        "related_slugs": ["hypothesis-testing-and-a-b-experiments", "bayesian-inference", "information-theory-entropy-kl-divergence", "gaussian-inference"],
        "practical_applications": [
            "Quantifying confidence bounds around offline accuracy and latency estimates",
            "Deriving principled training losses (MSE, log-loss, Poisson deviance) from likelihood assumptions",
        ],
        "common_mistakes": [
            "Confusing population standard deviation sigma with the standard error of the sample mean sigma / sqrt(N)",
            "Assuming MLE estimates cannot overfit small samples—maximizing likelihood on 5 rows yields zero-variance spikes",
        ],
        "learn": [
            ["Compute an expected value E[X] by weighting outcomes by probability", 1],
            ["Distinguish variance sigma^2 and standard deviation sigma", 2],
            ["Explain why a sample average is itself a random variable", 3],
            ["Apply the Central Limit Theorem and standard error sigma / sqrt(N)", 4],
            ["Define likelihood L(theta) and derive Gaussian MLE mean/variance", 6],
            ["Link negative log-likelihood directly to MSE and binary cross-entropy loss", 7],
        ],
        "steps": [
            {
                "name": "Delivery times",
                "tag": "PROBLEM",
                "title": "How long until my pizza arrives?",
                "body": [
                    "Suppose a pizzeria delivers in <code>20</code> min (20% chance), <code>30</code> min (60% chance), or <code>50</code> min (20% chance).",
                    "Rather than guessing blindly, statistics turns fluctuating measurements into four quantitative summaries powering all of ML."
                ],
                "key": "ML models learn from noisy distributions, not deterministic constants.",
                "stats": {},
            },
            {
                "name": "Expectation",
                "tag": "MATH",
                "title": "Find the typical delivery time: E[X]",
                "body": [
                    "Expected value weights every outcome by probability: <code>E[X] = sum(x * P(x))</code>.",
                    "Here <code>E[X] = 20*0.2 + 30*0.6 + 50*0.2 = 4 + 18 + 10 = 32 minutes</code>—even though 32 never appears as a single outcome!"
                ],
                "key": "Expectation is the probability-weighted center of mass of a distribution.",
                "stats": {"ev": "32 min"},
            },
            {
                "name": "Variance",
                "tag": "MATH",
                "title": "How much do delivery times spread out?",
                "body": [
                    "Variance measures average squared deviation from the mean: <code>Var(X) = E[(X - mu)^2]</code>.",
                    "Compute <code>0.2*(20-32)^2 + 0.6*(30-32)^2 + 0.2*(50-32)^2 = 28.8 + 2.4 + 64.8 = 96</code> min^2. Standard deviation takes the square root: <code>sigma = sqrt(96) ≈ 9.8 min</code>."
                ],
                "key": "Standard deviation restores original units (minutes); variance adds cleanly across independent random draws.",
                "stats": {"sd": "9.8 min"},
            },
            {
                "name": "Sample noise",
                "tag": "CONCEPT",
                "title": "Can we trust an average computed from a small sample?",
                "body": [
                    "If you sample only <code>n = 4</code> deliveries, one traffic jam skews the sample mean heavily; another group of 4 lands lower.",
                    "So the sample average <code>x_bar</code> itself fluctuates with spread called the <code>standard error</code>: <code>SE = sigma / sqrt(n)</code>."
                ],
                "key": "Individual noise stays constant (~9.8 min), whereas average noise shrinks proportional to 1 / sqrt(n).",
                "stats": {"se": "4.9 (n=4)"},
            },
            {
                "name": "CLT",
                "tag": "MATH",
                "title": "Larger samples sharpen estimates and converge to a bell curve",
                "body": [
                    "By the Central Limit Theorem (<code>CLT</code>), sums/averages of independent finite-variance draws approach a Gaussian distribution <code>N(mu, sigma^2 / n)</code> as <code>n</code> grows—even if raw times are skewed.",
                    "Quadrupling data from <code>n = 25</code> to <code>n = 100</code> cuts average uncertainty strictly in half (<code>SE = 9.8 / 10 = 0.98 min</code>)."
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "If delivery standard deviation is sigma = 12 minutes, how many orders n do you need to cut the standard error of the sample mean from 3 min down to 1 min?",
                    "options": [
                        "Increase sample size 9x (from n = 16 to n = 144)",
                        "Double sample size (from n = 16 to n = 32)",
                        "Triple sample size (from n = 16 to n = 48)",
                        "Standard error stays constant regardless of n"
                    ],
                    "correct_index": 0,
                    "hint": "Look closely at the denominator of SE = sigma / sqrt(n).",
                    "explanation": "Cutting SE by 3x requires increasing sqrt(n) by 3x, which means 3^2 = 9x as many samples (12 / sqrt(144) = 1.0 min)."
                },
                "key": "Precision scales with sqrt(N), so cutting error margins 10x requires 100x more observations.",
                "stats": {"se": "0.98 (n=100)"},
            },
            {
                "name": "Likelihood",
                "tag": "CONCEPT",
                "title": "Probability fixes the model; likelihood fixes the data",
                "body": [
                    "Given candidate Gaussian parameters <code>(mu, sigma)</code>, how probable were the exact observed deliveries <code>[29, 31, 35, 28]</code>?",
                    "Multiplying per-point densities yields likelihood <code>L(theta) = prod_i P(x_i | theta)</code>."
                ],
                "key": "Probability predicts future draws given parameters; likelihood scores candidate parameters given fixed data.",
                "stats": {},
            },
            {
                "name": "MLE",
                "tag": "MATH",
                "title": "Maximum Likelihood finds the best-fitting parameters",
                "body": [
                    "Taking log turns products into stable sums: <code>log L = sum_i log P(x_i | theta)</code>. Maximizing <code>log L</code> equals minimizing Negative Log-Likelihood (<code>NLL</code>).",
                    "Setting derivative to zero for a Gaussian proves <code>mu_MLE = mean(x)</code>."
                ],
                "code": {
                    "language": "python",
                    "title": "gaussian_mle_fit.py",
                    "snippet": "import numpy as np\n\ntimes = np.array([29.0, 31.0, 35.0, 28.0, 33.0, 36.0])\nmu_mle = times.mean()\nsigma_mle = np.sqrt(np.mean((times - mu_mle) ** 2))\nprint(f\"MLE Normal fit: mu={mu_mle:.2f}, sigma={sigma_mle:.2f}\")"
                },
                "key": "Log-likelihood converts underflow-prone probability products into clean additive optimization objectives.",
                "stats": {"mle": "Gaussian NLL"},
            },
            {
                "name": "Loss bridge",
                "tag": "SYSTEM",
                "title": "Where standard ML loss functions come from",
                "body": [
                    "Assume Gaussian target noise around <code>f(x)</code> -> NLL gives <code>Mean Squared Error</code>.",
                    "Assume Bernoulli coin flips -> NLL gives <code>Binary Cross-Entropy</code>. Assume Categorical probabilities -> NLL gives <code>Softmax Cross-Entropy</code>!"
                ],
                "interview": "Connecting MSE to Gaussian MLE and Cross-Entropy to Bernoulli/Categorical MLE is a classic ML theory favorite.",
                "key": "Almost every standard supervised ML loss is Negative Log-Likelihood under a chosen noise distribution.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Four statistical pillars behind every ML workflow",
                "body": [
                    "Center (<code>E[X]</code>), spread (<code>Var</code> / <code>SD</code>), average precision (<code>CLT / SE</code>), and parameter fitting (<code>MLE -> NLL</code>).",
                    "Next in `L010`, put CLT and standard errors directly to work inside A/B hypothesis testing."
                ],
                "key": "CLT tells you how trustworthy metrics are; MLE tells you which loss function optimizes your target.",
                "stats": {},
            },
        ],
    },
    "hypothesis-testing-and-a-b-experiments": {
        "summary": "Determine whether A/B metric differences are real signals or random noise using H0, z-scores, p-values, statistical power, sample sizing, and peeking safeguards.",
        "family": "prob",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["diff", "Lift"], ["z", "Z-Score"], ["pval", "p-Value"], ["n", "Sample Size"]],
        "prerequisite_slugs": ["statistics-for-ml-expectation-variance-clt-mle"],
        "related_slugs": ["bayesian-inference", "information-theory-entropy-kl-divergence", "a-b-testing-and-drift-monitoring"],
        "practical_applications": [
            "Online ranking/UI experiments deciding whether to ship model v2 over production baseline",
            "Clinical and pricing split tests balancing conversion lift against latency guardrails",
        ],
        "common_mistakes": [
            "Peeking daily at p-values and stopping early as soon as p < 0.05—inflating false-positive rate far above 5%",
            "Reading p = 0.03 as 'a 97% chance the variant works' instead of probability of seeing such data assuming H0 is true",
        ],
        "learn": [
            ["State the null (H0) and alternative (H1) hypotheses cleanly", 1],
            ["Compute a two-proportion z-score and pooled standard error", 2],
            ["Interpret p-values accurately without inverting conditional probabilities", 3],
            ["Balance Type I (alpha) vs Type II (beta) errors and statistical power", 5],
            ["Estimate required per-arm sample size from minimum detectable effect (MDE)", 6],
            ["Prevent sequential peeking inflation and multiple-testing false discoveries", 7],
        ],
        "steps": [
            {
                "name": "Experiment",
                "tag": "PROBLEM",
                "title": "Did the green checkout button beat control?",
                "body": [
                    "Variant A (control) converts <code>500 / 10,000 = 5.0%</code> of visitors; Variant B (treatment) converts <code>570 / 10,000 = 5.7%</code>.",
                    "Before shipping code globally, could a <code>+0.7%</code> gap happen purely from daily coin-flip randomness?"
                ],
                "key": "Separate true treatment lift from sampling fluctuation before celebrating.",
                "stats": {"diff": "+0.70%"},
            },
            {
                "name": "Null H0",
                "tag": "CONCEPT",
                "title": "Assume nothing changed first (null hypothesis H0)",
                "body": [
                    "Hypothesis testing starts skeptical: under <code>H0</code>, true conversion delta is zero (<code>p_B - p_A = 0</code>); under <code>H1</code>, a real shift exists.",
                    "Like a courtroom presumption of innocence, we reject <code>H0</code> only if data looks strikingly unlikely under pure chance."
                ],
                "key": "All p-values measure rarity of observed data conditioned strictly on H0 being true.",
                "stats": {},
            },
            {
                "name": "Z-score",
                "tag": "MATH",
                "title": "Normalize the observed lift by its standard error",
                "body": [
                    "Pool baseline conversion: <code>p_pool = 1070 / 20000 = 0.0535</code>. Standard error of difference equals <code>SE = sqrt(p_pool*(1-p_pool)*(1/10000 + 1/10000)) ≈ 0.00318</code>.",
                    "Then <code>z = (0.057 - 0.050) / 0.00318 ≈ +2.20</code> standard errors above zero."
                ],
                "key": "A test statistic converts raw lift into universal standard-error units.",
                "stats": {"z": "+2.20"},
            },
            {
                "name": "p-value",
                "tag": "MATH",
                "title": "How surprising is |z| >= 2.20 if H0 were true?",
                "body": [
                    "For a standard bell curve, two-sided tail mass outside <code>[-2.20, +2.20]</code> equals <code>p = 0.0278</code> (~2.8%).",
                    "Crucial definition: <code>p = P(|Z| >= 2.20 | H0 is true)</code>—NOT the probability that H0 is true!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Your two-sided A/B test outputs p = 0.028. Which statement is mathematically accurate?",
                    "options": [
                        "If there were truly no effect (H0), a difference at least this extreme would occur only ~2.8% of the time",
                        "There is a 97.2% probability that Variant B causes higher revenue forever",
                        "The revenue lift is necessarily 2.8% per user",
                        "The sample size was 28x too small"
                    ],
                    "correct_index": 0,
                    "hint": "Recall that p-value conditions on the null hypothesis H0.",
                    "explanation": "A p-value is P(data this extreme or more | H0), never P(H0 | data)—computing P(H1 | data) requires a Bayesian prior."
                },
                "key": "Never equate p-value with probability of hypothesis truth; check practical effect magnitude too.",
                "stats": {"pval": "0.0278"},
            },
            {
                "name": "Alpha gate",
                "tag": "SYSTEM",
                "title": "Deciding significance threshold alpha = 0.05",
                "body": [
                    "Pre-specifying false-positive threshold <code>alpha = 0.05</code> limits false launches under H0 to 5% (Type I error).",
                    "Since <code>0.0278 &lt; 0.05</code>, we reject H0—while reporting the 95% confidence interval (<code>[+0.08%, +1.32%]</code>) to assess business worthiness."
                ],
                "key": "Statistical significance ignores whether +0.08% lift pays engineering maintenance cost—always inspect the confidence interval.",
                "stats": {},
            },
            {
                "name": "Power (1-beta)",
                "tag": "MATH",
                "title": "Avoiding false negatives: Type II error and statistical power",
                "body": [
                    "Missing a genuine +0.7% win because of noisy under-sized tests is a <code>Type II error (beta)</code>; <code>Power = 1 - beta</code> (commonly targeted at <code>80%</code>).",
                    "Testing a tiny sample means most true moderate wins silently vanish as inconclusive noise."
                ],
                "key": "Underpowered tests fail silently AND overstate winner lifts when noise pushes small studies past significance.",
                "stats": {},
            },
            {
                "name": "Sample size",
                "tag": "CODE",
                "title": "Sizing the experiment upfront for Minimum Detectable Effect",
                "body": [
                    "Before launching, choose baseline variance, <code>alpha = 0.05</code>, <code>power = 0.80</code>, and Minimum Detectable Effect (<code>MDE</code>): <code>n ≈ 16 * sigma^2 / MDE^2</code> per arm.",
                    "Halving MDE requires <code>4x</code> more users!"
                ],
                "code": {
                    "language": "python",
                    "title": "ab_power_sample_size.py",
                    "snippet": "import math\n\ndef two_prop_sample_size(p0: float, mde: float) -> int:\n    # Rule-of-thumb z_alpha/2=1.96, z_beta=0.84 -> (1.96+0.84)^2 ≈ 7.84 * 2\n    var_sum = 2 * p0 * (1 - p0)\n    return math.ceil(7.85 * var_sum / (mde ** 2))\n\nprint(\"Per-arm users for 5% -> 5.7% (+0.7%):\", two_prop_sample_size(0.05, 0.007))"
                },
                "key": "Fix sample size n before peeking so test duration matches your target MDE.",
                "stats": {"n": "~7,600 / arm"},
            },
            {
                "name": "Peeking trap",
                "tag": "PITFALL",
                "title": "Do not peek at p-values daily or test 20 metrics unadjusted",
                "body": [
                    "Checking a dashboard daily and stopping early whenever <code>p &lt; 0.05</code> explodes Type I false positives from 5% to over 25%!",
                    "Similarly, testing 20 variants simultaneously guarantees ~1 false hit by chance—apply Bonferroni/FDR corrections or sequential always-valid tests."
                ],
                "interview": "Explain sequential testing / alpha-spending or CUPED variance reduction in A/B system interviews.",
                "key": "Fixed-horizon p-values break under optional stopping; use sequential bounds or fixed pre-locked end dates.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "A reliable protocol for every online experiment",
                "body": [
                    "Pre-register primary metric & MDE -> compute n -> randomize cleanly -> verify invariant checks (SRM) -> wait to horizon -> evaluate confidence interval + guardrails.",
                    "Next in `L011`, contrast frequentist p-values with direct Bayesian belief updating."
                ],
                "key": "Clean randomization, pre-sized horizons, and guardrail checks keep product metrics trustworthy.",
                "stats": {},
            },
        ],
    },
    "bayesian-inference": {
        "summary": "Update probability distributions continuously with evidence using Bayes' rule, Beta-Binomial conjugate counting, MAP estimation, and Thompson sampling.",
        "family": "prob",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["base", "Prior P(H)"], ["tpr", "Likelihood"], ["post", "Posterior"], ["bandit", "Thompson"]],
        "prerequisite_slugs": ["hypothesis-testing-and-a-b-experiments"],
        "related_slugs": ["statistics-for-ml-expectation-variance-clt-mle", "gaussian-inference", "bandits"],
        "practical_applications": [
            "Cold-start CTR smoothing with Beta-Binomial pseudocounts instead of unstable 1/1 = 100% rates",
            "Medical diagnostics & fraud alerting correcting for rare class base rates",
        ],
        "common_mistakes": [
            "Base-rate neglect: treating a 90%-accurate detector on a 1% prevalence class as 90% certain",
            "Confusing a 95% Bayesian credible interval (true probability range for theta) with a frequentist confidence interval",
        ],
        "learn": [
            ["Apply Bayes' rule cleanly to avoid the rare-event base-rate fallacy", 1],
            ["Interpret prior, likelihood, and posterior mathematically", 3],
            ["Perform Beta-Binomial conjugate updating by simple count addition", 4],
            ["Explain how larger sample counts narrow and sharpen posterior variance", 5],
            ["Compare MAP vs MLE and see L2/L1 regularization as prior beliefs", 6],
            ["Use credible intervals and posterior Thompson sampling for exploration", 8],
        ],
        "steps": [
            {
                "name": "Flagged email",
                "tag": "PROBLEM",
                "title": "Should you trust a spam flag on a mostly clean inbox?",
                "body": [
                    "Suppose only <code>1%</code> of incoming company email is spam. Your spam filter catches <code>90%</code> of true spam (TPR) and falsely flags <code>9%</code> of clean email (FPR).",
                    "An email gets flagged. How likely is it truly spam—90% or much lower?"
                ],
                "key": "Detector sensitivity alone is meaningless without factoring in base-rate prevalence.",
                "stats": {"base": "1% prior"},
            },
            {
                "name": "Detector math",
                "tag": "CONCEPT",
                "title": "Count real cases out of 1,000 incoming emails",
                "body": [
                    "Out of 1,000 messages: <code>10</code> are true spam -> <code>9</code> get flagged correctly. Meanwhile <code>990</code> are clean -> <code>9% * 990 ≈ 89</code> get flagged falsely!",
                    "Total flagged messages = <code>9 + 89 = 98</code>, yet only <code>9</code> are actually spam."
                ],
                "key": "Turning conditional percentages into concrete counts out of 1,000 instantly cures base-rate illusions.",
                "stats": {"tpr": "90% TPR / 9% FPR"},
            },
            {
                "name": "Bayes rule",
                "tag": "MATH",
                "title": "Why a flagged email is only ~9.2% likely to be spam",
                "body": [
                    "Bayes' theorem writes: <code>P(Spam | Flag) = P(Flag | Spam) * P(Spam) / P(Flag)</code>.",
                    "Plugging in: <code>(0.90 * 0.01) / (0.90*0.01 + 0.09*0.99) = 0.009 / 0.0981 ≈ 9.2%</code>!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "If true fraud occurs in 0.5% of transactions, and a classifier has 90% recall and 5% false-positive rate, roughly what share of flagged alerts are truly fraud?",
                    "options": [
                        "About 8% (vast majority of alerts are still false positives due to 0.5% base rate)",
                        "Exact 90% because recall equals precision",
                        "50% because prior and FPR cancel out",
                        "99.5% of flagged transactions"
                    ],
                    "correct_index": 0,
                    "hint": "Out of 2,000 txns: 10 fraud (9 caught), 1,990 clean (~100 falsely flagged).",
                    "explanation": "Precision = 9 / (9 + 99.5) ≈ 8.3%. Low base rates severely depress precision even on high-recall detectors."
                },
                "key": "Posterior = (Likelihood x Prior) / Evidence; rare events require very tiny false-positive rates.",
                "stats": {"post": "9.2% spam"},
            },
            {
                "name": "Prior curve",
                "tag": "CONCEPT",
                "title": "Represent an unknown conversion rate as a Beta curve",
                "body": [
                    "Instead of guessing one fixed CTR number for a brand-new ad, represent uncertainty over <code>p in [0, 1]</code> using a <code>Beta(alpha, beta)</code> distribution.",
                    "<code>Beta(2, 18)</code> centers gently near <code>2 / 20 = 10%</code>, expressing mild prior certainty equal to 20 hypothetical impressions."
                ],
                "key": "Bayesian modeling treats unknown parameters as continuous probability distributions.",
                "stats": {},
            },
            {
                "name": "Conjugate update",
                "tag": "MATH",
                "title": "Beta-Binomial update: just add successes and failures!",
                "body": [
                    "Because Beta is conjugate to Binomial clicks/views, observing <code>k</code> clicks in <code>n</code> impressions updates immediately to <code>Beta(alpha + k, beta + n - k)</code>!",
                    "Seeing <code>4</code> clicks out of <code>10</code> views moves <code>Beta(2, 18) -> Beta(6, 24)</code>, smoothly shifting mean CTR from 10% to <code>6 / 30 = 20%</code> instead of jumping recklessly to 40%."
                ],
                "key": "Conjugate priors shrink noisy cold-start counts safely without overfitting small data.",
                "stats": {},
            },
            {
                "name": "Data sharpens",
                "tag": "CONCEPT",
                "title": "More observations tighten the posterior and outweigh the prior",
                "body": [
                    "After <code>10,000</code> impressions with <code>2,500</code> clicks, the curve narrows sharply around <code>0.25</code> regardless of whether the prior started at 5% or 15%.",
                    "Data naturally overwhelms gentle priors."
                ],
                "key": "When n is tiny, priors prevent crazy estimates; when n is large, likelihood dominates.",
                "stats": {},
            },
            {
                "name": "MLE vs MAP",
                "tag": "MATH",
                "title": "MLE vs MAP: linking Bayesian priors to regularization",
                "body": [
                    "<code>MLE</code> picks the peak of likelihood alone; Maximum A Posteriori (<code>MAP</code>) maximizes <code>log P(D|w) + log P(w)</code>.",
                    "As seen earlier in `L008`, a Gaussian prior on weights mathematically equals L2 Ridge regularization!"
                ],
                "key": "MAP = penalized MLE; regularizers encode prior skepticism against huge weights.",
                "stats": {},
            },
            {
                "name": "Credible interval",
                "tag": "CONCEPT",
                "title": "Credible intervals directly state parameter probability",
                "body": [
                    "A 95% Bayesian <code>credible interval [0.18, 0.32]</code> directly means: given our prior and data, there is a 95% probability true conversion lies between 18% and 32%.",
                    "This contrasts cleanly with frequentist confidence intervals."
                ],
                "key": "Credible intervals answer the direct probability question decision makers actually care about.",
                "stats": {},
            },
            {
                "name": "Thompson sampling",
                "tag": "SYSTEM",
                "title": "Put posterior uncertainty to work with Thompson sampling",
                "body": [
                    "Instead of always picking whichever ad looks highest right now (greedy), draw one random sample from each ad's Beta posterior and display the highest draw.",
                    "Uncertain new ads naturally draw occasional high values and get explored automatically—then narrow and drop off if weak."
                ],
                "code": {
                    "language": "python",
                    "title": "beta_thompson_bandit.py",
                    "snippet": "import random\n\n# Two ads: (alpha=clicks+1, beta=non_clicks+1)\nads = {\"Ad_A\": [12, 88], \"Ad_B\": [3, 17]}  # Ad_B has higher uncertainty\nsamples = {name: random.betavariate(a, b) for name, (a, b) in ads.items()}\nchosen = max(samples, key=samples.get)\nprint(\"Posterior draws:\", {k: round(v, 3) for k, v in samples.items()}, \"-> show\", chosen)"
                },
                "key": "Sampling from posteriors balances exploration and exploitation cleanly in one line.",
                "stats": {"bandit": "Beta draws"},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Learning as continuous belief updating",
                "body": [
                    "Today's posterior automatically becomes tomorrow's prior as fresh events stream in.",
                    "Next in `L012`, measure distribution uncertainty and prediction mismatch in bits via Entropy and KL Divergence."
                ],
                "key": "Bayes unifies rare-event filtering, cold-start smoothing, MAP regularization, and bandit exploration.",
                "stats": {},
            },
        ],
    },
    "information-theory-entropy-kl-divergence": {
        "summary": "Quantify surprise in bits, compute Shannon entropy, derive cross-entropy loss from KL divergence, and link information gain to decision trees and LLMs.",
        "family": "prob",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["surp", "Surprise"], ["ent", "Entropy H(P)"], ["kl", "KL(P||Q)"], ["ce", "Cross-Entropy"]],
        "prerequisite_slugs": ["bayesian-inference"],
        "related_slugs": ["statistics-for-ml-expectation-variance-clt-mle", "gaussian-inference", "decision-trees"],
        "practical_applications": [
            "Training neural classifiers and language models via softmax cross-entropy loss",
            "Regularizing KL drift in VAEs and RLHF/DPO LLM alignment",
        ],
        "common_mistakes": [
            "Treating KL(P || Q) as symmetric distance—forward KL(P||Q) is mode-covering while reverse KL(Q||P) is mode-seeking",
            "Evaluating tree split gains or model calibration without watching log(0) numerical clamping",
        ],
        "learn": [
            ["Define self-information / surprise -log2(p) in bits", 1],
            ["Compute Shannon entropy H(P) for fair vs biased distributions", 2],
            ["Explain why cross-entropy H(P, Q) penalizes wrong confident predictions severely", 4],
            ["Decompose Cross-Entropy = Entropy(P) + KL(P || Q)", 5],
            ["Measure Mutual Information I(X; Y) for decision tree split quality", 7],
            ["Connect bits/perplexity directly to LLMs and generative models", 8],
        ],
        "steps": [
            {
                "name": "Surprise",
                "tag": "CONCEPT",
                "title": "Rare events carry far more information than expected ones",
                "body": [
                    "Hearing \"it snowed in Miami\" shocks you far more than \"it was sunny in Phoenix\".",
                    "Information theory formalizes surprise (<code>bits</code>) as <code>I(p) = -log_2(p)</code>: probability <code>1/8</code> gives <code>3 bits</code>; probability <code>1</code> gives <code>0 bits</code>."
                ],
                "key": "Logarithms ensure independent observations add cleanly in bits.",
                "stats": {"surp": "-log2(p)"},
            },
            {
                "name": "Entropy",
                "tag": "MATH",
                "title": "Measure average surprise with Shannon Entropy H(P)",
                "body": [
                    "Entropy averages surprise across all outcomes: <code>H(P) = -sum_x P(x) * log_2(P(x))</code>.",
                    "A fair coin (<code>50/50</code>) has <code>H = -(0.5*(-1) + 0.5*(-1)) = 1.0 bit</code> per flip; a rigged <code>99/1</code> coin has tiny <code>H ≈ 0.08 bits</code>."
                ],
                "key": "Entropy measures irreducible uncertainty (minimum average message length needed to encode draws from P).",
                "stats": {"ent": "1.0 bit (fair)"},
            },
            {
                "name": "Peak spread",
                "tag": "CONCEPT",
                "title": "Uncertainty peaks at uniform probability (50/50)",
                "body": [
                    "For binary outcomes, entropy forms a clean arch peaking at <code>p = 0.5</code> and dropping symmetrically to <code>0</code> at certainty (<code>p = 0</code> or <code>p = 1</code>).",
                    "Among all discrete distributions over <code>K</code> classes, uniform <code>1/K</code> maximizes entropy."
                ],
                "key": "Deterministic outcomes have zero entropy; uniform spreads maximize uncertainty.",
                "stats": {},
            },
            {
                "name": "Cross-entropy",
                "tag": "MATH",
                "title": "Mismatched probability models waste extra bits",
                "body": [
                    "Suppose nature follows true distribution <code>P</code>, but your model uses predicted distribution <code>Q</code>. Average coding cost using code optimized for <code>Q</code> equals Cross-Entropy: <code>H(P, Q) = -sum P(x) log Q(x)</code>.",
                    "If true class <code>P(y=1)=1</code> receives terrible prediction <code>Q=0.01</code>, loss skyrockets to <code>-log(0.01)</code>—punishing confident mistakes exponentially!"
                ],
                "key": "Cross-entropy heavily penalizes confident errors while rewarding calibrated probabilities.",
                "stats": {"ce": "H(P)+KL(P||Q)"},
            },
            {
                "name": "KL divergence",
                "tag": "MATH",
                "title": "KL divergence measures the extra cost of approximation Q",
                "body": [
                    "Subtracting true irreducible entropy <code>H(P)</code> from cross-entropy leaves Kullback-Leibler Divergence: <code>KL(P || Q) = sum P(x) log(P(x) / Q(x)) &gt;= 0</code>.",
                    "<code>KL(P || Q) = 0</code> if and only if <code>Q = P</code> everywhere. Crucially, <code>KL(P || Q) != KL(Q || P)</code>—it is directional, not a symmetric metric!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does minimizing Cross-Entropy H(P, Q) during classifier training simultaneously minimize KL(P || Q)?",
                    "options": [
                        "Because H(P, Q) = H(P) + KL(P || Q), and the true data entropy H(P) is fixed constant with respect to model parameters theta",
                        "Because KL divergence is always strictly equal to zero for softmax outputs",
                        "Because entropy H(P) increases as model weights converge",
                        "Because cross-entropy ignores predicted probabilities Q"
                    ],
                    "correct_index": 0,
                    "hint": "Notice theta only affects Q_theta, while H(P) depends solely on ground-truth labels.",
                    "explanation": "With fixed labels P, grad_theta H(P) = 0, so minimizing H(P, Q_theta) has identical gradients to minimizing KL(P || Q_theta)."
                },
                "key": "Minimizing classification cross-entropy pushes predicted distribution Q cleanly toward true P in KL divergence.",
                "stats": {"kl": ">= 0 bits"},
            },
            {
                "name": "Classifier loss",
                "tag": "SYSTEM",
                "title": "Why neural classifiers minimize cross-entropy instead of MSE",
                "body": [
                    "Paired with sigmoid/softmax activations, cross-entropy gradients simplify linearly to <code>(Q - P)</code>—preventing flat gradient saturation when predictions start confidently wrong."
                ],
                "code": {
                    "language": "python",
                    "title": "entropy_and_kl.py",
                    "snippet": "import numpy as np\n\ndef cross_entropy_and_kl(p, q, eps=1e-12):\n    p, q = np.clip(p, eps, 1.0), np.clip(q, eps, 1.0)\n    h_p = -np.sum(p * np.log2(p))\n    h_pq = -np.sum(p * np.log2(q))\n    return {\"H(P)\": round(float(h_p), 4), \"CrossEntropy\": round(float(h_pq), 4), \"KL(P||Q)\": round(float(h_pq - h_p), 4)}"
                },
                "key": "Gradient of softmax + cross-entropy equals clean residual (y_hat - y).",
                "stats": {},
            },
            {
                "name": "Mutual info",
                "tag": "MATH",
                "title": "How much does feature X reveal about target Y?",
                "body": [
                    "Mutual Information measures entropy drop in <code>Y</code> after observing <code>X</code>: <code>I(X; Y) = H(Y) - H(Y | X) = KL(P(X,Y) || P(X)P(Y))</code>.",
                    "Unlike Pearson correlation, Mutual Information captures non-linear U-shaped dependencies as easily as lines."
                ],
                "key": "I(X; Y) = 0 iff X and Y are completely statistically independent.",
                "stats": {},
            },
            {
                "name": "Tree splits",
                "tag": "CONCEPT",
                "title": "How decision trees rank candidate splits with Information Gain",
                "body": [
                    "In ID3/C4.5 trees, Information Gain IS exact Mutual Information: pick whichever split threshold reduces child weighted label entropy the most!"
                ],
                "key": "High-purity child splits mean sharp entropy reduction from parent node.",
                "stats": {},
            },
            {
                "name": "LLMs & GenAI",
                "tag": "SYSTEM",
                "title": "Perplexity in LLMs and KL penalties in alignment",
                "body": [
                    "An LLM's next-token training loss is exact natural-log Cross-Entropy; <code>Perplexity = exp(Cross-Entropy)</code> expresses effective branching choices per token.",
                    "During RLHF/GRPO, adding <code>beta * KL(pi_theta || pi_ref)</code> prevents policy collapse into reward-hacking gibberish."
                ],
                "interview": "Connect Perplexity directly to exp(NLL) and explain why reverse KL vs forward KL behaves differently in distillation.",
                "key": "Cross-entropy powers both LLM pretraining objectives (perplexity) and KL trust constraints during alignment.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Five concepts unified by one uncertainty lens",
                "body": [
                    "Surprise -> Entropy -> Cross-Entropy -> KL Divergence -> Mutual Information.",
                    "Next in `L013`, see multivariate Gaussians generalize uncertainty to continuous curves and covariance ellipses."
                ],
                "key": "Information theory turns probability calibration and feature usefulness into exact bit math.",
                "stats": {},
            },
        ],
    },
    "gaussian-inference": {
        "summary": "Extend 1D bell curves to multivariate covariance ellipses, Mahalanobis distance, Kalman conditioning, and Gaussian Process function posteriors.",
        "family": "prob",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["dim", "Multivariate"], ["mahal", "Mahalanobis"], ["kalman", "Sensor Blend"], ["gp", "GP Kernel"]],
        "prerequisite_slugs": ["information-theory-entropy-kl-divergence", "vectors-and-matrices"],
        "related_slugs": ["statistics-for-ml-expectation-variance-clt-mle", "bayesian-inference", "anomaly-detection"],
        "practical_applications": [
            "Sensor fusion (GPS + IMU Kalman filtering) in autonomous cars and drones",
            "Bayesian Optimization over expensive ML hyperparameters using Gaussian Process uncertainty",
        ],
        "common_mistakes": [
            "Using Euclidean distance instead of covariance-scaled Mahalanobis distance on correlated/scaled features",
            "Ignoring O(N^3) covariance matrix inversion scaling in naive exact Gaussian Processes above ~5,000 samples",
        ],
        "learn": [
            ["Interpret mean vector mu and covariance matrix Sigma of a multivariate Gaussian", 1],
            ["Read marginalization and conditioning visually as ellipse slices", 2],
            ["Compute Mahalanobis distance accounting for covariance tilt and scale", 3],
            ["Combine Gaussian priors and likelihoods via precision-weighted fusion", 4],
            ["Extend finite Gaussian vectors to continuous Gaussian Process functions", 6],
            ["Explain why the CLT and max-entropy make Gaussians ubiquitous", 8],
        ],
        "steps": [
            {
                "name": "Bell curve",
                "tag": "CONCEPT",
                "title": "Why real-world errors coalesce into bell curves",
                "body": [
                    "Whenever measurements sum many small independent nudges (sensor jitter, measurement error, height genes), the CLT pulls the sum toward a <code>Gaussian N(mu, sigma^2)</code>."
                ],
                "key": "Gaussians maximize entropy among all distributions with fixed mean and finite variance.",
                "stats": {},
            },
            {
                "name": "Covariance",
                "tag": "MATH",
                "title": "Two correlated variables create a tilted ellipse",
                "body": [
                    "A 2D Gaussian is parameterized by mean vector <code>mu = [mu_1, mu_2]</code> and symmetric positive-definite covariance matrix <code>Sigma</code>.",
                    "Diagonal entries give per-axis variances; off-diagonal entry <code>Sigma_12</code> tilts the contour ellipse along positive or negative correlation."
                ],
                "key": "Mean places the ellipse center; covariance matrix Sigma dictates axis spread and tilt angle.",
                "stats": {"dim": "2x2 Sigma"},
            },
            {
                "name": "Slices",
                "tag": "MATH",
                "title": "Conditioning and marginalizing a Gaussian yields another Gaussian",
                "body": [
                    "Drop one variable (marginalize by projecting onto an axis) -> still Gaussian! Observe height <code>x1 = 180cm</code> (slice through the ellipse) -> conditional distribution over weight <code>x2 | x1</code> is narrower Gaussian with shifted mean!",
                    "Notice covariance inversion makes conditioning analytic in closed form."
                ],
                "key": "Closedness under marginalization and conditioning makes multivariate Gaussians mathematically tractable.",
                "stats": {},
            },
            {
                "name": "Mahalanobis",
                "tag": "MATH",
                "title": "Measure true surprise along ellipse axes via Mahalanobis distance",
                "body": [
                    "Raw Euclidean distance misjudges tilted data: moving perpendicular to a tight correlation axis is far more anomalous than moving the same distance along it.",
                    "Mahalanobis distance whitens by <code>Sigma^(-1)</code>: <code>D_M(x) = sqrt((x - mu)^T Sigma^(-1) (x - mu))</code>."
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Height and shoe size are strongly positively correlated. Candidate A is 1 SD taller AND has 1 SD larger shoes; Candidate B is 1 SD taller with 1 SD SMALLER shoes. Which has larger Mahalanobis distance from the mean?",
                    "options": [
                        "Candidate B, because moving off the tight correlation ellipse diagonal violates observed covariance",
                        "Candidate A, because both coordinates share positive signs",
                        "Exact tie—Mahalanobis equals Euclidean radius cleanly",
                        "Neither can be scored without a deep neural network"
                    ],
                    "correct_index": 0,
                    "hint": "Picture a narrow cigar-shaped ellipse leaning up-right: upper-left moves straight across the skinny waist!",
                    "explanation": "Mahalanobis stretches deviations orthogonal to correlated axes, rightly flagging Candidate B as an outlier relative to correlation."
                },
                "key": "Mahalanobis distance equals z-score normalized along the ellipse's principal eigenvectors.",
                "stats": {"mahal": "Whitened z-dist"},
            },
            {
                "name": "Bayes fuse",
                "tag": "MATH",
                "title": "Combine Gaussian prior and sensor measurement cleanly",
                "body": [
                    "Suppose prior location is <code>N(mu_0, sigma_0^2)</code> and noisy GPS reads <code>N(y, sigma_m^2)</code>.",
                    "Posterior mean blends both weighted by precision (<code>1 / sigma^2</code>)—the exact 1-step update at the core of every <code>Kalman filter</code>!"
                ],
                "key": "Precision (inverse variance) weights sum cleanly: tau_post = tau_prior + tau_sensor.",
                "stats": {"kalman": "Precision sum"},
            },
            {
                "name": "Reliable sensor",
                "tag": "CONCEPT",
                "title": "More reliable sensors automatically dominate the fused estimate",
                "body": [
                    "If wheel odometry has tiny variance <code>1 m^2</code> and noisy GPS has <code>100 m^2</code>, fused mean moves <code>100 / 101</code> toward odometry—AND total fused variance drops below BOTH sensors individually!"
                ],
                "key": "Sensor fusion always produces tighter posterior uncertainty than any individual noisy measurement alone.",
                "stats": {},
            },
            {
                "name": "GP functions",
                "tag": "CONCEPT",
                "title": "What if the unknown is an entire continuous curve (Gaussian Process)?",
                "body": [
                    "A Gaussian Process (<code>GP</code>) puts a multivariate Gaussian over function values <code>f(x_1)..f(x_n)</code> where covariance between points depends on distance via a kernel <code>K(x_i, x_j) = exp(-||x_i - x_j||^2 / 2l^2)</code>.",
                    "Nearby inputs move tightly together; far inputs remain flexible."
                ],
                "code": {
                    "language": "python",
                    "title": "gp_rbf_posterior.py",
                    "snippet": "import numpy as np\n\ndef rbf_kernel(X1, X2, length_scale=1.0):\n    sq = np.sum(X1**2, 1)[:, None] + np.sum(X2**2, 1) - 2 * X1 @ X2.T\n    return np.exp(-0.5 * sq / (length_scale ** 2))\n\n# Exact GP posterior solve scales as O(N^3) due to (K + noise^2 I)^(-1)"
                },
                "key": "Kernels encode smoothness assumptions directly without fixing parametric curve degrees.",
                "stats": {"gp": "O(N^3) exact"},
            },
            {
                "name": "Pinched bands",
                "tag": "DIAGNOSIS",
                "title": "Uncertainty pinches near observations and widens in gaps",
                "body": [
                    "Conditioning a GP on noisy training observations pulls posterior mean smoothly through points while pinching variance tight locally—and naturally blooming wide in unexplored gaps.",
                    "That principled uncertainty map drives Bayesian Optimization (<code>Expected Improvement / UCB</code>) for tuning expensive neural nets."
                ],
                "key": "Calibrated epistemic uncertainty in unexplored regions guides sample-efficient black-box tuning.",
                "stats": {},
            },
            {
                "name": "Max entropy",
                "tag": "MATH",
                "title": "Why Gaussians appear everywhere: CLT and max entropy",
                "body": [
                    "Two deep theorems crown the Gaussian: CLT (sums converge to normal) and Maximum Entropy (assuming only mean & covariance imposes zero artificial hidden structure)."
                ],
                "interview": "Mention O(N^3) Cholesky inversion scaling for exact GPs vs Sparse/Inducing-Point GPs for large datasets.",
                "key": "Minimal assumptions + analytic conditioning explain Gaussians' foundational role in stats and ML.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "From one bell curve to nonparametric function inference",
                "body": [
                    "1D bell -> covariance ellipse -> Mahalanobis distance -> Kalman precision blend -> GP kernel curves.",
                    "With statistics complete, step into Chapter `1.3` (`L014 Logistic Regression`) for binary classification."
                ],
                "key": "Covariance geometry underlies anomaly detection, Kalman filters, LDA, and Bayesian optimization.",
                "stats": {},
            },
        ],
    },
}
