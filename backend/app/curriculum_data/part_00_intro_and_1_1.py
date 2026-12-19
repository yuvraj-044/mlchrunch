"""Bespoke lessons L001-L008: Intro (3 Free Case Studies) + 1.1 Regression Basics (5 Free Lessons)."""

LESSONS_PART_00_1_1: dict[str, dict] = {
    "how-netflix-picks-your-next-show": {
        "summary": "Build a multi-stage recommendation pipeline from raw click events and 15,000 titles down to personalized homepage rows.",
        "family": "pipeline",
        "view_box": "0 0 920 520",
        "mobile_view_box": "0 0 400 472",
        "legend": [["var(--vio)", "request / flow"], ["var(--ok)", "signals / data"], ["var(--acc)", "ranking / output"]],
        "chips": [["cat", "Catalog"], ["sig", "Signals"], ["cand", "Candidates"], ["rank", "Ranked"], ["lat", "Latency"]],
        "prerequisite_slugs": [],
        "related_slugs": ["how-chatgpt-answers-you", "how-uber-predicts-your-eta-and-price", "recommender-systems", "design-youtube-netflix-recommendations"],
        "practical_applications": [
            "Personalized streaming homepages and carousel ranking under strict p99 latency budgets",
            "E-commerce homefeed retrieval + diversity re-ranking across multi-million SKU catalogs",
            "Short-form video feeds combining watch-completion signals and exploration bandits",
        ],
        "common_mistakes": [
            "Running cross-feature deep networks over the full catalog instead of two-stage retrieval + ranking",
            "Training purely on click-through rate (clickbait bias) rather than completion time and long-term retention",
            "Ignoring position bias when learning from historically top-left displayed recommendations",
        ],
        "learn": [
            ["Why recommender systems split into fast retrieval and deep ranking stages", 1],
            ["How implicit signals (play, skip, completion percentage) beat explicit star ratings", 2],
            ["How two-tower embeddings narrow 15,000 titles to 500 candidates in < 15 ms", 3],
            ["How multi-task ranking predicts click, watch duration, and satisfaction together", 4],
            ["How cold start, artwork personalization, and diversity re-ranking shape the slate", 6],
            ["How telemetry closes the feedback loop without amplifying popularity bias", 8],
        ],
        "steps": [
            {
                "name": "The problem",
                "tag": "PROBLEM",
                "title": "15,000 titles. You see about 40 rows.",
                "body": [
                    "Every time a viewer opens the app, the recommendation engine must choose and order roughly <code>40 rows</code> from a catalog of <code>15,000+</code> titles inside a strict <code>&lt; 200 ms</code> tail-latency budget.",
                    "Scoring every title with a heavy deep cross-network per request would exceed the latency budget by orders of magnitude, so production recommenders narrow candidates in stages."
                ],
                "key": "Decompose real-time recommendation into progressive funnel stages: retrieval -> ranking -> slate assembly.",
                "interview": "Start system design answers by stating scale (15k-10M items, peak QPS) and tail latency SLOs (<200 ms).",
                "stats": {"cat": "15,000"},
            },
            {
                "name": "Signals",
                "tag": "CONCEPT",
                "title": "Every tap is logged as implicit feedback",
                "body": [
                    "Subscribers rarely press thumbs-up buttons, yet every play start, <code>90%</code> completion, rewind, search query, and quick <code>60-second</code> abandon emits dense behavioral events through message queues like Kafka.",
                    "Because implicit logs cover nearly 100% of sessions, completion ratio and rewatch frequency become much richer labels than sparse explicit ratings."
                ],
                "key": "Watch-completion duration and quick-skip frustration provide dense, high-signal implicit supervision.",
                "interview": "Call out position bias: items placed in row 1 slot 1 attract more clicks regardless of true relevance.",
                "stats": {"sig": "Completion %"},
            },
            {
                "name": "Features",
                "tag": "SYSTEM",
                "title": "Turn logs into offline and real-time feature vectors",
                "body": [
                    "Slow-changing catalog attributes (genre, cast, pacing, release year) and viewer history summaries update in batch/streaming feature pipelines and live in low-latency key-value stores.",
                    "Real-time session state (device type, time of day, last 3 hovered thumbnails) joins at inference time without expensive full-history scans."
                ],
                "key": "Precompute heavy aggregations asynchronously so online serving reads pre-materialized vectors in single-digit ms.",
                "stats": {},
            },
            {
                "name": "Retrieval",
                "tag": "SYSTEM",
                "title": "Cut 15,000 down to 500 with two-tower ANN search",
                "body": [
                    "A User Tower neural encoder compresses history into vector <code>u</code>, while an Item Tower maps title features offline into vector <code>v</code>.",
                    "At request time, Approximate Nearest Neighbor (<code>ANN / HNSW</code>) search looks up the top <code>500</code> titles maximizing dot product <code>u · v</code> in under 15 ms."
                ],
                "key": "Two-tower decoupling lets you pre-index all item vectors offline before any request arrives.",
                "interview": "Pair dense ANN retrieval with co-visitation and trending generators so niche and popular items both enter the funnel.",
                "stats": {"cand": "500"},
            },
            {
                "name": "Ranking",
                "tag": "MATH",
                "title": "Score each candidate carefully with cross-features",
                "body": [
                    "Over just <code>500</code> retrieved items, a deep multi-task model can afford rich interaction features (viewer affinity to director, completion odds on mobile at 10 PM, recency decay).",
                    "Separate heads predict <code>P(play)</code>, <code>E[watch_minutes]</code>, and satisfaction, blended into one score."
                ],
                "key": "Expensive cross-features run only on the small candidate subset—not the full catalog.",
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does the heavy ranking model score ~500 retrieved candidates instead of all 15,000 catalog items?",
                    "options": [
                        "So rich user-item cross-features finish inside the <200 ms tail-latency budget",
                        "Because two-tower neural networks can only output integers below 500",
                        "Because users are only permitted to watch 500 titles per account",
                        "To avoid logging negative impressions in the feature store"
                    ],
                    "correct_index": 0,
                    "hint": "Compare O(N) deep cross-inference cost vs O(log N) pre-indexed vector lookup.",
                    "explanation": "Cutting 15,000 candidates down to 500 reduces deep-ranker compute by 30x+, keeping p99 serving well below 200 ms."
                },
                "stats": {"rank": "40 rows"},
            },
            {
                "name": "Slate / Diversity",
                "tag": "SYSTEM",
                "title": "Arrange the page, don't just sort greedily",
                "body": [
                    "Sorting strictly by scalar relevance might fill the top three rows with nearly identical detective thrillers.",
                    "A slate re-ranker enforces diversity constraints (<code>MMR</code> / category caps) across rows and picks context-matched thumbnail artwork per viewer."
                ],
                "key": "Pointwise relevance ignores duplicate items; slate assembly optimizes diversity and novelty across the whole screen.",
                "stats": {},
            },
            {
                "name": "Training",
                "tag": "MATH",
                "title": "How the model gets smarter from historical outcomes",
                "body": [
                    "Daily training pipelines pair shown impressions with downstream playback outcomes, weighting engaged sessions positively and weighting ignored top slots by inverse propensity.",
                    "Offline evaluation tracks ranking order quality via <code>NDCG@K</code> before promoting weights to shadow and canary traffic."
                ],
                "code": {
                    "language": "python",
                    "title": "two_tower_retrieval_score.py",
                    "snippet": "import numpy as np\n\n# L2-normalized user embedding u (d,) and item index matrix V (N, d)\nscores = V @ u  # cosine similarity across N=15,000 items in microseconds\ntop_500_idx = np.argpartition(scores, -500)[-500:]\ntop_500_sorted = top_500_idx[np.argsort(-scores[top_500_idx])]"
                },
                "key": "Vector dot products score tens of thousands of precomputed embeddings in microseconds.",
                "stats": {},
            },
            {
                "name": "Cold start",
                "tag": "CONCEPT",
                "title": "Handling brand-new users and newly released shows",
                "body": [
                    "A newly released series has zero watch history (item cold start), and a new signup has zero clicks (user cold start).",
                    "Content metadata embeddings (cast, synopsis, trailer frames) populate vectors immediately, while contextual bandits allocate small exploration traffic."
                ],
                "key": "Content features plus controlled exploration prevent fresh titles from starving in feedback loops.",
                "stats": {},
            },
            {
                "name": "Feedback",
                "tag": "PITFALL",
                "title": "Close the loop without amplifying echo chambers",
                "body": [
                    "Models trained only on their own top recommendations reinforce popularity bias—surfacing only safe hits while hiding emerging tastes.",
                    "Propensity weighting, randomized exploration slices, and online A/B retention guardrails detect echo-chamber drift early."
                ],
                "key": "Offline AUC alone misses feedback-loop collapse; online retention and coverage A/B tests catch it.",
                "interview": "Always mention position bias correction and exploration budgets when describing production recommender loops.",
                "stats": {"lat": "140 ms"},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "The full recommendation system on one page",
                "body": [
                    "Event logs flow into offline & streaming feature stores -> two-tower ANN narrows <code>15,000 -> 500</code> -> deep multi-task ranker scores candidates -> slate re-ranker diversifies <code>~40 rows</code> under <code>&lt; 200 ms</code>.",
                    "Next, see how the same retrieval + scoring paradigm extends into conversational transformers in ChatGPT."
                ],
                "key": "End-to-end RecSys unites fast approximate recall, accurate cross-feature ranking, and debiased online learning.",
                "stats": {},
            },
        ],
    },
    "how-chatgpt-answers-you": {
        "summary": "Trace every stage of an LLM response: subword tokenization, embeddings, causal self-attention, KV caching, sampling, and alignment.",
        "family": "attention",
        "view_box": "0 0 920 520",
        "mobile_view_box": "0 0 400 472",
        "legend": [["var(--vio)", "tokens & embeddings"], ["var(--ok)", "attention & context"], ["var(--acc)", "logits & next token"]],
        "chips": [["tok", "Tokens"], ["ctx", "Context"], ["layers", "Blocks"], ["vocab", "Vocab Size"], ["gen", "Speed"]],
        "prerequisite_slugs": [],
        "related_slugs": ["how-netflix-picks-your-next-show", "tokenization-bpe", "the-transformer-block", "design-a-chatgpt-style-rag-chatbot"],
        "practical_applications": [
            "Interactive conversational assistants, coding copilots, and structured JSON extraction",
            "Reasoning agents pairing autoregressive next-token prediction with external tools",
        ],
        "common_mistakes": [
            "Assuming LLMs understand whole characters/words directly—punctuation and trailing spaces alter BPE token IDs",
            "Recomputing attention keys and values across all past prompt tokens on every step instead of maintaining a KV cache",
        ],
        "learn": [
            ["How raw prompt text splits into subword BPE integer token IDs", 1],
            ["How tokens map to high-dimensional embeddings plus positional encodings", 2],
            ["How causal self-attention lets tokens query earlier context without peeking ahead", 3],
            ["How stacked Transformer blocks refine representations into next-token logits", 5],
            ["How temperature and top-p nucleus sampling select tokens during autoregressive generation", 7],
            ["How SFT and preference alignment turn next-token predictors into helpful assistants", 8],
        ],
        "steps": [
            {
                "name": "Prompt",
                "tag": "PROBLEM",
                "title": "You type a prompt. The model predicts one continuation.",
                "body": [
                    "When you ask <code>\"Explain gradient descent simply\"</code>, an LLM does not retrieve a pre-written essay from a database.",
                    "Instead, its sole core primitive is autoregressive next-token probability prediction: given tokens <code>t_1 .. t_k</code>, compute a probability distribution over the entire vocabulary for token <code>t_{k+1}</code>."
                ],
                "key": "Modern chat intelligence emerges from repeatedly solving one task: predicting the next token well.",
                "stats": {"ctx": "128k max"},
            },
            {
                "name": "Tokenize",
                "tag": "TOKENS",
                "title": "Text is cut into subword token IDs",
                "body": [
                    "Raw Unicode strings split via Byte-Pair Encoding (<code>BPE</code>) into frequent subwords: common words map to single tokens while rare words break into chunks (~<code>0.75</code> words per token in English).",
                    "With a vocabulary of <code>~100,000</code> tokens, your prompt becomes a short 1D list of integers like <code>[849, 1412, 23890, ...]</code>."
                ],
                "key": "Models operate on discrete integer token IDs rather than raw characters—accounting for whitespace & capitalization subtleties.",
                "stats": {"tok": "6 tokens", "vocab": "100,000"},
            },
            {
                "name": "Embeddings",
                "tag": "VECTORS",
                "title": "Each token ID becomes a dense floating-point vector",
                "body": [
                    "An embedding matrix of shape <code>[V, d_model]</code> converts each token ID into a dense vector (e.g., <code>d_model = 4096</code>), storing semantic neighborhoods where similar words cluster together.",
                    "Rotary positional rotations (<code>RoPE</code>) encode relative distance so <code>\"dog bites man\"</code> differs mathematically from <code>\"man bites dog\"</code>."
                ],
                "key": "Token embedding captures semantic identity; positional encoding encodes order in the sequence.",
                "stats": {},
            },
            {
                "name": "Attention",
                "tag": "ATTENTION",
                "title": "Causal self-attention lets tokens look backward",
                "body": [
                    "Each token emits a <code>Query</code> (what context am I seeking?), <code>Key</code> (what context do I advertise?), and <code>Value</code> (what information do I pass along?).",
                    "Computing <code>softmax(QK^T / sqrt(d_k) + causal_mask) · V</code> resolves ambiguity—letting pronoun <code>\"it\"</code> attend strongly to an earlier noun while masking out all future positions."
                ],
                "key": "A lower-triangular causal mask sets future attention affinities to -infinity so training cannot cheat.",
                "interview": "Explain why attention costs O(T^2) during prefill and why we divide scores by sqrt(d_k) to prevent softmax saturation.",
                "stats": {},
            },
            {
                "name": "Deep stack",
                "tag": "MODEL",
                "title": "Stack attention and MLP blocks dozens of times",
                "body": [
                    "After each attention layer mixes context across positions, a feed-forward <code>MLP</code> transforms each token vector independently, acting like associative factual memory.",
                    "Residual skip connections and <code>RMSNorm</code> stabilize signals across <code>32–96</code> stacked Transformer layers."
                ],
                "key": "Attention moves information between tokens; feed-forward MLPs process and store factual knowledge per token.",
                "stats": {"layers": "80 blocks"},
            },
            {
                "name": "Logits",
                "tag": "MATH",
                "title": "The final hidden vector yields a vocabulary probability list",
                "body": [
                    "At the last position, projecting <code>h_last @ W_vocab^T</code> outputs <code>100,000</code> raw scores called <code>logits</code>—one score for every candidate next token.",
                    "Applying <code>softmax</code> converts logits into normalized probabilities summing to <code>1.0</code>, e.g., <code>\"Gradient\" (0.42), \"Imagine\" (0.18), \"To\" (0.09)</code>."
                ],
                "code": {
                    "language": "python",
                    "title": "temperature_top_p_sample.py",
                    "snippet": "import numpy as np\n\ndef sample_next(logits, temp=0.7, top_p=0.9):\n    scaled = logits / max(temp, 1e-5)\n    probs = np.exp(scaled - scaled.max())\n    probs /= probs.sum()\n    order = np.argsort(-probs)\n    keep = np.cumsum(probs[order]) <= top_p\n    keep[0] = True\n    candidates = order[keep]\n    p_sub = probs[candidates] / probs[candidates].sum()\n    return int(np.random.choice(candidates, p=p_sub))"
                },
                "key": "Every generation step outputs an explicit probability distribution across the entire vocabulary.",
                "stats": {},
            },
            {
                "name": "Sampling",
                "tag": "SAMPLING",
                "title": "Pick one token using temperature and top-p filtering",
                "body": [
                    "Always picking argmax (greedy decoding) often makes prose repetitive. Scaling logits by <code>temperature &lt; 1</code> sharpens confident peaks, while <code>&gt; 1</code> flattens diversity.",
                    "Nucleus (<code>top-p</code>) sampling keeps only the smallest set of top tokens whose cumulative probability exceeds <code>p = 0.9</code>, pruning incoherent tail tokens."
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Lowering sampling temperature toward T = 0.1 while holding logits fixed will:",
                    "options": [
                        "Concentrate probability mass sharply on the highest-scoring token (more deterministic outputs)",
                        "Make all vocabulary tokens nearly uniform and maximally random",
                        "Disable the causal attention mask so tokens look forward",
                        "Shrink the vocabulary from 100,000 down to 256 bytes"
                    ],
                    "correct_index": 0,
                    "hint": "Notice logits are divided by temperature before softmax.",
                    "explanation": "Dividing logits by T < 1 magnifies gaps between top logits and runners-up, making softmax peak strongly on the top candidate."
                },
                "key": "Temperature controls sharpness; top-p dynamically adapts candidate count per step based on entropy.",
                "stats": {},
            },
            {
                "name": "KV Cache loop",
                "tag": "GENERATION",
                "title": "Generate one token at a time while caching past K/V",
                "body": [
                    "The chosen token appends to the prompt sequence, and the loop runs again until emitting a special <code>EOS</code> (end-of-sequence) token.",
                    "Rather than recomputing <code>Key</code> and <code>Value</code> vectors for the entire prefix on step <code>t+1</code>, serving engines store them in a <code>KV cache</code> in GPU memory—cutting decode complexity per token from quadratic to linear."
                ],
                "key": "Prefill processes all prompt tokens in parallel; autoregressive decode generates one token at a time limited by KV-cache memory bandwidth.",
                "stats": {"gen": "85 tok/s"},
            },
            {
                "name": "Alignment",
                "tag": "TRAINING",
                "title": "Pretraining, instruction SFT, and preference alignment",
                "body": [
                    "Pretraining on trillions of web/code tokens learns grammar and world facts, producing a text completer—not yet a safe assistant.",
                    "Supervised Fine-Tuning (<code>SFT</code>) teaches chat turn structure, followed by preference alignment (<code>RLHF / DPO</code>) to favor helpful, accurate, non-harmful responses."
                ],
                "key": "Three training stages transform raw prediction into chat: pretraining (knowledge) -> SFT (format) -> alignment (judgment).",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "The whole LLM inference pipeline in one picture",
                "body": [
                    "Text -> BPE tokens -> embeddings + RoPE -> stacked causal attention + MLP -> logits -> temperature/top-p sample -> append & update KV cache.",
                    "Dive deeper later in Part 3 (`3.1 Building a Language Model`) and Part 7 (`Inference Engineering`)."
                ],
                "key": "Understanding the autoregressive KV-cached loop clarifies both LLM reasoning capabilities and latency bottlenecks.",
                "stats": {},
            },
        ],
    },
    "how-uber-predicts-your-eta-and-price": {
        "summary": "See how mobility platforms combine road-graph shortest paths, GNN segment speed corrections, spatial hexagons, and real-time surge pricing.",
        "family": "pipeline",
        "view_box": "0 0 920 520",
        "mobile_view_box": "0 0 400 472",
        "legend": [["var(--vio)", "map & graph routing"], ["var(--ok)", "live GPS & spatial cells"], ["var(--acc)", "ETA & dynamic price"]],
        "chips": [["segs", "Road Segments"], ["hex", "H3 Cell"], ["eta", "ETA"], ["surge", "Surge"], ["p99", "p99 Latency"]],
        "prerequisite_slugs": [],
        "related_slugs": ["how-netflix-picks-your-next-show", "graphs-as-matrices", "time-series-and-survival-analysis"],
        "practical_applications": [
            "Ride-hailing upfront fare quotes and driver dispatch matching",
            "Last-mile food/grocery delivery ETAs and courier batching",
        ],
        "common_mistakes": [
            "Trusting static posted speed limits instead of correcting for signal timing, drop-off friction, and intersection turn delays",
            "Evaluating dynamic pricing purely offline without modeling feedback elasticity (higher prices curb rider demand and attract drivers)",
        ],
        "learn": [
            ["Why upfront pricing needs both accurate travel-time ETA and spatiotemporal demand forecasts", 1],
            ["How city streets map into directed weighted road graphs for Dijkstra/A* routing", 2],
            ["How ML residual models fix systematic turn, weather, and pickup biases in map speeds", 3],
            ["Why cities partition into uniform H3 hexagons to measure supply/demand imbalances", 4],
            ["How surge multipliers stabilize marketplace reliability without breaking latency budgets", 6],
        ],
        "steps": [
            {
                "name": "Upfront quote",
                "tag": "PROBLEM",
                "title": "Two numbers before you tap Confirm: ETA and Fare",
                "body": [
                    "When you enter a destination, the platform quotes two promises in milliseconds: pickup/trip duration (<code>ETA: 18 min</code>) and upfront fare (<code>$24.50</code>).",
                    "If ETA underestimates congestion, riders miss flights and drivers earn less per hour; if surge lags supply shortages, pickups take 20+ minutes."
                ],
                "key": "Mobility ML balances two tight engines: spatial routing accuracy (ETA) and two-sided market clearing (price).",
                "stats": {"eta": "18 min", "surge": "1.2x"},
            },
            {
                "name": "Road graph",
                "tag": "GRAPH",
                "title": "City streets become a directed weighted graph",
                "body": [
                    "Every intersection is a graph node, and every one-way street stretch is a directed edge annotated with length, lane count, speed limit, and live GPS probe pings.",
                    "A fast routing solver (<code>Contraction Hierarchies / A*</code>) computes the fastest baseline route over millions of city road segments in milliseconds."
                ],
                "key": "Classical graph shortest-path routing establishes the structural distance & base speed baseline.",
                "stats": {"segs": "14 links"},
            },
            {
                "name": "ETA correction",
                "tag": "ETA",
                "title": "ML fixes what raw map speed estimates miss",
                "body": [
                    "Pure map routing ignores left-turn wait penalties, rain slowdown, stadium egress spikes, and curb-pickup search delays.",
                    "A temporal GBDT / Graph Neural Network predicts a learned residual adjustment <code>delta_t</code> over the graph route, cutting ETA p90 error by 20–40%."
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why predict an ML residual correction on top of the routing engine's physical baseline ETA rather than predicting raw trip minutes from pickup/dropoff lat-lon alone?",
                    "options": [
                        "The routing graph encodes road network topology, one-way rules, rivers, and bridges cleanly, so ML focuses strictly on traffic dynamics",
                        "Lat-lon coordinates cannot be stored as floating point numbers in Python",
                        "Routing engines run slower than transformers so ML skips the graph",
                        "Linear models require integer edge weights only"
                    ],
                    "correct_index": 0,
                    "hint": "Think about rivers/highways—two points 200m apart across a river may take 15 minutes by bridge.",
                    "explanation": "Residual learning on top of a topological router preserves hard physical street constraints while letting ML focus on congestion, turns, and weather."
                },
                "key": "Combine physical graph structure (shortest path) with learned traffic residuals rather than replacing routing wholesale.",
                "stats": {},
            },
            {
                "name": "H3 Hexagons",
                "tag": "SYSTEM",
                "title": "Cut the city into equal-area H3 hexagons",
                "body": [
                    "To measure local rider demand vs. open driver supply without irregular neighborhood boundaries, Uber partitions maps into nested <code>H3</code> hexagons (~<code>0.7 km^2</code> at resolution 8).",
                    "Every hexagon maintains uniform neighbor distances, avoiding rectangular grid corner distortions."
                ],
                "key": "Hexagonal spatial indexing aggregates real-time marketplace telemetry cleanly across every city block.",
                "stats": {"hex": "H3 res-8"},
            },
            {
                "name": "Forecasting",
                "tag": "FORECAST",
                "title": "Predict demand and supply 15 minutes into the future",
                "body": [
                    "Surge reacting solely to current queue counts acts too late after a concert ends or a thunderstorm begins.",
                    "Streaming time-series models ingest open app-opens, idle driver telemetry, flight schedules, and recent completions to forecast <code>demand_{t+15m}</code> per hexagon."
                ],
                "key": "Proactive 15-minute forecasting repositions drivers smoothly before shortages peak.",
                "stats": {},
            },
            {
                "name": "Marketplace balance",
                "tag": "PRICING",
                "title": "Dynamic surge aligns rider willingness and driver supply",
                "body": [
                    "When local demand heavily outstrips nearby idle drivers, raising the multiplier achieves two effects simultaneously: price-sensitive non-urgent riders defer, and nearby drivers drive into the undersupplied hex.",
                    "Spatial smoothing prevents sharp cliff jumps across adjacent hex borders so drivers don't chase phantom boundaries."
                ],
                "key": "Dynamic pricing acts as a short-term congestion valve to preserve fast pickup reliability.",
                "stats": {},
            },
            {
                "name": "Fare formula",
                "tag": "MATH",
                "title": "Assemble the transparent upfront fare quote",
                "body": [
                    "Upfront pricing blends predicted distance <code>d</code>, corrected <code>ETA</code>, city base rates, tolls, and the smoothed hex surge factor: <code>fare = (base + c_d * d + c_t * ETA) * surge</code>.",
                    "Computing edge speeds and hex surges asynchronously keeps final quote lookup under <code>50 ms</code>."
                ],
                "code": {
                    "language": "python",
                    "title": "upfront_fare_quote.py",
                    "snippet": "def upfront_fare(dist_km: float, eta_min: float, demand: int, supply: int) -> dict:\n    raw_ratio = demand / max(supply, 1)\n    surge = min(3.0, max(1.0, 0.8 + 0.35 * raw_ratio))\n    base_fare = 2.50 + 1.35 * dist_km + 0.35 * eta_min\n    return {\"eta_min\": round(eta_min, 1), \"surge\": round(surge, 2), \"fare_usd\": round(base_fare * surge, 2)}"
                },
                "key": "Streaming aggregates keep online quote calculation deterministic, fast, and auditable.",
                "stats": {},
            },
            {
                "name": "Low latency",
                "tag": "SERVING",
                "title": "Answer millions of price/ETA lookups in under a blink",
                "body": [
                    "Every time riders drag the map pin or preview ride tiers, systems compute dozens of candidate pickup points concurrently.",
                    "Pre-indexed route contraction hierarchies and in-memory Redis/feature-store hex tables guarantee sub-100ms response times."
                ],
                "key": "Separate asynchronous spatial model updates (every ~60 s) from synchronous millisecond lookup.",
                "stats": {"p99": "75 ms"},
            },
            {
                "name": "Price elasticity",
                "tag": "FEEDBACK",
                "title": "Prices alter future user behavior (closed-loop shift)",
                "body": [
                    "Higher surge reduces immediate conversion rates and alters logged trip outcomes, introducing strong selection bias into historical data.",
                    "Geo-split / switchback experiments (flipping pricing rules across time windows/cities) avoid bias between neighboring riders."
                ],
                "interview": "Explain switchback experimentation when interference / network spillover invalidates naive user-level A/B splits.",
                "key": "Shared two-sided marketplaces exhibit network interference—use switchback or cluster randomization.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "The whole mobility pricing & ETA system on one page",
                "body": [
                    "GPS probes update road speeds & H3 hex supply -> graph router + GNN ETA corrector estimates trip time -> spatial demand model sets smoothed surge -> fast quote service returns ETA + upfront price.",
                    "Ready for foundations? Next, step into Part 1 (`Vectors and Matrices`), where features become geometry."
                ],
                "key": "Real-world ML pairs classical algorithms (graph search) with spatial ML and market equilibrium controls.",
                "stats": {},
            },
        ],
    },
    "vectors-and-matrices": {
        "summary": "See a house as a list of numbers, compute distances and weighted scores with dot products, and price an entire neighborhood in one X @ w matrix product.",
        "family": "matrix",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["vec", "House Vector"], ["dot", "Dot Product"], ["shape", "Matrix Shape"], ["inv", "Invertible"]],
        "prerequisite_slugs": [],
        "related_slugs": ["linear-regression", "data-splits-and-baselines", "regression-metrics-and-diagnosis", "regularization-l1-l2-ridge-lasso"],
        "practical_applications": [
            "Representing tabular rows, text embeddings, and image patches as aligned NumPy/PyTorch tensors",
            "Scoring millions of users or documents simultaneously with vectorized GEMM matrix multiplies",
        ],
        "common_mistakes": [
            "Multiplying incompatible inner matrix dimensions—always verify (n, d) @ (d, k) -> (n, k)",
            "Ignoring feature scale differences when computing Euclidean distance (sqft in thousands drowns out bedroom count 1–5)",
        ],
        "learn": [
            ["What a vector is: both a numeric list and a point in geometric space", 1],
            ["How to measure distance between two observations using L2 Euclidean norm", 2],
            ["What a dot product computes as projection and weighted score", 3],
            ["Why tabular datasets become N x d design matrices X (rows = samples)", 4],
            ["How X @ w predicts every sample simultaneously while matching inner shapes", 5],
            ["What a transpose X^T and Gram matrix X^T X represent in linear modeling", 7],
        ],
        "steps": [
            {
                "name": "Feature list",
                "tag": "CONCEPT",
                "title": "A house becomes an ordered list of numbers",
                "body": [
                    "Computers cannot reason over real estate listings directly until properties turn into fixed-order numeric features: <code>x = [size_k, bedrooms, age_yrs]</code>.",
                    "If a home is <code>2.0k sqft</code>, <code>3 bedrooms</code>, and <code>10 years old</code>, its 3D feature vector is <code>x = [2.0, 3, 10]</code>."
                ],
                "key": "In tabular ML, every input example becomes a fixed-length vector in R^d.",
                "stats": {"vec": "[2.0, 3, 10]"},
            },
            {
                "name": "Geometry",
                "tag": "INTUITION",
                "title": "A vector is also a coordinate point and arrow in space",
                "body": [
                    "Viewing <code>[x_1, x_2]</code> as coordinates in 2D (or <code>d</code> dimensions) turns similarity into geometry: comparable homes sit physically close together.",
                    "Its length (<code>L2 norm</code>) is <code>||x||_2 = sqrt(sum(x_i^2))</code>—measuring distance from the origin <code>[0, 0, ...]</code>."
                ],
                "key": "Algebraic arrays and geometric space are two sides of the same coin.",
                "stats": {},
            },
            {
                "name": "Distance",
                "tag": "MATH",
                "title": "How far apart are two houses in feature space?",
                "body": [
                    "Subtracting two vectors component-by-component gives difference <code>delta = a - b</code>. Euclidean distance equals <code>||a - b||_2 = sqrt((2.0-1.5)^2 + (3-2)^2) = 1.12</code>.",
                    "Remember: raw units matter! Changing square feet from <code>2000</code> to <code>2.0k</code> prevents one wide column from dominating Euclidean distance."
                ],
                "key": "Euclidean distance measures straight-line separation; always standardize heterogeneous feature scales first.",
                "stats": {},
            },
            {
                "name": "Dot product",
                "tag": "MATH",
                "title": "The dot product turns features and weights into one score",
                "body": [
                    "Given pricing weights <code>w = [120, 25, -2]</code> ($120k/1000sqft, +$25k/bed, -$2k/year), the dot product sums elementwise products: <code>x · w = 2.0*120 + 3*25 + 10*(-2) = 295 ($k)</code>.",
                    "Geometrically, <code>a · b = ||a|| ||b|| cos(theta)</code>, linking weighted linear scoring directly to cosine similarity used in vector search."
                ],
                "key": "Dot products measure weighted scoring and vector alignment simultaneously.",
                "stats": {"dot": "$295k"},
            },
            {
                "name": "Data matrix",
                "tag": "CONCEPT",
                "title": "Stack N sample rows into a matrix X of shape (N, d)",
                "body": [
                    "Instead of one house, stack <code>N = 500</code> homes vertically as rows and <code>d = 3</code> features across columns, yielding design matrix <code>X</code> of shape <code>(500, 3)</code>.",
                    "Convention across scikit-learn, PyTorch, and NumPy: axis 0 indexes samples (batch), axis 1 indexes features."
                ],
                "key": "Rows = observations, columns = features: standard convention (N, d) powers batch vectorization.",
                "stats": {"shape": "(500, 3)"},
            },
            {
                "name": "Batch matmul",
                "tag": "MATH",
                "title": "Predict every house at once via X @ w",
                "body": [
                    "Computing <code>y_hat = X @ w</code> takes each row dot product in parallel on CPU SIMD / GPU Tensor Cores, replacing slow Python <code>for</code> loops with a 100x+ faster BLAS matrix-vector multiply.",
                    "Adding scalar bias <code>+ b</code> broadcasts cleanly across all <code>N</code> rows."
                ],
                "code": {
                    "language": "python",
                    "title": "batch_matrix_predict.py",
                    "snippet": "import numpy as np\n\nX = np.array([[2.0, 3, 10], [1.5, 2, 18], [3.2, 4, 5]])  # (3, 3)\nw = np.array([120.0, 25.0, -2.0])                         # (3,)\nb = 40.0\nprices_k = X @ w + b  # array([335., 234., 514.])"
                },
                "key": "Matrix multiplication X @ w computes N predictions in one hardware-accelerated operation.",
                "stats": {},
            },
            {
                "name": "Shape rules",
                "tag": "PITFALL",
                "title": "Inner dimensions must match cleanly",
                "body": [
                    "To compute <code>A @ B</code>, if <code>A</code> has shape <code>(N, d)</code>, then <code>B</code> MUST start with <code>d</code>—e.g. <code>(d, k)</code>—producing output shape <code>(N, k)</code>.",
                    "A classic shape mismatch bug (<code>ValueError: matmul inner dimensions mismatch</code>) happens when forgetting to align column vs row vectors."
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "A batch matrix X has shape (128, 16) and a linear layer weight matrix W has shape (16, 4). What is the shape of X @ W?",
                    "options": ["(128, 4)", "(16, 16)", "(4, 128)", "Shape error — inner dimensions do not match"],
                    "correct_index": 0,
                    "hint": "(rows_A, cols_A) @ (rows_B, cols_B) -> (rows_A, cols_B) whenever cols_A == rows_B.",
                    "explanation": "Inner dimensions 16 == 16 align cleanly, leaving outer dimensions (128 samples, 4 outputs)."
                },
                "key": "Check inner dimensions first: (N, d) @ (d, k) -> (N, k).",
                "stats": {},
            },
            {
                "name": "Transpose & inv",
                "tag": "MATH",
                "title": "Transpose X^T, Gram matrix X^T X, and invertibility",
                "body": [
                    "Transposing <code>X^T</code> swaps rows and columns from <code>(N, d)</code> to <code>(d, N)</code>, allowing dot products between feature columns via the symmetric square matrix <code>X^T X</code> of shape <code>(d, d)</code>.",
                    "If one feature is an exact multiple or sum of others (perfect collinearity), <code>X^T X</code> becomes rank-deficient (singular), meaning no unique matrix inverse <code>(X^T X)^(-1)</code> exists."
                ],
                "key": "Invertibility requires linearly independent feature columns; redundant features break pure matrix inversion.",
                "interview": "Explain how adding lambda*I (Ridge) or using pseudoinverse/SVD resolves singular X^T X matrices.",
                "stats": {"inv": "Full-rank only"},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Putting vectors, dot products, and matrices together",
                "body": [
                    "Single observation -> vector <code>x</code>; similarity -> L2 distance or cosine; scoring -> <code>w · x</code>; dataset -> matrix <code>X</code>; batch predictions -> <code>X @ w + b</code>.",
                    "Now move directly to Linear Regression (`L005`) to learn how optimal weights <code>w</code> are discovered from data."
                ],
                "key": "Every neural network layer and regression model builds directly on these exact vector and matrix operations.",
                "stats": {},
            },
        ],
    },
    "linear-regression": {
        "summary": "Fit a straight line to house prices: the model, signed residuals, squared-error loss, gradient descent, closed-form normal equation, and outlier sensitivity.",
        "family": "scatter",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["n", "Samples"], ["w", "Slope w"], ["b", "Intercept b"], ["rmse", "RMSE"]],
        "prerequisite_slugs": ["vectors-and-matrices"],
        "related_slugs": ["data-splits-and-baselines", "regression-metrics-and-diagnosis", "regularization-l1-l2-ridge-lasso"],
        "practical_applications": [
            "Demand elasticity pricing, house/salary appraisal baselines, and factor risk attribution",
            "Interpretable baseline modeling before deploying tree ensembles or neural networks",
        ],
        "common_mistakes": [
            "Unscaled features distorting the MSE bowl into narrow valleys that slow gradient descent",
            "Extrapolating straight-line predictions far outside the observed training domain",
        ],
        "learn": [
            ["How linear regression maps features to continuous targets via slope w and intercept b", 1],
            ["What signed residuals measure and why positive/negative errors cannot be summed directly", 3],
            ["Why squaring residuals forms smooth convex MSE loss", 4],
            ["How gradient descent steps down the convex loss bowl via learning rate", 5],
            ["When to use the closed-form normal equation vs iterative optimization", 6],
            ["How outliers tilt OLS lines and when linear assumptions break", 7],
        ],
        "steps": [
            {
                "name": "Problem",
                "tag": "PROBLEM",
                "title": "Can we predict a house's price from its square footage?",
                "body": [
                    "Suppose we record historical sales of 8 homes, plotting square footage <code>x</code> horizontally and sale price <code>y</code> vertically.",
                    "Because price varies continuously rather than falling into discrete labels, we frame this as a regression problem."
                ],
                "key": "Regression learns a continuous numeric mapping from input features to a real-valued target.",
                "interview": "Clarify regression vs classification upfront so your loss function and metrics match the output domain.",
                "stats": {"n": "8"},
            },
            {
                "name": "Candidates",
                "tag": "CONCEPT",
                "title": "Every (w, b) line makes a different prediction",
                "body": [
                    "A 1D linear model predicts <code>y_hat = w * x + b</code>. Countless candidate lines cross the cloud of house points.",
                    "Training means finding the single parameter pair <code>(w, b)</code> whose line tracks the true relationship most closely."
                ],
                "key": "Features x are fixed inputs from data; weights w and bias b are learned parameters adjusted during training.",
                "stats": {},
            },
            {
                "name": "Slope & bias",
                "tag": "MATH",
                "title": "What do slope w and intercept b mean?",
                "body": [
                    "With fitted values <code>price = 100 * size_k + 50</code> ($k), slope <code>w = 100</code> means each additional 1,000 sqft adds $100k, while bias <code>b = 50</code> anchors the intercept.",
                    "For a 2,500 sqft home (<code>x = 2.5</code>), prediction evaluates to <code>100 * 2.5 + 50 = $300k</code>."
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Using price = 100 * size_k + 50 ($k), what does the model predict for a 3,200 sqft house (size_k = 3.2)?",
                    "options": ["$270k", "$320k", "$370k", "$420k"],
                    "correct_index": 2,
                    "hint": "Substitute x = 3.2 into 100 * x + 50.",
                    "explanation": "100 * 3.2 + 50 = 320 + 50 = $370k."
                },
                "key": "In multiple linear regression, slope w_j measures marginal impact per unit change holding all other features constant.",
                "stats": {"w": "100", "b": "50"},
            },
            {
                "name": "Residuals",
                "tag": "MATH",
                "title": "How far off is each prediction (residuals)?",
                "body": [
                    "For home <code>i</code>, residual <code>e_i = y_i - y_hat_i</code> equals actual minus predicted price—the signed vertical miss from the point to the line.",
                    "Summing raw residuals cancels positive errors (+30k) against negative errors (-30k), falsely suggesting zero error."
                ],
                "key": "Signed residuals show error direction (+ underprediction, - overprediction) but cannot simply be added raw.",
                "stats": {},
            },
            {
                "name": "MSE Loss",
                "tag": "MATH",
                "title": "Measuring total error with Mean Squared Error",
                "body": [
                    "Squaring residuals turns every miss positive and penalizes big errors quadratically: <code>MSE = (1/N) * sum((y_i - y_hat_i)^2)</code>.",
                    "Taking the square root yields <code>RMSE = sqrt(MSE)</code> (here <code>$20k</code>), restoring interpretable dollar units."
                ],
                "key": "MSE is smooth, strictly convex in (w, b), and matches Gaussian Maximum Likelihood Estimation.",
                "interview": "Mention that minimizing MSE assumes Gaussian noise residuals; heavy-tailed outliers motivate MAE or Huber loss.",
                "stats": {"rmse": "$20k"},
            },
            {
                "name": "Gradient step",
                "tag": "SYSTEM",
                "title": "Walking toward the best prediction down the loss bowl",
                "body": [
                    "Gradient descent starts from random <code>(w, b)</code> and iteratively steps opposite the gradient: <code>w <- w - lr * (2/N) * X^T (Xw + b - y)</code>.",
                    "Standardize features first: unscaled columns stretch the quadratic bowl into narrow canyons where gradients zigzag slowly."
                ],
                "code": {
                    "language": "python",
                    "title": "linear_regression_gd.py",
                    "snippet": "import numpy as np\n\ndef fit_gd(X, y, lr=0.05, steps=500):\n    w = np.zeros(X.shape[1])\n    b = 0.0\n    for _ in range(steps):\n        err = (X @ w + b) - y\n        w -= lr * (2 / len(y)) * (X.T @ err)\n        b -= lr * (2 / len(y)) * err.mean()\n    return w, b"
                },
                "key": "Vectorized gradient updates converge smoothly to the unique global minimum when learning rate and feature scales are well chosen.",
                "stats": {},
            },
            {
                "name": "Normal eq.",
                "tag": "MATH",
                "title": "Two ways to find the best line: GD vs Normal Equation",
                "body": [
                    "Setting MSE gradient to zero solves directly in one shot via the Normal Equation: <code>w* = (X^T X)^(-1) X^T y</code>.",
                    "Closed-form solving avoids tuning a learning rate, but inverting <code>(d x d)</code> takes <code>O(d^3)</code> time—prohibitive when <code>d</code> reaches tens of thousands."
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does standard gradient descent often replace (X^T X)^(-1) X^T y when d = 50,000 features?",
                    "options": [
                        "Matrix inversion costs O(d^3) time and O(d^2) memory, exploding at high dimension",
                        "The normal equation only supports binary classification targets",
                        "Gradient descent ignores outliers automatically",
                        "Normal equation requires choosing an iteration learning rate"
                    ],
                    "correct_index": 0,
                    "hint": "Estimate memory/FLOPs to form and invert a 50,000 x 50,000 dense matrix.",
                    "explanation": "O(d^3) inversion becomes intractable at large d, whereas first-order SGD scales cleanly in O(batch * d) per step."
                },
                "key": "Use QR/SVD closed-form solvers for small dense tables; use SGD/Adam for massive or streaming datasets.",
                "stats": {},
            },
            {
                "name": "Outliers",
                "tag": "PITFALL",
                "title": "One unusual house can tilt the entire OLS line",
                "body": [
                    "Because MSE squares residuals, a single misrecorded <code>$3M</code> shack exerts <code>(10x)^2 = 100x</code> more torque on the fitted slope than normal homes.",
                    "Verify linearity with residual plots and consider robust Huber loss or log-transforming skewed price targets."
                ],
                "key": "Squared loss amplifies high-leverage outliers disproportionately; log(y) or Huber loss limits distortion.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "From house prices to validated predictions",
                "body": [
                    "A fitted model only proves itself on unseen homes—which brings us directly to train/validation/test splits, leakage prevention, and baselines in Lesson `L006`."
                ],
                "key": "Pair clean linear modeling with honest out-of-sample evaluation splits.",
                "stats": {},
            },
        ],
    },
    "data-splits-and-baselines": {
        "summary": "Turn a raw table into X and y, split honestly into train/val/test without leakage, respect time order, and benchmark against simple baselines.",
        "family": "pipeline",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": [["var(--vio)", "train fold"], ["var(--ok)", "validation / CV"], ["var(--acc)", "locked test holdout"]],
        "chips": [["split", "Split Ratio"], ["leak", "Leakage Risk"], ["base", "Baseline RMSE"], ["cv", "CV Folds"]],
        "prerequisite_slugs": ["linear-regression"],
        "related_slugs": ["vectors-and-matrices", "regression-metrics-and-diagnosis", "regularization-l1-l2-ridge-lasso"],
        "practical_applications": [
            "Preventing billion-dollar deployment failures caused by target leakage in training pipelines",
            "Establishing rigorous chronological backtesting for demand forecasting and fraud models",
        ],
        "common_mistakes": [
            "Fitting StandardScaler, imputers, or target encoders on the full dataset before calling train_test_split",
            "Randomly shuffling time-series rows so future prices leak directly into past training windows",
        ],
        "learn": [
            ["How to separate feature matrix X cleanly from target vector y without target leakage", 1],
            ["Why three distinct splits (train, validation, locked test) prevent hyperparameter overfitting", 2],
            ["How subtle data leakage hides inside preprocessing scalers, joins, and post-event columns", 3],
            ["When temporal (chronological) or entity-grouped splits must replace random shuffling", 4],
            ["Why predicting mean/median sets a mandatory no-regret baseline floor before ML", 5],
            ["How K-fold cross-validation shrinks variance on small-to-medium datasets", 7],
        ],
        "steps": [
            {
                "name": "X and y split",
                "tag": "CONCEPT",
                "title": "Separate input features X from target column y",
                "body": [
                    "Given a raw CSV table of homes, drop any ID keys, timestamps not available at inference, and the target column <code>price_usd</code> into target vector <code>y</code>.",
                    "Keep strictly inference-time observables inside feature matrix <code>X</code>; verify zero target proxies accidentally stay in <code>X</code>."
                ],
                "key": "Only features actually known before the decision happens may live inside X.",
                "stats": {},
            },
            {
                "name": "Holdout split",
                "tag": "CONCEPT",
                "title": "Keep some houses completely unseen until the end",
                "body": [
                    "A model that memorizes training points achieves <code>0</code> training error while failing catastrophically on new listings.",
                    "Holding out unseen rows forces you to measure true generalization rather than lookup memorization."
                ],
                "key": "Training accuracy measures memory; holdout accuracy measures generalization.",
                "stats": {"split": "70/15/15"},
            },
            {
                "name": "Train/Val/Test",
                "tag": "SYSTEM",
                "title": "Study (Train), practice (Validation), final exam (Test)",
                "body": [
                    "If you tune hyperparameters repeatedly against a single test set, your model leaks information about test noise—turning the test set into another training set.",
                    "Use <code>Train</code> (~70%) to fit weights, <code>Validation</code> (~15%) to select models/hyperparameters, and touch <code>Test</code> (~15%) strictly ONCE at the end."
                ],
                "key": "Touch the test set exactly once for unbiased final error estimation.",
                "stats": {},
            },
            {
                "name": "Data leakage",
                "tag": "PITFALL",
                "title": "Don't let the model peek at test statistics",
                "body": [
                    "Target leakage occurs in two sneaky ways: (1) including post-outcome columns (like <code>closing_tax_paid</code> when predicting listing price), and (2) fitting <code>StandardScaler</code> or mean imputers on the entire dataset before splitting.",
                    "In both cases, test distribution knowledge leaks upstream into training weights, inflating validation scores artificially."
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "An engineer computes mean and std across all 10,000 rows via StandardScaler().fit_transform(X), and THEN calls train_test_split(). What went wrong?",
                    "options": [
                        "Distribution leakage: test-set mean/variance leaked into training preprocessing transforms",
                        "Nothing—mean centering commutes across rows cleanly",
                        "It accidentally deletes missing columns",
                        "StandardScaler only supports categorical strings"
                    ],
                    "correct_index": 0,
                    "hint": "Rule of thumb: fit preprocessing transforms ONLY on training splits.",
                    "explanation": "Fitting scalers/imputers before splitting leaks test distribution statistics. Always wrap preprocessing inside Pipeline(StandardScaler(), Model) per training fold."
                },
                "key": "Always fit scalers, imputers, and encoders strictly inside the training fold using sklearn Pipelines.",
                "stats": {"leak": "Zero-leakage Pipeline"},
            },
            {
                "name": "Time split",
                "tag": "SYSTEM",
                "title": "Predict the future using strictly the past",
                "body": [
                    "Random shuffling fails whenever patterns evolve over time (housing inflation, user trends, seasonal shopping).",
                    "If random sampling puts November 2026 homes in Train and October 2026 homes in Validation, the model peaks into the future. Split chronologically or use <code>GroupKFold</code> when multiple rows belong to one user/property."
                ],
                "key": "Use time-based splits for temporal data and GroupKFold whenever rows share correlated entities.",
                "interview": "Mention entity leakage alongside time leakage: e.g., two chest X-rays from the same patient must never straddle train and test.",
                "stats": {},
            },
            {
                "name": "Baselines",
                "tag": "CONCEPT",
                "title": "Start with the simplest possible baseline prediction",
                "body": [
                    "Before coding neural networks or XGBoost, compute what a naive heuristic scores: predicting overall training mean (<code>RMSE = $95k</code>) or neighborhood median.",
                    "If your complex model struggles to beat a simple median or single-feature linear baseline, fix features and leakage before adding complexity."
                ],
                "key": "A baseline sets the minimum bar and exposes broken target pipelines on day one.",
                "stats": {"base": "$95k RMSE"},
            },
            {
                "name": "Comparison",
                "tag": "MATH",
                "title": "Verify the new model actually beats the baseline on Val",
                "body": [
                    "Compare validation error delta: Baseline <code>$95k RMSE</code> vs. Linear Model <code>$38k RMSE</code>—a clear 60% error reduction.",
                    "On small validation sets, check error across multiple seeds/resamples to ensure gains exceed random split variance."
                ],
                "key": "Quantify relative improvement against a concrete baseline rather than staring at raw loss in isolation.",
                "stats": {},
            },
            {
                "name": "Cross-Val",
                "tag": "SYSTEM",
                "title": "K-fold cross-validation stabilizes small-dataset estimates",
                "body": [
                    "When total rows <code>N</code> are limited (e.g., 500 medical records), a single 15% split leaves only 75 noisy examples.",
                    "<code>5-fold Cross-Validation</code> partitions data into 5 equal folds, training 5 models each holding out a different fold and averaging scores (<code>mean +/- std</code>)."
                ],
                "code": {
                    "language": "python",
                    "title": "leak_free_cv_pipeline.py",
                    "snippet": "from sklearn.model_selection import KFold, cross_val_score\nfrom sklearn.pipeline import make_pipeline\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.linear_model import Ridge\n\npipe = make_pipeline(StandardScaler(), Ridge(alpha=1.0))\nscores = -cross_val_score(pipe, X_train, y_train, cv=KFold(5, shuffle=True, random_state=42), scoring=\"neg_root_mean_squared_error\")\nprint(f\"5-fold CV RMSE: {scores.mean():.2f} +/- {scores.std():.2f}\")"
                },
                "key": "Cross-validation measures expected accuracy AND split variance across every sample.",
                "stats": {"cv": "5-fold"},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Build an evaluation protocol you can trust",
                "body": [
                    "Clean <code>X/y</code> -> time/group-safe split -> Pipeline preprocessing -> naive baseline -> K-fold validation -> one-time test check.",
                    "Next in Lesson `L007`, learn how MAE, RMSE, R², and residual diagnostic plots dissect why predictions miss."
                ],
                "key": "Model quality starts with split hygiene; better features cannot rescue a leaky benchmark.",
                "stats": {},
            },
        ],
    },
    "regression-metrics-and-diagnosis": {
        "summary": "Grade regression predictions with MAE, RMSE, R², and adjusted R², then diagnose failure modes using residual plots, leverage, and VIF.",
        "family": "scatter",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["mae", "MAE"], ["rmse", "RMSE"], ["r2", "R^2"], ["vif", "Max VIF"]],
        "prerequisite_slugs": ["linear-regression", "data-splits-and-baselines"],
        "related_slugs": ["vectors-and-matrices", "regularization-l1-l2-ridge-lasso"],
        "practical_applications": [
            "Picking loss/evaluation metrics aligned to asymmetric business costs vs outliers",
            "Diagnosing heteroscedasticity, non-linearity, and multicollinearity prior to feature engineering",
        ],
        "common_mistakes": [
            "Assuming high R^2 on training data proves causation or future accuracy—adding junk random columns keeps increasing unadjusted R^2",
            "Ignoring funnel-shaped residuals (heteroscedasticity) when predicting wide dynamic-range quantities like real estate prices",
        ],
        "learn": [
            ["How MAE and RMSE differ mathematically in handling outliers", 1],
            ["What R^2 measures relative to predicting the naive sample mean", 2],
            ["Why adjusted R^2 penalizes spurious uninformative feature columns", 3],
            ["How residual plots reveal curved non-linearity and fanning variance", 4],
            ["How high-leverage points and Cook's distance identify destabilizing outliers", 5],
            ["How multicollinearity / VIF inflates weight variance and hides true drivers", 6],
        ],
        "steps": [
            {
                "name": "Grading",
                "tag": "PROBLEM",
                "title": "How good is our regression model really?",
                "body": [
                    "A single number cannot capture every error behavior. Two models can share identical average error while behaving oppositely on mansions versus starter condos.",
                    "Regression diagnosis combines summary scores (<code>MAE</code>, <code>RMSE</code>, <code>R^2</code>) with visual inspection of residual geometry."
                ],
                "key": "Always pair scalar summary metrics with residual diagnostics.",
                "stats": {},
            },
            {
                "name": "MAE vs RMSE",
                "tag": "MATH",
                "title": "MAE vs. RMSE: median vs. variance-sensitive errors",
                "body": [
                    "<code>MAE = (1/N) * sum(|e_i|)</code> weights every dollar error linearly. <code>RMSE = sqrt((1/N) * sum(e_i^2))</code> weights big misses quadratically, so <code>RMSE &gt;= MAE</code> always.",
                    "Suppose 4 predictions miss by <code>$10k</code> and 1 misses by <code>$100k</code>: <code>MAE = $28k</code> while <code>RMSE = $46.5k</code>—a large <code>RMSE/MAE</code> gap immediately signals heavy outliers."
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "A model predicts home prices with MAE = $18k and RMSE = $62k across validation listings. What does that wide gap indicate?",
                    "options": [
                        "A small subset of predictions have very large error outliers (e.g., extreme misses)",
                        "All predictions have almost identical constant error around $40k",
                        "The model has zero variance",
                        "R^2 must be negative on the training set"
                    ],
                    "correct_index": 0,
                    "hint": "Squaring emphasizes rare extreme residuals much more strongly than averaging absolute values.",
                    "explanation": "When errors are uniform, RMSE ≈ MAE. A 3.4x RMSE/MAE ratio exposes skewed tail outliers driving squared error."
                },
                "key": "Use MAE for robustness against outliers (predicts conditional median); use RMSE when large misses are disproportionately costly.",
                "stats": {"mae": "$18k", "rmse": "$62k"},
            },
            {
                "name": "R-squared",
                "tag": "MATH",
                "title": "R² measures improvement over simply predicting mean(y)",
                "body": [
                    "Coefficient of determination <code>R^2 = 1 - SS_res / SS_tot</code> compares your model's squared residual sum against a constant mean baseline.",
                    "<code>R^2 = 0.85</code> means the model explains 85% of price variance; on validation/test splits, a terrible model can even score negative <code>R^2 &lt; 0</code>."
                ],
                "key": "R^2 normalizes squared error by target spread, making accuracy roughly comparable across scales.",
                "stats": {"r2": "0.85"},
            },
            {
                "name": "Adjusted R²",
                "tag": "MATH",
                "title": "Why unadjusted R² rises even when adding garbage noise",
                "body": [
                    "Adding any random feature column to OLS never increases training squared error—so training <code>R^2</code> creeps upward artificially with every added column.",
                    "<code>Adjusted R^2 = 1 - (1 - R^2) * (n - 1) / (n - p - 1)</code> penalizes extra parameters <code>p</code>, dropping if a column adds noise instead of genuine explanatory power."
                ],
                "key": "Never compare OLS models with differing feature counts using raw training R²; use validation loss or adjusted R².",
                "stats": {},
            },
            {
                "name": "Residual plots",
                "tag": "DIAGNOSIS",
                "title": "What residuals vs. fitted predictions reveal",
                "body": [
                    "Plot residuals <code>e_i</code> vertically against <code>y_hat_i</code> horizontally. Ideal errors look like a random horizontal cloud centered around <code>0</code>.",
                    "A U-shaped curve proves the true relationship is non-linear (needs quadratic/spline terms); a widening cone (<code>heteroscedasticity</code>) means percentage errors grow with house size—motivating predicting <code>log(price)</code>."
                ],
                "key": "Random cloud = clean fit; U-shape = missing curve features; fanning cone = heteroscedasticity (try log(y)).",
                "interview": "Heteroscedasticity preserves unbiased OLS weights but corrupts standard errors and confidence intervals unless Huber-White SEs or log transforms are used.",
                "stats": {},
            },
            {
                "name": "Leverage",
                "tag": "DIAGNOSIS",
                "title": "Spotting high-leverage outliers pulling the fitted slope",
                "body": [
                    "Points with extreme <code>x</code> values (e.g., an 18,000 sqft estate) possess high <code>leverage</code>—even moderate y-noise bends the slope toward them.",
                    "<code>Cook's distance</code> combines residual magnitude and leverage to flag single records that shift coefficients strongly when dropped."
                ],
                "key": "Audit high Cook's distance rows: they are either data-entry bugs or a distinct market segment needing separate modeling.",
                "stats": {},
            },
            {
                "name": "Collinearity",
                "tag": "PITFALL",
                "title": "When correlated features compete for credit (VIF)",
                "body": [
                    "Including both <code>size_sqft</code> and <code>size_sqm</code> creates multicollinearity: infinite pairs of <code>(w1, w2)</code> yield the same sum, making individual coefficients flip signs wildly.",
                    "Variance Inflation Factor <code>VIF_j = 1 / (1 - R_j^2)</code> regresses feature <code>j</code> on all others; <code>VIF &gt; 10</code> signals redundant collinearity."
                ],
                "key": "Collinearity hurts weight interpretability even if out-of-sample predictions look fine—drop duplicates or apply Ridge regularization.",
                "stats": {"vif": "2.4 (clean)"},
            },
            {
                "name": "Q-Q & Normality",
                "tag": "DIAGNOSIS",
                "title": "Do errors follow a bell curve (Q-Q plot check)?",
                "body": [
                    "A Quantile-Quantile (Q-Q) plot compares sorted residual quantiles against standard Gaussian quantiles along a diagonal line.",
                    "Heavy S-shaped tail bends indicate fat-tailed outlier noise where OLS p-values and prediction intervals will be overconfident."
                ],
                "code": {
                    "language": "python",
                    "title": "regression_diagnostics.py",
                    "snippet": "import numpy as np\n\ndef eval_regression(y_true, y_pred):\n    err = y_true - y_pred\n    mae = np.mean(np.abs(err))\n    rmse = np.sqrt(np.mean(err ** 2))\n    r2 = 1.0 - np.sum(err ** 2) / np.sum((y_true - np.mean(y_true)) ** 2)\n    return {\"mae\": round(float(mae), 2), \"rmse\": round(float(rmse), 2), \"r2\": round(float(r2), 4)}"
                },
                "key": "Gaussian errors support reliable confidence bounds; skewed tails call for target transforms or quantile regression.",
                "stats": {},
            },
            {
                "name": "Bias-Variance",
                "tag": "CONCEPT",
                "title": "Diagnosing underfitting (bias) vs overfitting (variance)",
                "body": [
                    "High train error + high val error -> <code>underfitting</code> (high bias: add non-linear features or richer model).",
                    "Low train error + high val error -> <code>overfitting</code> (high variance: gather data, drop redundant features, or add L1/L2 regularization)."
                ],
                "key": "Compare Train and Val gaps first—fixing underfitting vs overfitting requires opposite remedies.",
                "stats": {},
            },
            {
                "name": "Health check",
                "tag": "RECAP",
                "title": "Complete regression model health checklist",
                "body": [
                    "Check RMSE vs MAE -> R² -> residual curve/fanning -> Cook's distance -> VIF collinearity -> bias/variance train-val gap.",
                    "When overfitting variance appears, advance immediately to Regularization (`L008`)."
                ],
                "key": "Systematic residual inspection catches model flaws long before production complaints arrive.",
                "stats": {},
            },
        ],
    },
    "regularization-l1-l2-ridge-lasso": {
        "summary": "Prevent overfitting and tame huge weights using Ridge (L2), Lasso (L1), and ElasticNet penalties with proper scaling and cross-validation.",
        "family": "scatter",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["l2", "Ridge (L2)"], ["l1", "Lasso (L1)"], ["lam", "Lambda"], ["nz", "Sparsity"]],
        "prerequisite_slugs": ["linear-regression", "regression-metrics-and-diagnosis"],
        "related_slugs": ["vectors-and-matrices", "data-splits-and-baselines", "regression-metrics-and-diagnosis"],
        "practical_applications": [
            "High-dimensional genomic, financial factor, and sparse NLP linear classifiers",
            "Stabilizing correlated tabular features in healthcare and pricing models",
        ],
        "common_mistakes": [
            "Forgetting to standardize features before applying Ridge/Lasso so unit scale dictates penalty size",
            "Regularizing the intercept/bias term b, forcing predictions unfairly toward zero",
        ],
        "learn": [
            ["Why flexible models memorize noise via opposing huge weights", 1],
            ["How adding a weight norm penalty trades small bias for large variance reduction", 2],
            ["How Ridge (L2) shrinks collinear weights proportionally toward zero", 3],
            ["Why Lasso (L1) diamond geometry snaps redundant weights to exact zero", 4],
            ["When ElasticNet combines L1 sparsity and L2 grouped shrinkage", 5],
            ["Why feature scaling and cross-validation must wrap regularization", 7],
        ],
        "steps": [
            {
                "name": "Overfitting",
                "tag": "PROBLEM",
                "title": "When perfect training fit destroys test generalization",
                "body": [
                    "Given noisy observations and correlated features, unregularized OLS can explode opposing coefficients (<code>w1 = +950, w2 = -948</code>) purely to chase noise wiggles.",
                    "Training error drops near zero while validation error spikes wildly."
                ],
                "key": "Large cancelling weights are a classic fingerprint of high-variance overfitting.",
                "stats": {"l2": "Off"},
            },
            {
                "name": "Penalty idea",
                "tag": "CONCEPT",
                "title": "Make large weights expensive inside the loss",
                "body": [
                    "Minimize <code>Loss = MSE(w, b) + lambda * Penalty(w)</code>. Crucially, leave bias <code>b</code> unpenalized so predictions can center freely around target averages.",
                    "Hyperparameter <code>lambda &gt;= 0</code> controls the bias-variance knob."
                ],
                "key": "Never penalize intercept b; regularize only feature weights w.",
                "stats": {"lam": "0.1 -> 10"},
            },
            {
                "name": "Ridge (L2)",
                "tag": "MATH",
                "title": "Ridge shrinks weights smoothly via squared L2 norm",
                "body": [
                    "Ridge minimizes <code>MSE + lambda * sum(w_j^2)</code>, producing closed-form <code>w* = (X^T X + lambda * I)^(-1) X^T y</code>.",
                    "Adding <code>lambda * I</code> to the diagonal guarantees invertibility even under exact multicollinearity, splitting credit evenly across correlated predictors."
                ],
                "key": "Ridge pulls all weights smoothly toward zero (without forcing exact zeros) and stabilizes correlated predictors.",
                "stats": {"l2": "Dense small w"},
            },
            {
                "name": "Lasso (L1)",
                "tag": "MATH",
                "title": "Lasso sets unnecessary weights to exact zero",
                "body": [
                    "Lasso minimizes <code>MSE + lambda * sum(|w_j|)</code>. Its diamond L1 ball has sharp corners resting directly on coordinate axes.",
                    "As MSE contours expand, they strike axis corners cleanly, zeroing irrelevant columns automatically."
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "You have 1,000 noisy features where only 12 truly drive house price, and want automatic feature selection cleanly discarding junk columns. Which helps most?",
                    "options": [
                        "Lasso (L1), because its axis-aligned diamond corners snap weak weights to exact zero",
                        "OLS with lambda = 0 to maximize training R^2",
                        "Penalizing only bias b while leaving weights w unconstrained",
                        "Increasing batch size without changing the objective"
                    ],
                    "correct_index": 0,
                    "hint": "Recall the geometric difference between a smooth L2 sphere and sharp L1 diamond corners.",
                    "explanation": "L1 penalty exerts constant shrinkage right down to zero, snapping weak weights cleanly off for sparse feature selection."
                },
                "key": "Lasso performs embedded feature selection by yielding sparse weight vectors.",
                "stats": {"l1": "Sparse", "nz": "Top 12 kept"},
            },
            {
                "name": "ElasticNet",
                "tag": "VARIANT",
                "title": "ElasticNet: get both L1 sparsity and L2 group stability",
                "body": [
                    "If two genuinely useful features are 99% correlated, pure Lasso often drops one arbitrarily.",
                    "ElasticNet uses <code>lambda * (alpha * ||w||_1 + (1 - alpha)/2 * ||w||_2^2)</code>—keeping correlated groups together while still zeroing noise."
                ],
                "key": "Use ElasticNet when wide tabular/text data mixes sparsity with correlated feature groups.",
                "stats": {},
            },
            {
                "name": "Weight paths",
                "tag": "CONCEPT",
                "title": "Watching weight paths shrink as lambda increases",
                "body": [
                    "Tracing weights as <code>lambda</code> sweeps on a log scale (<code>0.001 -> 1000</code>) reveals a regularization path.",
                    "L2 curves decay exponentially together; L1 paths drop sequentially to zero one feature at a time."
                ],
                "key": "Regularization paths reveal which predictors survive under tight simplicity budgets.",
                "stats": {},
            },
            {
                "name": "Code idea",
                "tag": "CODE",
                "title": "Tuning lambda cleanly with cross-validation",
                "body": [
                    "Choose <code>lambda</code> using held-out CV across log-spaced grids—never pick <code>lambda</code> on training error (which always prefers <code>lambda = 0</code>).",
                    "In scikit-learn, <code>RidgeCV</code> and <code>LassoCV</code> wrap grid selection automatically inside a leak-free Pipeline."
                ],
                "code": {
                    "language": "python",
                    "title": "regularized_cv_pipeline.py",
                    "snippet": "from sklearn.pipeline import make_pipeline\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.linear_model import RidgeCV, LassoCV\n\nridge = make_pipeline(StandardScaler(), RidgeCV(alphas=[0.01, 0.1, 1.0, 10.0]))\nlasso = make_pipeline(StandardScaler(), LassoCV(cv=5, random_state=42))\nridge.fit(X_train, y_train)\nlasso.fit(X_train, y_train)"
                },
                "key": "Always tune regularization strength via CV inside a Pipeline wrapping StandardScaler.",
                "stats": {},
            },
            {
                "name": "Fair scaling",
                "tag": "PITFALL",
                "title": "Give every feature a fair chance via standardization",
                "body": [
                    "Measuring area in square feet vs acres changes <code>w_j</code> by 43,560x—so unscaled <code>w_j^2</code> would crush large-unit weights unfairly.",
                    "Z-score standardization puts every column at mean 0, variance 1 inside every training fold before applying penalties."
                ],
                "key": "Regularization assumes comparable feature units—skipping scaling invalidates L1/L2 comparisons.",
                "stats": {},
            },
            {
                "name": "Bayesian prior",
                "tag": "MATH",
                "title": "Regularization equals a Bayesian prior belief over weights",
                "body": [
                    "Through MAP inference, L2 regularization mathematically equals placing a <code>Gaussian N(0, sigma^2)</code> prior on weights (pulling weights smoothly toward zero).",
                    "L1 regularization corresponds to a sharper-peaked <code>Laplace(0, b)</code> prior centered at zero."
                ],
                "interview": "Connect Ridge <-> Gaussian MAP prior and Lasso <-> Laplace MAP prior in ML theory interviews.",
                "key": "Penalties and priors are dual viewpoints of expressing belief that simple small weights are more plausible.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "A simpler constrained model generalizes better",
                "body": [
                    "You now master the complete Regression Basics sequence: vectors -> linear fit -> clean splits -> diagnostics -> L1/L2 regularization.",
                    "Next in Chapter `1.2`, explore the statistical & Bayesian probability foundations behind ML loss functions and A/B experiments."
                ],
                "key": "Standardize -> Regularize (L2/L1/ElasticNet) -> Tune lambda by CV -> Verify held-out generalization.",
                "stats": {},
            },
        ],
    },
}
