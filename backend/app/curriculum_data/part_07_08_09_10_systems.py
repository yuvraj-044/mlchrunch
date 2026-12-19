"""Lessons L079-L092: Part 7 Inference Engineering + Part 8 CUDA/Triton + Part 9 Compilers + Part 10 AI Safety."""

LESSONS_PART_07_08_09_10: dict[str, dict] = {
    "latency-throughput-and-the-roofline": {
        "summary": "Diagnose LLM serving bottlenecks via GPU Roofline arithmetic intensity, Prefill (compute-bound TTFT) vs Decode (bandwidth-bound TPOT), and continuous batching math.",
        "family": "gpu",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["knee", "H100 Ridge"], ["pre", "Prefill Compute"], ["dec", "Decode BW"], ["batch", "Batch Slope"]],
        "prerequisite_slugs": ["the-transformer-block", "efficient-attention-flash-gqa"],
        "related_slugs": ["kv-cache-paging-batching-and-scheduling", "cuda-basics", "decode-kernels-and-fusion"],
        "practical_applications": [
            "Calculating theoretical max tokens/sec on A100/H100 clusters before renting serving nodes",
            "Balancing TTFT responsiveness against overall cost per million generated tokens",
        ],
        "common_mistakes": [
            "Sizing decode GPUs strictly by Peak TFLOPs rather than HBM Memory Bandwidth (TB/s)!",
            "Measuring mean latency rather than TTFT p99 and inter-token TPOT p99 under realistic concurrency",
        ],
        "learn": [
            ["Distinguish single-user token Latency (TTFT / TPOT) vs cluster Throughput (tok/s)", 1],
            ["Contrast Prefill prompt saturation against sequential Decode steps", 2],
            ["Compute Arithmetic Intensity = FLOPs / Bytes Moved", 3],
            ["Locate hardware compute-bound vs memory-bandwidth-bound knees cleanly on a Roofline", 4],
            ["Calculate batch=1 70B Decode bytes math proving severe HBM starvation", 5],
            ["Climb the Roofline bandwidth slope cleanly for free by batching concurrent requests", 6],
        ],
        "steps": [
            {
                "name": "Lat vs Tput",
                "tag": "CONCEPT",
                "title": "Latency serves one user fast; Throughput fills the GPU economically",
                "body": [
                    "Stream responsiveness splits into <code>TTFT</code> (Time To First Token) + <code>TPOT</code> (Time Per Output Token, e.g. 25 ms/tok). Meanwhile serving economics tracks total tokens/sec across concurrent users cleanly!"
                ],
                "key": "Optimize both user-facing p99 latencies and cluster-wide GPU tokens/$ cleanly.",
                "stats": {},
            },
            {
                "name": "Prefill vs Decode",
                "tag": "SYSTEM",
                "title": "Two opposite LLM phases: compute-hungry Prefill vs starving Decode",
                "body": [
                    "<code>Prefill</code> processes 2,000 prompt tokens simultaneously in one giant GEMM -> hardware compute saturated cleanly! <code>Decode</code> predicts strictly 1 new token per sequence -> multiplying giant weights by 1 lonely vector!"
                ],
                "key": "Prefill is compute-bound (FLOPs); small-batch Decode is memory-bandwidth-bound (HBM GB/s)!",
                "stats": {"pre": "Compute-bound", "dec": "HBM BW-bound"},
            },
            {
                "name": "Intensity",
                "tag": "MATH",
                "title": "Arithmetic Intensity (AI) = Total FLOPs / Total Bytes Read+Written",
                "body": [
                    "An H100 delivers <code>~989 BF16 TFLOP/s</code> and <code>3.35 TB/s</code> HBM bandwidth -> ridge point knee <code>989 / 3.35 ≈ 295 FLOP/byte</code>! Below 295 FLOP/byte, Tensor Cores sit starved waiting on memory wires!"
                ],
                "key": "Every byte transferred across HBM MUST fund ~300 FLOPs to saturate H100 Tensor Cores.",
                "stats": {"knee": "~295 FLOP/B (H100)"},
            },
            {
                "name": "Roofline plot",
                "tag": "SYSTEM",
                "title": "The Roofline model exposes exact ceiling: sloped BW wall vs flat FLOP roof",
                "body": [
                    "Plot Log Arithmetic Intensity vs Log FLOP/s: climbing left rises strictly along sloped HBM bandwidth ceiling until hitting the flat compute roof cleanly!"
                ],
                "key": "Optimizations in memory-bound regimes ONLY speed up ops if reducing bytes transferred; extra FLOPs inside SRAM come completely free!",
                "stats": {},
            },
            {
                "name": "Batch=1 bytes",
                "tag": "MATH",
                "title": "Decode at Batch=1: read 140 GB weights just for 1 lonely token!",
                "body": [
                    "For 70B BF16 weights (<code>140 GB</code>), emitting 1 token executes <code>2 * 70B = 140G FLOPs</code> while streaming <code>140 GB</code> -> Arithmetic Intensity = <code>1 FLOP/byte</code> (using 0.3% of H100 FLOP capacity cleanly; max speed <code>3.35 TB/s / 140 GB ≈ 24 tok/s</code>)!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "A dense 70B BF16 LLM (140 GB weights) runs batch_size = 1 autoregressive decode on a GPU with 3.35 TB/s HBM bandwidth and 989 TFLOP/s compute. Roughly what hardware limit caps single-user tok/s?",
                    "options": [
                        "HBM memory bandwidth (~3,350 GB/s / 140 GB ≈ 24 tok/s) because batch=1 reads ALL 140 GB of weights cleanly per single emitted token (~1 FLOP/byte)",
                        "Peak 989 TFLOP/s Tensor Core compute (~7,000 tok/s!)",
                        "Tokenizer BPE speed",
                        "PCIe disk swap latency"
                    ],
                    "correct_index": 0,
                    "hint": "Each BF16 weight = 2 bytes moved for strictly 2 FLOPs (1 mul + 1 add) -> AI = 1 FLOP/B!",
                    "explanation": "With AI = 1 FLOP/byte far below the ~295 ridge point, Tensor Cores wait 99.6% idle on weight HBM streaming!"
                },
                "key": "Every single token at batch=1 streams ALL weights from HBM—making bandwidth TB/s king cleanly.",
                "stats": {},
            },
            {
                "name": "Batching free",
                "tag": "SYSTEM",
                "title": "Batching 64 users reads those EXACT 140 GB weights ONCE -> climbs Roofline free!",
                "body": [
                    "Weights read once into Tensor Core accumulators serve <code>64 concurrent users</code> simultaneously—multiplying throughput 64x with almost identical per-step decode latency until KV cache bandwidth takes over!"
                ],
                "key": "Continuous request batching climbs the Roofline slope directly into high throughput.",
                "stats": {"batch": "Weight reuse xB"},
            },
            {
                "name": "KV bends curve",
                "tag": "PITFALL",
                "title": "Wait—each batch user adds its own distinct unshared KV Cache reads!",
                "body": [
                    "Unlike shared linear weights, Attention loads EVERY request's unique past KV cache from HBM cleanly! At large context/batch, linear weight reuse saturates while growing KV reads drag the curve down cleanly (why GQA, MLA, and PagedAttention save throughput!)."
                ],
                "key": "Batching scales weight reads; GQA + KV quantization + PagedAttention cure KV bandwidth bloat cleanly.",
                "stats": {},
            },
            {
                "name": "Prefill TTFT",
                "tag": "SYSTEM",
                "title": "Long prompts saturate Compute FLOPs directly driving TTFT latency",
                "body": [
                    "Sending a 100k-token repo executes quadratic attention + massive MLP FLOPs—scaling Time To First Token directly with prompt tokens cleanly (solved by Prefix Caching + Chunked Prefill + Disaggregation!)."
                ],
                "code": {
                    "language": "python",
                    "title": "roofline_math.py",
                    "snippet": "def decode_step_bound(params_b: float, bytes_per_p: int, kv_gb: float, hbm_tb_s: float) -> float:\n    total_bytes_gb = params_b * bytes_per_p + kv_gb\n    return (hbm_tb_s * 1000.0) / total_bytes_gb  # max tokens/sec at small batch"
                },
                "key": "TTFT reflects Prefill compute FLOPs + queueing wait; TPOT reflects Decode HBM bytes!",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Roofline serving intuition in 3 sentences",
                "body": [
                    "Know your GPU's ridge point (H100 ~295 FLOP/byte) -> batch requests to share weight reads -> shrink KV bytes per user cleanly -> measure TTFT & TPOT separately cleanly!"
                ],
                "key": "Roofline thinking predicts immediately whether an optimization will help or yield 0% speedup.",
                "stats": {},
            },
        ],
    },
    "kv-cache-paging-batching-and-scheduling": {
        "summary": "Scale serving concurrency 4x–10x via PagedAttention non-contiguous KV virtual blocks, copy-on-write prefix caching, continuous iteration batching, and chunked prefill.",
        "family": "pipeline",
        "view_box": "0 0 920 520",
        "mobile_view_box": "0 0 400 472",
        "legend": [["var(--vio)", "request & prefix cache"], ["var(--ok)", "virtual KV block table"], ["var(--acc)", "continuous scheduler"]],
        "chips": [["kv", "KV / Token"], ["page", "PagedAttn"], ["batch", "Continuous Sched"], ["pre", "Chunk Prefill"]],
        "prerequisite_slugs": ["latency-throughput-and-the-roofline", "efficient-attention-flash-gqa"],
        "related_slugs": ["speculative-decoding", "parallelism-and-disaggregation", "serving-operations-and-mlops"],
        "practical_applications": [
            "Modern serving stacks inside vLLM, SGLang, TensorRT-LLM powering production chat endpoints",
            "Automatic copy-on-write KV cache sharing across multi-turn chats and shared long system prompts",
        ],
        "common_mistakes": [
            "Pre-allocating contiguous max_seq_len KV slabs per request -> wasting >60% GPU VRAM cleanly to fragmentation!",
            "Batching raw requests statically so fast 10-token answers sit trapped waiting behind a 2,000-token essay!",
        ],
        "learn": [
            ["Calculate exact per-token KV cache footprint cleanly across layers & GQA heads", 1],
            ["Expose internal/external fragmentation waste inside naive contiguous KV slabs", 2],
            ["Map virtual KV logical pages cleanly to physical non-contiguous VRAM blocks (PagedAttention)", 3],
            ["Share identical system prompt blocks zero-copy via Radix/Prefix Copy-on-Write", 4],
            ["Replace wasteful static batching cleanly with Continuous Iteration-Level Batching", 5],
            ["Eliminate decode hiccups during huge prompts cleanly via Chunked Prefill", 7],
        ],
        "steps": [
            {
                "name": "KV cost",
                "tag": "MATH",
                "title": "Calculate what ONE single cached token costs in GPU RAM",
                "body": [
                    "Per token: <code>2 (K+V) * L_layers * H_kv_heads * d_head * 2 bytes (BF16)</code>. Even with GQA-8 on 70B (<code>L=80, H_kv=8, d_head=128</code>), 1 token costs <code>~327 KB</code> -> a 32k session eats <code>~10.5 GB</code> KV cache per user!"
                ],
                "key": "GQA and MLA exist specifically because KV cache grows linearly per concurrent context cleanly.",
                "stats": {"kv": "2*L*H_kv*d*2B"},
            },
            {
                "name": "Slab waste",
                "tag": "PITFALL",
                "title": "Pre-allocating contiguous max-length buffers wastes 60–80% VRAM!",
                "body": [
                    "Because output length is unknown upfront, reserving contiguous <code>8,192</code> slots for every request leaves huge unused dark slots whenever chats finish at 300 tokens—strangling batch capacity!"
                ],
                "key": "Contiguous tensors force massive upfront over-reservation fragmentation.",
                "stats": {},
            },
            {
                "name": "PagedAttention",
                "tag": "SYSTEM",
                "title": "PagedAttention borrows OS Virtual Memory paging cleanly for KV blocks!",
                "body": [
                    "Split KV storage cleanly into tiny fixed <code>16-token physical pages</code> anywhere in VRAM! A lightweight per-request <code>Block Table</code> maps logical sequence offsets onto non-contiguous physical pages—allocated on-demand as tokens generate, shrinking KV waste below <code>&lt; 4%</code>!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "What core operating-system insight does vLLM's PagedAttention apply to LLM KV caching?",
                    "options": [
                        "Virtual-to-physical non-contiguous fixed-size block paging, letting requests allocate tiny 16-token KV pages dynamically without contiguous pre-reservation waste",
                        "Compressing attention weights down cleanly to 1-bit binary",
                        "Moving all model weights onto SSD NVMe during every decode step",
                        "Running Python GIL locks across GPU warps cleanly"
                    ],
                    "correct_index": 0,
                    "hint": "Think how Linux virtual memory maps contiguous process memory onto fragmented physical RAM pages cleanly!",
                    "explanation": "Fixed small physical KV blocks eliminate internal/external fragmentation and enable zero-copy Copy-on-Write prefix sharing across concurrent chats."
                },
                "key": "Near-zero memory fragmentation multiplies maximum concurrent batch size 3x–4x directly cleanly!",
                "stats": {"page": "<4% KV waste"},
            },
            {
                "name": "Prefix Cache",
                "tag": "SYSTEM",
                "title": "Prefix Caching & RadixAttention share system/few-shot prompts zero-copy!",
                "body": [
                    "If 50 users send the same 10,000-token system prompt + codebase doc cleanly, hash each prefix block cleanly: point all 50 requests' Block Tables directly at the SAME read-only physical KV pages (Copy-on-Write only on diverging suffix tokens)!"
                ],
                "key": "Prefix caching cuts TTFT 5x–10x on multi-turn chats, agents, and shared RAG prompts cleanly.",
                "stats": {},
            },
            {
                "name": "Static fail",
                "tag": "PITFALL",
                "title": "Static batching forces fast chats to sit idle behind the longest completion",
                "body": [
                    "In rigid static batch=8, if Request 1 ends cleanly at token 12 while Request 8 streams to token 1,500, Slot 1 sits dead wasting GPU cycles for 1,488 iterations!"
                ],
                "key": "Request lengths vary wildly in production—static batch synchronization wastes huge compute.",
                "stats": {},
            },
            {
                "name": "Continuous batch",
                "tag": "SYSTEM",
                "title": "Continuous (Iteration-Level) Batching evicts finished chats & slots new ones EVERY step!",
                "body": [
                    "Scheduler steps ONCE per generated token: immediately frees completed Request 1's physical KV pages cleanly and inserts waiting Request 9 straight into the batch on the very next decode iteration!"
                ],
                "key": "Continuous batching keeps batch occupancy packed cleanly regardless of asymmetric reply lengths.",
                "stats": {"batch": "Per-token refill"},
            },
            {
                "name": "Chunked prefill",
                "tag": "SYSTEM",
                "title": "Chunked Prefill prevents giant 32k new prompts from freezing live streams!",
                "body": [
                    "If a massive 32k prompt arrives mid-decode cleanly, running the entire prefill monolithically stalls every active chat user's TPOT for seconds! Slice big prefills cleanly into small 512-token chunks piggybacking smoothly inside ongoing decode batches!"
                ],
                "key": "Bounded per-step token budgets keep TPOT buttery-smooth even during bursty long-prompt arrivals.",
                "stats": {"pre": "512-tok slices"},
            },
            {
                "name": "Preemption",
                "tag": "CODE",
                "title": "Scheduler loop & graceful KV preemption under sudden load spikes",
                "body": [
                    "When sudden long generations consume 100% physical blocks, pause lower-priority newest arrivals (swapping blocks out cleanly or recomputing fast on resume) cleanly instead of crashing OOM!"
                ],
                "code": {
                    "language": "python",
                    "title": "kv_bytes_estimator.py",
                    "snippet": "def kv_cache_bytes_per_token(n_layers: int, n_kv_heads: int, d_head: int, dtype_bytes: int = 2) -> int:\n    return 2 * n_layers * n_kv_heads * d_head * dtype_bytes\n\n# Llama-3-8B (L=32, kv_heads=8, d_head=128, BF16=2B) -> 131,072 bytes = 128 KB/token\nprint(kv_cache_bytes_per_token(32, 8, 128, 2))"
                },
                "key": "Healthy schedulers balance FIFO fairness, cache affinity, and bounded preemption overhead cleanly.",
                "stats": {},
            },
            {
                "name": "Payoff",
                "tag": "CONCEPT",
                "title": "PagedAttention + Continuous Batching + Chunked Prefill unlock 5–10x concurrency",
                "body": [
                    "Serving identical models cleanly on identical hardware jumps from 10 concurrent chats up to 80+ high-SLO concurrent streams!"
                ],
                "key": "Systems orchestration often matters as much as raw model architecture cleanly.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Modern LLM engine core checklist",
                "body": [
                    "Virtual Paged KV Blocks -> CoW Prefix Cache -> Continuous Iteration Scheduler -> Chunked Prefill."
                ],
                "key": "Every production vLLM/SGLang stack builds cleanly directly on these four primitives.",
                "stats": {},
            },
        ],
    },
    "speculative-decoding": {
        "summary": "Break single-token autoregressive memory-bandwidth limits cleanly via draft-verify Speculative Decoding, exact rejection verification, Medusa/EAGLE tree drafts, and break-even economics.",
        "family": "pipeline",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["draft", "Fast Draft k"], ["lossless", "Exact Dist"], ["acc", "Accept alpha"], ["tree", "Tree Verify"]],
        "prerequisite_slugs": ["latency-throughput-and-the-roofline", "decoding-and-sampling"],
        "related_slugs": ["kv-cache-paging-batching-and-scheduling", "quantization", "serving-at-deepseek-scale"],
        "practical_applications": [
            "Doubling/tripling latency-critical coding autocomplete & chat decode speeds cleanly with ZERO quality loss",
            "N-gram / prompt-lookup exact matching on agentic code diffs and RAG edits (90%+ free acceptance!)",
        ],
        "common_mistakes": [
            "Running speculative decoding under giant saturated batch=256 where GPU compute is ALREADY saturated (wasting extra target verify FLOPs!)",
            "Accepting greedy argmax matches blindly cleanly under T>0 sampling -> breaking exact target distribution!",
        ],
        "learn": [
            ["Explain why batch=1/small-batch verification of k tokens costs almost the same as 1 token!", 1],
            ["Apply lossless stochastic rejection sampling + residual adjustment cleanly", 2],
            ["Prove exact mathematical equivalence between speculative and raw target sampling", 3],
            ["Model expected accepted tokens per cycle analytically from draft rate alpha", 4],
            ["Select k and compare tiny draft models, prompt-lookup, EAGLE, and MTP heads", 5],
            ["Verify parallel branching token trees cleanly via tree-attention masks", 7],
        ],
        "steps": [
            {
                "name": "Draft + Verify",
                "tag": "CONCEPT",
                "title": "Draft k tokens cheaply, verify ALL k+1 positions simultaneously in 1 big forward pass!",
                "body": [
                    "Remember (`L079`): at small batches, streaming 140 GB weights takes ~identical wall time whether computing 1 token or 6 tokens in parallel! Let a tiny fast 1B drafter (or free MTP head) propose <code>k = 4</code> boilerplate tokens -> verify all <code>k</code> in ONE parallel target forward pass!"
                ],
                "key": "Exploit free surplus Tensor Core compute during memory-bound small-batch decoding cleanly.",
                "stats": {"draft": "1 big pass = k toks"},
            },
            {
                "name": "Accept prefix",
                "tag": "MATH",
                "title": "Accept matching prefix tokens cleanly; fix first divergence immediately",
                "body": [
                    "Walk left-to-right across proposed draft tokens: accept token cleanly with probability <code>min(1, p_target / q_draft)</code>! The moment one fails rejection, sample a corrected token cleanly from residual difference <code>norm(max(0, p_target - q_draft))</code>—emitting up to <code>k+1</code> verified tokens cleanly per target step!"
                ],
                "key": "Even when 100% drafts get rejected, the residual step STILL guarantees at least 1 valid target token forward!",
                "stats": {},
            },
            {
                "name": "Exact equivalence",
                "tag": "MATH",
                "title": "Why output probability equals the target LLM 100% EXACTLY (lossless!)",
                "body": [
                    "Algebraically summing acceptance path <code>min(q, p)</code> + normalized rejection residual recovers exact target probability <code>p(x)</code> cleanly for EVERY token in the vocabulary!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does standard Speculative Decoding preserve the EXACT mathematical probability distribution of the giant target LLM rather than producing approximate quality?",
                    "options": [
                        "Modified rejection sampling accepts drafts with prob min(1, p_target / q_draft) and falls back cleanly on rejection to normalized max(0, p_target - q_draft), summing identically to p_target",
                        "It fine-tunes the draft model live cleanly on every request",
                        "It switches decoding cleanly to T = 0 greedy everywhere",
                        "Target verification ignores draft probabilities completely"
                    ],
                    "correct_index": 0,
                    "hint": "Check total prob of emitting x = q(x)*min(1, p(x)/q(x)) + (reject_mass)*residual(x)!",
                    "explanation": "Leviathan et al. proved min(q, p) + (p - min(q, p)) simplifies identically to exact p_target cleanly—zero quality degradation!"
                },
                "key": "Speculative decoding trades idle compute FLOPs cleanly for lossless latency wins.",
                "stats": {"lossless": "100% Exact p_target"},
            },
            {
                "name": "Expected yield",
                "tag": "MATH",
                "title": "Expected tokens per verify step: (1 - alpha^(k+1)) / (1 - alpha)",
                "body": [
                    "With acceptance rate <code>alpha = 0.80</code> and draft length <code>k = 5</code>, geometric series yields <code>(1 - 0.8^6) / 0.2 ≈ 3.7 verified tokens</code> per slow target call—typically 2–3x wall-clock speedup on code & structured chat!"
                ],
                "key": "High acceptance domains (code, JSON, summarization, edits) skyrocket speedup cleanly.",
                "stats": {"acc": "alpha=0.8 -> 3.7x"},
            },
            {
                "name": "Pick k wisely",
                "tag": "SYSTEM",
                "title": "Draft steps aren't zero cost—balance k cleanly",
                "body": [
                    "Running draft k times takes <code>k * t_draft</code> wall time! Increasing k too large wastes draft cycles cleanly once prefix breaks around step 3; typically <code>k = 3..6</code> or adaptive threshold stopping peaks cleanly."
                ],
                "key": "Stop drafting mid-burst cleanly whenever draft confidence falls below calibration floor.",
                "stats": {},
            },
            {
                "name": "Draft sources",
                "tag": "VARIANT",
                "title": "Where drafts come from: tiny model, N-gram prompt lookup, EAGLE, MTP!",
                "body": [
                    "Compare: (1) Same-tokenizer tiny 0.5B model; (2) <code>Prompt Lookup</code> (zero-FLOP exact substring matching on editing/RAG prompts!); (3) <code>EAGLE / DeepSeek MTP</code> ultra-light heads reusing target's own rich final hidden features!"
                ],
                "code": {
                    "language": "python",
                    "title": "speculative_accept_rule.py",
                    "snippet": "import torch\n\ndef spec_verify_step(p_tgt, q_draft, draft_tok):\n    pt = p_tgt[draft_tok]\n    qd = q_draft[draft_tok].clamp(min=1e-12)\n    if torch.rand(()) < torch.minimum(torch.tensor(1.0), pt / qd):\n        return int(draft_tok), True\n    residual = torch.clamp(p_tgt - q_draft, min=0.0)\n    residual = residual / residual.sum()\n    return int(torch.multinomial(residual, 1).item()), False"
                },
                "key": "EAGLE/MTP heads share target representations cleanly and avoid maintaining separate drafter KV servers!",
                "stats": {},
            },
            {
                "name": "Tree verify",
                "tag": "SYSTEM",
                "title": "Tree Speculative Attention verifies branching candidate guesses at once!",
                "body": [
                    "If the drafter splits <code>50/50</code> at token 2, flatten top branching candidates into one packed prompt verified together in 1 forward pass via a custom tree-topology attention mask!"
                ],
                "key": "Tree verification lifts effective acceptance rate smoothly cleanly without serial retries.",
                "stats": {"tree": "Parallel tree mask"},
            },
            {
                "name": "When it hurts",
                "tag": "PITFALL",
                "title": "When speculation backfires: giant high-utilization serving batches!",
                "body": [
                    "Speculative decoding ONLY wins cleanly when surplus Tensor Core headroom sits unused! Once continuous batch sizes saturate <code>batch &gt; 64..128</code> near the Roofline compute ceiling, verifying <code>k</code> extra candidate tokens per request pushes latency UP rather than down cleanly!"
                ],
                "key": "Always gate speculation dynamically off when live batch sizes hit the compute-bound knee!",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Speculative decoding summary cleanly",
                "body": [
                    "Small-batch idle FLOPs + cheap drafter (EAGLE/MTP/prompt) + lossless min(1, p/q) verify -> 2–3x latency speedup cleanly!"
                ],
                "key": "Speculation wins interactive low-batch latency; quantization (`L082`) shrinks memory bytes across ALL batch sizes cleanly!",
                "stats": {},
            },
        ],
    },
    "quantization": {
        "summary": "Slash LLM RAM & HBM weight reads via FP8, INT8, and INT4 quantization: affine scale grids, outlier channels (SmoothQuant/AWQ), calibration, KV cache compression, and QAT.",
        "family": "gpu",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["dtype", "FP8 / INT4"], ["scale", "Group Scale"], ["out", "AWQ / Smooth"], ["kvq", "FP8 KV Cache"]],
        "prerequisite_slugs": ["latency-throughput-and-the-roofline", "distillation-pruning-and-numerical-stability"],
        "related_slugs": ["speculative-decoding", "decode-kernels-and-fusion", "serving-at-deepseek-scale"],
        "practical_applications": [
            "Fitting 70B models comfortably on a single 48GB GPU cleanly via AWQ / GPTQ / GGUF W4A16",
            "Doubling H100/B200 throughput via native FP8 Tensor Core GEMMs cleanly",
        ],
        "common_mistakes": [
            "Using one coarse per-tensor quantization scale across giant matrices -> a single 100x outlier destroys resolution for 99.9% of weights!",
            "Expecting W4A16 weight-only quantization to speed up huge compute-bound batch=256 prefill cleanly (it speeds up decode HBM reads, NOT Tensor Core compute unless using W8A8 / FP8!)",
        ],
        "learn": [
            ["Connect decode HBM bandwidth directly to bytes-per-weight compression", 1],
            ["Compare BF16, FP8 (E4M3), INT8, and INT4 ranges and hardware support cleanly", 2],
            ["Compute affine symmetric/asymmetric grid scaling and zero-point rounding", 3],
            ["Solve extreme activation outlier distortion via fine group scaling & SmoothQuant/AWQ", 4],
            ["Contrast HBM-bandwidth W4A16 dequant gains vs W8A8/FP8 Tensor Core compute gains", 6],
            ["Quantize KV cache cleanly to FP8/INT4 alongside QAT for ultra-low bits", 7],
        ],
        "steps": [
            {
                "name": "Bytes/token",
                "tag": "CONCEPT",
                "title": "Autoregressive decode streams every weight—so halving bits doubles speed!",
                "body": [
                    "Moving from 16-bit BF16 (2 B/weight) down cleanly to 4-bit INT4 (0.5 B/weight) cuts both 70B RAM footprint (<code>140 GB -> ~38 GB</code>) and HBM decode traffic almost <code>4x</code> cleanly!"
                ],
                "key": "Fewer bits directly save VRAM capacity AND linear decode memory latency.",
                "stats": {},
            },
            {
                "name": "Formats",
                "tag": "CONCEPT",
                "title": "BF16 vs native FP8 (E4M3) vs INT8 vs INT4",
                "body": [
                    "<code>FP8 (E4M3/E5M2)</code> preserves dynamic floating exponents cleanly matching bell-curve bell weights natively on H100+; uniform integer grids (<code>INT8 / INT4</code>) maximize resolution across bounded intervals cleanly."
                ],
                "key": "FP8 shines on modern Tensor Cores natively cleanly; groupwise INT4 dominates single-user & weight-only decode.",
                "stats": {"dtype": "W4A16 / W8A8 / FP8"},
            },
            {
                "name": "Scale & ZP",
                "tag": "MATH",
                "title": "Uniform grid quantization: x_q = round(x / scale) + zero_point",
                "body": [
                    "Compute step size <code>scale = max(|x|) / 127</code> for symmetric INT8 (or min-max span for asymmetric). Store compact integers + lightweight FP16 group scales cleanly."
                ],
                "key": "Symmetric quantization skips zero-point subtraction offsets cleanly inside fast integer matmuls.",
                "stats": {},
            },
            {
                "name": "Outlier crush",
                "tag": "PITFALL",
                "title": "One massive outlier crushes shared tensor scale resolution!",
                "body": [
                    "If 99.9% of weights lie cleanly in <code>[-0.5, +0.5]</code> yet one single value equals <code>20.0</code>, coarse per-tensor scaling spreads 16 INT4 buckets across <code>[-20, +20]</code>—squashing almost EVERY normal weight straight to <code>0</code>!"
                ],
                "key": "Shrink scale granularity cleanly per-channel or per-128-element group (groupwise W4A16) cleanly!",
                "stats": {"scale": "Group size 128"},
            },
            {
                "name": "Loud activations",
                "tag": "PITFALL",
                "title": "LLM activations contain systematic giant channels (6B+ emergence!)",
                "body": [
                    "While weights vary smoothly, specific LLM hidden activation dimensions spike cleanly <code>50x</code> higher consistently across EVERY token! <code>SmoothQuant</code> migrates difficulty mathematically cleanly onto weights (<code>Y = (X / s) * (s * W)</code>); <code>AWQ</code> protects the 1% weights touching loud channels cleanly via per-channel scaling!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does AWQ (Activation-Aware Weight Quantization) leave 99% of weights at 4-bit while protecting just ~1% salient weights via channel-wise scaling without actually leaving mixed-precision unstructured holes?",
                    "options": [
                        "Multiplying salient weight rows by scale s (>1) while dividing corresponding activations cleanly preserves exact math AND pushes critical weights cleanly above 4-bit rounding noise!",
                        "It converts activations strictly into UTF-8 text cleanly",
                        "It deletes those 1% channels cleanly from the residual stream",
                        "It raises batch size strictly to 4096"
                    ],
                    "correct_index": 0,
                    "hint": "Notice X * W = (X / s) * (s * W)—exact mathematical identity boosting precision strictly on channels whose activations hit hard!",
                    "explanation": "Hardware-friendly equivalent per-channel scaling preserves salient weight precision under uniform INT4 packing without slow sparse exceptions."
                },
                "key": "Outlier handling cleanly separates broken naive rounding from near-lossless PTQ.",
                "stats": {"out": "AWQ / SmoothQuant"},
            },
            {
                "name": "GPTQ / Calib",
                "tag": "CODE",
                "title": "Smarter calibration (GPTQ): adjust neighboring columns cleanly after rounding",
                "body": [
                    "Pass ~128 calibration prompts -> compute inverse Hessian column sensitivity -> round column <code>j</code> and gently compensate remaining unrounded weights so layer outputs match cleanly!"
                ],
                "code": {
                    "language": "python",
                    "title": "groupwise_int4_quant.py",
                    "snippet": "import torch\n\ndef quant_group_sym(w: torch.Tensor, group_size=128, qmax=7):\n    orig_shape = w.shape\n    g = w.reshape(-1, group_size)\n    scale = g.abs().amax(dim=-1, keepdim=True).clamp(min=1e-6) / qmax\n    q = torch.clamp(torch.round(g / scale), -qmax, qmax).to(torch.int8)\n    return q.reshape(orig_shape), scale  # dequantize fast on-the-fly in SRAM!"
                },
                "key": "Use diverse representative domain text cleanly during calibration—never calibrate solely on mismatched templates!",
                "stats": {},
            },
            {
                "name": "Where speed hits",
                "tag": "SYSTEM",
                "title": "W4A16 accelerates decode bandwidth; FP8/W8A8 accelerates compute FLOPs too!",
                "body": [
                    "In <code>W4A16</code>, weights move across HBM in compact 4-bit, dequantize cleanly inside fast GPU registers back to BF16 -> awesome at decode, neutral/slower on huge prefill! <code>FP8/W8A8</code> runs actual native 2x faster Tensor Core instructions accelerating BOTH prefill and high-batch compute!"
                ],
                "key": "Match W4A16 vs FP8 cleanly directly to your Roofline bottleneck.",
                "stats": {},
            },
            {
                "name": "KV Quant",
                "tag": "SYSTEM",
                "title": "Quantize KV Cache to FP8 cleanly to double long-context capacity!",
                "body": [
                    "At 64k–128k contexts, KV cache dwarfs weights cleanly! Storing cached Key/Value vectors in <code>FP8</code> slashes context memory and HBM attention reads in half with negligible quality drift."
                ],
                "key": "FP8 KV cache unlocks 2x larger concurrent batching on memory-bound long conversations.",
                "stats": {"kvq": "FP8 KV (-50% RAM)"},
            },
            {
                "name": "PTQ vs QAT",
                "tag": "VARIANT",
                "title": "PTQ suffices cleanly for 8-bit & 4-bit; QAT rescues aggressive <4-bit",
                "body": [
                    "Post-training AWQ/GPTQ works in minutes for 4–8 bits; pushing down cleanly into 2-bit / 1.58-bit ternary requires training weights directly alongside Straight-Through quantization (QAT)."
                ],
                "key": "Start with FP8 / AWQ W4A16 PTQ before investing in QAT.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Quantization checklist cleanly",
                "body": [
                    "Roofline target -> Groupwise / FP8 -> Outliers via AWQ/SmoothQuant -> FP8 KV cache -> validate eval golden sets before shipping cleanly!"
                ],
                "key": "Always verify coding/math accuracy post-quantization—tiny perplexity changes hide sharp rare arithmetic drops!",
                "stats": {},
            },
        ],
    },
    "decode-kernels-and-fusion": {
        "summary": "Eliminate Python launch overhead & redundant HBM round-trips during decode via operator fusion, FlashDecoding split-KV parallelism, and CUDA Graphs.",
        "family": "gpu",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["fuse", "Op Fusion"], ["flshd", "Split-KV"], ["graph", "CUDA Graph"], ["ceil", "Weight Ceiling"]],
        "prerequisite_slugs": ["latency-throughput-and-the-roofline", "quantization"],
        "related_slugs": ["cuda-basics", "attention-kernels-and-triton"],
        "practical_applications": [
            "Turning eager PyTorch 15 ms small-batch decode overhead down to hardware-peak <5 ms via torch.compile + CUDA Graphs",
            "Saturating 132 H100 SMs during long-context single-batch attention via FlashDecoding split-KV reduction",
        ],
        "common_mistakes": [
            "Measuring eager-mode CPU dispatch latency on tiny batch=1 tokens and blaming GPU speed",
            "Trying to run dynamic varying-shape Python branches directly inside static CUDA Graph replay!",
        ],
        "learn": [
            ["Diagnose why small-batch decode turns into hundreds of tiny micro-kernels", 1],
            ["Eliminate CPU kernel-launch dispatch bottlenecks cleanly", 2],
            ["Fuse RMSNorm / Residual / SiLU / RoPE chains into 1 HBM trip", 3],
            ["Keep FlashAttention memory invisible cleanly even on short decode sequences", 4],
            ["Parallelize single-query long-KV decode cleanly across all GPU SMs (FlashDecoding)", 5],
            ["Capture static launch topologies cleanly using CUDA Graphs", 6],
        ],
        "steps": [
            {
                "name": "Tiny ops",
                "tag": "PROBLEM",
                "title": "A 1-token decode step fires hundreds of microsecond GPU kernels cleanly",
                "body": [
                    "At batch=4, each RMSNorm, RoPE rotation, residual add, and SiLU finishes in ~<code>3 microseconds</code>—often FASTER than the ~<code>10 us</code> Python CPU overhead to launch each CUDA kernel cleanly!"
                ],
                "key": "Small-batch decode exposes tiny kernel launch latency completely unless fused cleanly.",
                "stats": {},
            },
            {
                "name": "CPU bottleneck",
                "tag": "PITFALL",
                "title": "When Python CPU cannot enqueue tiny kernels fast enough, GPU sits idle!",
                "body": [
                    "Profiling eager mode often reveals giant blank white gaps cleanly between tiny GPU blocks—the CPU interpreter is literally too slow dispatching commands cleanly!"
                ],
                "key": "Watch trace gaps in Nsight Systems—empty whitespace between kernels signals CPU launch overhead!",
                "stats": {},
            },
            {
                "name": "Operator fusion",
                "tag": "SYSTEM",
                "title": "Operator fusion turns 3 slow HBM trips cleanly into ONE on-chip pass",
                "body": [
                    "Separating <code>Add -> RMSNorm -> Scale</code> reads and writes memory cleanly 3 times! Fusing them into ONE single kernel reads once into registers, executes all three steps on-chip cleanly, and writes once back—3x speedup on tiny vector ops!"
                ],
                "key": "Fuse all adjacent elementwise, normalization, RoPE, and activation ops cleanly.",
                "stats": {"fuse": "1 HBM round-trip"},
            },
            {
                "name": "No n x n write",
                "tag": "SYSTEM",
                "title": "Fused attention never materializes score matrices in slow HBM cleanly",
                "body": [
                    "Even across decode sequences of 64k KV tokens, fused softmax tiles never spill intermediate attention weights cleanly out to DRAM."
                ],
                "key": "Register/SRAM fusion cures both prefill O(T^2) AND decode O(T) temporary buffers cleanly.",
                "stats": {},
            },
            {
                "name": "FlashDecoding",
                "tag": "SYSTEM",
                "title": "Split-KV FlashDecoding keeps ALL 132 SMs busy on long single chats!",
                "body": [
                    "During prefill, thousands of query tokens saturate 132 H100 Streaming Multiprocessors cleanly. During batch=1 decode over a 100k prompt, ONLY 1 query x 8 KV heads exists—leaving 120 SMs completely idle!",
                    "<code>FlashDecoding</code> slices the long 100k KV sequence along key blocks across dozens of parallel thread blocks cleanly, then combines partial log-sum-exp stats cleanly at the end!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does FlashDecoding split the KV sequence dimension cleanly across multiple thread blocks during batch=1 long-context decode?",
                    "options": [
                        "Only 1 Query token x few KV heads leaves >90% of a 132-SM GPU idle cleanly; splitting long KV history into chunks gives every SM parallel work before a tiny final LSE reduction!",
                        "It skips causal masking cleanly",
                        "It turns FP16 weights cleanly into strings",
                        "It forces CPU to execute softmax sequentially"
                    ],
                    "correct_index": 0,
                    "hint": "Recall batch=1 means Batch * H_kv = 8 total work items trying to occupy 132 hardware SM cores!",
                    "explanation": "Parallelizing over KV chunks unlocks massive SM parallelism and HBM bandwidth saturation during long single-stream decoding cleanly."
                },
                "key": "Always split along the long dimension cleanly whenever Batch x Heads underfills GPU SM count.",
                "stats": {"flshd": "Split-KV across SMs"},
            },
            {
                "name": "CUDA Graphs",
                "tag": "CODE",
                "title": "CUDA Graphs record an entire decode step cleanly and replay in ONE launch!",
                "body": [
                    "Warm up static padded batch sizes (e.g. 1, 2, 4, 8, 16, 32), capture all 300 GPU ops into ONE hardware <code>cudaGraph</code> cleanly, and replay the entire step in ~3 microseconds of CPU dispatch cleanly!"
                ],
                "code": {
                    "language": "python",
                    "title": "cuda_graph_capture.py",
                    "snippet": "import torch\n\n# Record static-shape decode execution once into hardware CUDA Graph:\ng = torch.cuda.CUDAGraph()\nwith torch.cuda.graph(g):\n    static_out.copy_(decode_step(static_in, static_kv_pages))\n# Production loop copies dynamic inputs into static buffer -> replays entire graph in 1 op!\ng.replay()"
                },
                "key": "CUDA Graphs require static tensor pointers & fixed padded batch buckets cleanly.",
                "stats": {"graph": "1 CPU launch/step"},
            },
            {
                "name": "Compilers / Fuse",
                "tag": "CONCEPT",
                "title": "Let torch.compile / Inductor generate fused Triton & CUDA Graph code for you!",
                "body": [
                    "Modern <code>torch.compile(model, mode='reduce-overhead')</code> wraps automated fusion + CUDA Graph capture directly around clean PyTorch models cleanly!"
                ],
                "key": "Write readable PyTorch first—let compilers fuse pointwise/norm/RoPE chains cleanly before custom CUDA.",
                "stats": {},
            },
            {
                "name": "Weight wall",
                "tag": "PITFALL",
                "title": "Know the physical law: fusion CANNOT beat the linear weight read ceiling!",
                "body": [
                    "If dense W weights consume 92% of HBM bytes cleanly and RMSNorm+RoPE only took 8%, heroic kernel fusion boosts max speed ~8% cleanly—only quantization or batching reduces weight HBM traffic!"
                ],
                "key": "Always check Roofline fractions before optimizing minor 5% ops cleanly.",
                "stats": {"ceil": "90%+ is Linear W"},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Decode kernel optimization stack cleanly",
                "body": [
                    "Eliminate launch gaps (CUDA Graphs) -> fuse memory trips (RMSNorm/RoPE/SwiGLU) -> parallelize long KV decode (FlashDecoding) -> tackle weight HBM directly (Quantization/Batching)."
                ],
                "key": "Combine CUDA Graphs cleanly with FlashDecoding & Inductor fusion for crisp serving latency.",
                "stats": {},
            },
        ],
    },
    "parallelism-and-disaggregation": {
        "summary": "Scale multi-GPU inference beyond single GPUs using Tensor Parallelism (NVLink splits), Pipeline & Context/Ring Parallelism, MoE EP, and Prefill/Decode Disaggregation.",
        "family": "gpu",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["tp", "TP AllReduce"], ["pp", "PP Inter-Node"], ["ring", "Ring Context"], ["dis", "Prefill|Decode"]],
        "prerequisite_slugs": ["latency-throughput-and-the-roofline", "pretraining-at-scale-scaling-laws-distributed-training"],
        "related_slugs": ["serving-operations-and-mlops", "serving-at-deepseek-scale"],
        "practical_applications": [
            "Serving 70B–405B LLMs cleanly below strict TTFT/TPOT latency SLOs across 8-GPU NVLink nodes",
            "Separating Prefill GPU pools from Decode GPU pools cleanly so giant uploads never spike active user streams!",
        ],
        "common_mistakes": [
            "Running 8-way Tensor Parallelism cleanly across slow inter-node Ethernet instead of keeping TP strictly inside fast NVLink switches",
            "Ignoring KV-cache transfer network bandwidth cleanly when sizing Prefill-to-Decode disaggregation clusters!",
        ],
        "learn": [
            ["Budget when 1 GPU hits VRAM capacity OR single-GPU bandwidth walls cleanly", 1],
            ["Split Megatron-style Column-Parallel then Row-Parallel matrices using 2 AllReduces/block", 2],
            ["Verify NVLink bandwidth limits dictating max Tensor Parallel degree cleanly", 3],
            ["Compare Pipeline Parallelism throughput scaling vs Tensor Parallelism latency drop", 4],
            ["Scale million-token prompts cleanly across GPUs via Context / Ring Attention", 6],
            ["Isolate TTFT & TPOT interference completely via Prefill/Decode Disaggregation", 7],
        ],
        "steps": [
            {
                "name": "VRAM limit",
                "tag": "PROBLEM",
                "title": "When a 70B–671B model overflows 80 GB—or decode needs 8x more HBM bandwidth!",
                "body": [
                    "Splitting across 8 GPUs cleanly multiplies BOTH available VRAM AND cumulative HBM memory bandwidth by ~8x—dropping latency directly!"
                ],
                "key": "Multi-GPU serving isn't only about fitting RAM—TP multiplies HBM bandwidth for low-latency decode too!",
                "stats": {},
            },
            {
                "name": "Megatron TP",
                "tag": "MATH",
                "title": "Column-split then Row-split MLP cuts communication cleanly to 1 AllReduce!",
                "body": [
                    "Split <code>W_up</code> vertically across GPUs (no sync needed before GeLU/SwiGLU!), split <code>W_down</code> horizontally across GPUs -> sum partial outputs via ONE clean <code>AllReduce</code> (plus 1 for Attention O-proj = strictly 2 syncs/block)!"
                ],
                "key": "Pairing column-then-row splits skips intermediate sync barriers inside non-linearities cleanly.",
                "stats": {"tp": "2 AllReduce / block"},
            },
            {
                "name": "Interconnect wall",
                "tag": "PITFALL",
                "title": "Interconnect dictates TP: NVLink (900 GB/s) wins; PCIe/Ethernet chokes!",
                "body": [
                    "Running <code>160 AllReduces</code> per single generated token forces latency-sensitive tiny packets across switches! Always confine TP inside a single NVLink node (<code>TP <= 8</code>)."
                ],
                "key": "Keep Tensor Parallelism intra-node NVLink cleanly; span nodes strictly via PP or DP.",
                "stats": {},
            },
            {
                "name": "PP vs TP",
                "tag": "SYSTEM",
                "title": "Pipeline Parallelism passes tiny boundary tensors—boosting throughput, NOT latency",
                "body": [
                    "Splitting layers cleanly across nodes transfers tiny activation boundaries once per stage (great over slow links cleanly!), yet ONE single request still walks layers sequentially cleanly—zero single-stream latency speedup unlike TP!"
                ],
                "key": "Use TP cleanly for speed per user; PP/DP cleanly to fit huge models across slow clusters.",
                "stats": {"pp": "Cross-node PP"},
            },
            {
                "name": "MoE stragglers",
                "tag": "SYSTEM",
                "title": "Expert Parallelism (EP) shards sparse MoE weights cleanly across nodes",
                "body": [
                    "Notice EP routes tokens once in/out of MoE layers via <code>All-to-All</code>—letting 256+ sparse experts span whole racks smoothly cleanly at massive concurrency!"
                ],
                "key": "EP pairs naturally with Data/Attention replication (DP-Attn + EP-MoE) cleanly at frontier scale!",
                "stats": {},
            },
            {
                "name": "Ring Attention",
                "tag": "SYSTEM",
                "title": "Context Parallelism (Ring Attention) splits million-token prompts across GPUs",
                "body": [
                    "When a 1M-token video/repo prompt overflows single-node activation/KV RAM, shard sequence chunks cleanly across <code>CP</code> GPUs passing K/V blocks cleanly around a pipelined ring overlapping compute with communication!"
                ],
                "key": "Ring Attention eliminates single-GPU sequence length ceilings cleanly.",
                "stats": {"ring": "1M+ Context"},
            },
            {
                "name": "Disaggregate P/D",
                "tag": "SYSTEM",
                "title": "Run Prefill and Decode on COMPLETELY SEPARATE tuned GPU pools!",
                "body": [
                    "Mixing compute-heavy Prefill bursts on the SAME GPUs serving latency-critical Decode spikes active TPOT latency wildly! Disaggregated serving assigns dedicated <code>Prefill instances</code> (high-FLOP low-TP) shipping KV caches over RDMA cleanly directly to dedicated <code>Decode instances</code> (high-bandwidth/FP8 high-concurrency)!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why do large production inference systems run Prefill-Decode Disaggregation across separate dedicated GPU pools cleanly?",
                    "options": [
                        "Prefill is compute-heavy (slowing co-located interactive decode TPOT tail latency), while Decode is memory-bandwidth-bound—disaggregating lets each pool scale & tune hardware independently!",
                        "Disaggregation prevents LLMs from executing softmax cleanly",
                        "It forces zero KV cache usage cleanly",
                        "Single GPUs cannot run linear algebra twice"
                    ],
                    "correct_index": 0,
                    "hint": "Recall Phase 1 (compute-bound TTFT) vs Phase 2 (bandwidth-bound TPOT) interference!",
                    "explanation": "Separating Prefill vs Decode completely prevents long-prompt uploads from hitching live streaming users while optimizing TP/DP ratios per phase cleanly."
                },
                "key": "Disaggregation cleanly decouples TTFT scaling from TPOT scaling independently.",
                "stats": {"dis": "Split P -> KV -> D"},
            },
            {
                "name": "KV transfer math",
                "tag": "MATH",
                "title": "Is shipping the KV cache across RDMA worth it? Check bytes/sec!",
                "body": [
                    "With GQA/MLA (e.g. 128 KB/tok * 8k tokens ≈ 1 GB), 400 Gbps InfiniBand/RoCE transfers an entire 8k KV cache cleanly in ~20 ms—easily beating a 400 ms prefill stall on decode clusters!"
                ],
                "key": "Fast RDMA interconnects + compact GQA/MLA/FP8 KV caches make disaggregation cleanly practical.",
                "stats": {},
            },
            {
                "name": "Pick split",
                "tag": "CODE",
                "title": "Parallelism selection matrix cleanly by bottleneck",
                "body": [
                    "Need tight decode latency -> NVLink <code>TP</code>. Giant MoE -> <code>EP + DP</code>. Million-token prompt -> <code>CP Ring</code>. Mixed latency SLOs -> <code>Disaggregated P/D</code>."
                ],
                "code": {
                    "language": "python",
                    "title": "parallel_kv_transfer_time.py",
                    "snippet": "def kv_ship_ms(tokens: int, kb_per_tok: float, link_gbps: float = 400.0) -> float:\n    bytes_total = tokens * kb_per_tok * 1024\n    bytes_per_sec = (link_gbps * 1e9) / 8.0\n    return round((bytes_total / bytes_per_sec) * 1000.0, 2)"
                },
                "key": "Never add distributed hops cleanly unless single-chip VRAM or bandwidth bottleneck actually demands it.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Multi-GPU serving architecture summary cleanly",
                "body": [
                    "NVLink Megatron TP -> PP across racks -> Ep for MoE -> Ring CP for 1M context -> P/D Disaggregation for crisp SLOs."
                ],
                "key": "Every parallelism dimension attacks a concrete physical bottleneck cleanly.",
                "stats": {},
            },
        ],
    },
    "serving-operations-and-mlops": {
        "summary": "Operate reliable production AI endpoints: track p99 SLOs and goodput knees, optimize $/1M tokens, route via prefix-cache affinity, canary safely, and build graceful fallbacks.",
        "family": "pipeline",
        "view_box": "0 0 920 520",
        "mobile_view_box": "0 0 400 472",
        "legend": [["var(--vio)", "cache-aware router"], ["var(--ok)", "goodput & multi-LoRA"], ["var(--acc)", "canary & fallback"]],
        "chips": [["slo", "p99 Goodput"], ["cost", "$ / 1M Tok"], ["rout", "Cache Affinity"], ["gate", "Shadow/Canary"]],
        "prerequisite_slugs": ["kv-cache-paging-batching-and-scheduling", "parallelism-and-disaggregation"],
        "related_slugs": ["serving-at-deepseek-scale", "online-vs-batch-serving", "a-b-testing-and-drift-monitoring"],
        "practical_applications": [
            "Running multi-tenant SaaS LLM inference reliably under unpredictable viral load spikes",
            "Serving dozens of customer fine-tunes cleanly on one shared replica via Multi-LoRA batching",
        ],
        "common_mistakes": [
            "Tuning routers solely by random round-robin cleanly -> wiping prefix cache hit rates across identical chat sessions!",
            "Optimizing raw average GPU throughput past the queueing knee where p99 TTFT explodes 10x violating user SLOs!",
        ],
        "learn": [
            ["Explain why p99 tail latency drives user perception cleanly over averages", 1],
            ["Measure SLO Goodput (requests meeting ALL latency budgets) up to queue saturation", 2],
            ["Price unit inference economics cleanly in dollars per million output/input tokens", 3],
            ["Eliminate serverless GPU cold-start spikes cleanly with warm pools & fast weights", 4],
            ["Route sticky chat turns & shared RAG templates via Prefix-Cache Affinity routing", 5],
            ["Deploy Multi-LoRA batching, Shadow/Canary eval gates, and graceful fallbacks cleanly", 6],
        ],
        "steps": [
            {
                "name": "p99 matters",
                "tag": "CONCEPT",
                "title": "Users experience tail spikes cleanly, not smooth daily means",
                "body": [
                    "If 95% of chunks stream smoothly at 20 ms yet <code>p99</code> stalls 6 seconds waiting behind giant queues, interactive apps feel laggy and broken!"
                ],
                "key": "Always enforce explicit TTFT p99 + TPOT p99 SLO alerting.",
                "stats": {},
            },
            {
                "name": "Goodput knee",
                "tag": "MATH",
                "title": "Goodput measures useful traffic INSIDE SLO limits—watch the queuing knee!",
                "body": [
                    "Push QPS past 85% utilization cleanly and queueing delays explode hyperbolically (Little's Law), plunging <code>Goodput</code> (requests passing p99 SLO) cleanly downward even though raw GPU utilization reads 100%!"
                ],
                "key": "Operate auto-scalers cleanly safely below the queuing knee (~70–75% load headroom).",
                "stats": {"slo": "Goodput <= 75%"},
            },
            {
                "name": "$/1M tokens",
                "tag": "MATH",
                "title": "Compute real serving economics: $/1M tokens across utilization & hardware",
                "body": [
                    "Divide hourly node rent by actual delivered goodput tokens/hour (accounting for night off-peak low traffic!)—often discovering smaller quantized 8B/32B models slash $/1M by 10x cleanly!"
                ],
                "key": "Measure real off-peak blended cost per million goodput tokens cleanly.",
                "stats": {"cost": "$/hr / eff_tok"},
            },
            {
                "name": "Cold starts",
                "tag": "SYSTEM",
                "title": "Autoscaling GPUs cleanly without 90-second weight-download cold starts",
                "body": [
                    "Downloading a 140 GB model from S3 across TCP takes minutes! Keep pre-baked container images cleanly with fast parallel NVMe local SSD caching, Safetensors direct mmap, and predictive pre-warming."
                ],
                "key": "Pre-staged local NVMe / pinned memory caches slash GPU autoscaling boot time cleanly below 10s.",
                "stats": {},
            },
            {
                "name": "Cache routing",
                "tag": "SYSTEM",
                "title": "Prefix-Cache Affinity routing avoids throwing away warm KV prefixes!",
                "body": [
                    "Naive round-robin sends Turn 2 of a conversation to a cold replica lacking Turn 1's cached KV state cleanly! Consistent-hash routing by prompt-prefix hash keeps recurring system prompts & chats on warm replicas—slashing TTFT 3–5x cleanly (unless hot prefix skew triggers load-aware spill!)!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does standard round-robin load balancing hurt multi-turn LLM latency on vLLM/SGLang clusters, and how does Prefix-Cache Affinity routing fix it?",
                    "options": [
                        "Round-robin scatters sequential turns across different GPUs so cached prefix KV blocks miss cleanly every turn; consistent-hash prefix routing keeps conversations hitting warm KV caches on the same replica!",
                        "Round-robin turns off attention cleanly",
                        "Cache affinity doubles parameter weights per card",
                        "Consistent hashing deletes EOS tokens cleanly"
                    ],
                    "correct_index": 0,
                    "hint": "Where does Turn 1's 12k cached KV state sit? On Replica #2—sending Turn 2 to Replica #5 forces full recompute!",
                    "explanation": "Locality-aware prefix routing maximizes KV cache hits (bounded cleanly by max-load thresholds so hot tenants spill over safely)."
                },
                "key": "Combine cache-affinity hash lookup cleanly with load-overflow shedding cleanly.",
                "stats": {"rout": "Sticky KV + Load cap"},
            },
            {
                "name": "Multi-LoRA",
                "tag": "SYSTEM",
                "title": "Serve hundreds of customer LoRA variants cleanly inside ONE shared GPU batch",
                "body": [
                    "Running separate model pods cleanly per customer wastes 99% VRAM! <code>SGMV / Punica Multi-LoRA</code> runs one shared frozen base GEMM across ALL customers cleanly, swapping tiny per-request <code>B @ A</code> adapters dynamically on the side!"
                ],
                "key": "Multi-LoRA unlocks massive multi-tenant customization economics smoothly on single pods.",
                "stats": {},
            },
            {
                "name": "Shadow/Canary",
                "tag": "SYSTEM",
                "title": "Deploy safely via Shadow mirroring, 1% Canary slicing & Eval gates",
                "body": [
                    "Replay real traffic silently to Shadow v2 checking crashes & schema validity -> promote 1% live Canary monitoring TTFT, error rates, JSON parse rate, and refusal guardrails cleanly before 100% rollout!"
                ],
                "key": "Keep instant automated rollback hooks tied directly to JSON parse failures & latency spikes.",
                "stats": {"gate": "Shadow->1% Canary"},
            },
            {
                "name": "Observability",
                "tag": "DIAGNOSIS",
                "title": "What belongs on the LLM serving dashboard: KV usage, queue wait, tokens/s",
                "body": [
                    "Alert cleanly on: KV-cache saturation % (preemption spikes!), scheduler queue time vs execution time, TPOT p99, JSON validation failure rate, and GPU ECC health."
                ],
                "key": "Separate queue wait time cleanly from actual model execution time when triaging slow p99s!",
                "stats": {},
            },
            {
                "name": "Fallbacks",
                "tag": "CODE",
                "title": "Circuit breakers, hedged retries, and smaller-model graceful fallbacks",
                "body": [
                    "Never leave users hanging on dead pods! Implement strict streaming first-token timeouts spilling gracefully onto backup regional endpoints or fast smaller distilled fallback models cleanly."
                ],
                "code": {
                    "language": "python",
                    "title": "goodput_and_cost.py",
                    "snippet": "def blended_cost_per_million(hourly_usd: float, goodput_tok_per_s: float) -> float:\n    toks_per_hr = goodput_tok_per_s * 3600.0\n    return round((hourly_usd / max(toks_per_hr, 1.0)) * 1_000_000.0, 4)"
                },
                "key": "Graceful degraded responses preserve trust vastly better than HTTP 504 timeouts cleanly.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Production AI operations checklist",
                "body": [
                    "Track p99 Goodput knee -> Prefix-affinity routing -> Multi-LoRA density -> Shadow/Canary + Fallback SLOs. Next in `L086`, see ALL these tricks combined at DeepSeek-V3 671B scale!"
                ],
                "key": "World-class MLOps unites systems observability cleanly with ML evaluation guardrails.",
                "stats": {},
            },
        ],
    },
    "serving-at-deepseek-scale": {
        "summary": "Unpack frontier MoE serving at 671B scale (DeepSeek-V3/R1): Multi-Head Latent Attention (MLA) KV compression, huge EP batches, P/D split, dual-microbatch overlap, FP8 & MTP.",
        "family": "gpu",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["moe", "671B / 37B Act"], ["mla", "MLA Low-Rank KV"], ["ep", "Large EP Batch"], ["over", "Comm Overlap"]],
        "prerequisite_slugs": ["serving-operations-and-mlops", "training-and-serving-moe", "parallelism-and-disaggregation"],
        "related_slugs": ["frontier-architectures", "attention-kernels-and-triton"],
        "practical_applications": [
            "Architecting ultra-low-cost frontier sparse MoE clusters competing directly on API $/million tokens",
            "Mapping every hardware bottleneck directly to architectural co-design choices (MLA, EP, MTP, FP8)",
        ],
        "common_mistakes": [
            "Assuming 671B parameters needs slow small-batch execution—MLA + large DP-Attn + EP converts huge sparse models into high-throughput factories!",
            "Leaving All-to-All network dispatch stalling compute cleanly instead of overlapping two microbatches via DualPipe/ping-pong execution!",
        ],
        "learn": [
            ["Explain why 671B-total / 37B-active fine-grained MoE needs systems co-design cleanly", 1],
            ["Compress KV cache 90%+ cleanly via Multi-Head Latent Attention (MLA)", 2],
            ["Keep sparse experts saturated using Data-Parallel Attention + huge batches", 3],
            ["Deploy wide Expert Parallelism (EP64–EP320) across fast RDMA clusters", 4],
            ["Separate Prefill vs Decode clusters cleanly alongside dynamic hot-expert balance", 5],
            ["Hide All-to-All latency via microbatch overlap + native FP8 + MTP speculation", 7],
        ],
        "steps": [
            {
                "name": "671B / 37B",
                "tag": "CONCEPT",
                "title": "DeepSeek-V3 holds 671B parameters yet executes strictly 37B active per token!",
                "body": [
                    "With 256 fine-grained routed experts + 1 shared expert, matching dense quality at a fraction of FLOPs brings one giant systems challenge: fitting 671B cleanly AND keeping 256 experts fed!"
                ],
                "key": "Frontier sparsity succeeds strictly through hardware-aware systems + architecture co-design.",
                "stats": {"moe": "671B Tot / 37B Act"},
            },
            {
                "name": "MLA KV compress",
                "tag": "MATH",
                "title": "Multi-Head Latent Attention (MLA) compresses KV cache down cleanly 90%+",
                "body": [
                    "Instead of storing wide multi-head K & V matrices per token, project keys & values cleanly down into ONE tiny shared low-rank latent vector <code>c_KV</code> (e.g. 512 dims) stored in KV cache—AND absorb up-projection matrices cleanly into Q/O projections at inference so cached memory shrinks below GQA while outperforming standard MHA!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "How does DeepSeek Multi-Head Latent Attention (MLA) shrink serving KV cache DRAM drastically even below GQA while maintaining MHA accuracy?",
                    "options": [
                        "It projects K/V jointly down into a compact shared low-rank latent vector cached per token and mathematically absorbs up-projections into W_Q / W_O matrices during decode cleanly",
                        "It deletes all attention layers past block 10",
                        "It replaces attention scores strictly with constant averages",
                        "It freezes context length strictly at 128 tokens"
                    ],
                    "correct_index": 0,
                    "hint": "Notice matrix associativity (Q W_UK^T) c_KV avoids materializing wide explicit multi-head K matrices cleanly!",
                    "explanation": "Compressing KV down into one small 512-dim latent vector + decoupled RoPE key saves >85–90% KV cache bytes, unlocking massive batch concurrency cleanly."
                },
                "key": "Tiny MLA KV footprints directly unlock giant concurrent batch sizes on finite GPU RAM!",
                "stats": {"mla": "-90% KV Cache"},
            },
            {
                "name": "Big batches",
                "tag": "SYSTEM",
                "title": "Sparse MoEs require giant batches so each expert runs real Tensor Core GEMMs",
                "body": [
                    "With 256 experts and top-8 routing, each expert catches only ~3% of tokens! Replicate lightweight MLA Attention cleanly (DP-Attn) feeding massive pooled batches into shared experts!"
                ],
                "key": "Tiny MLA cache permits giant concurrent batches cleanly saturating 256 MoE experts.",
                "stats": {},
            },
            {
                "name": "Large EP",
                "tag": "SYSTEM",
                "title": "Large Expert Parallelism (EP64 / EP320) spreads 671B lightly across many GPUs",
                "body": [
                    "Holding just 1–4 experts per GPU across 64–320 cards lets EVERY GPU serve 671B weight reads cleanly inside single-GPU SRAM/HBM budgets without heavy multi-node Tensor Parallel syncs!"
                ],
                "key": "Wide Expert Parallelism minimizes weights stored per card so decode bandwidth flies cleanly.",
                "stats": {"ep": "1-4 Experts/GPU"},
            },
            {
                "name": "Disagg P/D",
                "tag": "SYSTEM",
                "title": "Disaggregate Prefill pods cleanly from Decode pods",
                "body": [
                    "Prefill spans small EP32 groups hitting massive compute saturation cleanly; Decode spans huge EP320 pools streaming compact MLA KV caches smoothly over fast InfiniBand!"
                ],
                "key": "Matching separate cluster topologies cleanly optimizes both TTFT and TPOT economics.",
                "stats": {},
            },
            {
                "name": "Hot balancing",
                "tag": "PITFALL",
                "title": "Replicate skewed hot experts cleanly using redundant spare slots",
                "body": [
                    "Live traffic bursts favor coding/reasoning experts unevenly! Dynamically duplicate the top few hottest experts onto spare slots cleanly every ~10 minutes balancing per-GPU step times cleanly!"
                ],
                "key": "Redundant dynamic expert placement eliminates straggler network barriers smoothly.",
                "stats": {},
            },
            {
                "name": "Overlap comm",
                "tag": "SYSTEM",
                "title": "Hide All-to-All network dispatch cleanly behind dual-microbatch ping-pong!",
                "body": [
                    "Split the batch cleanly into two alternating microbatches: while Microbatch A streams over network All-to-All dispatch cleanly, GPU cores compute Attention/Shared MLP cleanly for Microbatch B—hiding communication latency almost completely!"
                ],
                "key": "Ping-pong compute/communication pipelining keeps expensive RDMA & Tensor Cores busy cleanly 100% of the time.",
                "stats": {"over": "Dual Microbatch"},
            },
            {
                "name": "FP8 + MTP",
                "tag": "CODE",
                "title": "Tile-wise FP8 scales + Multi-Token Prediction (MTP) speculative bursts",
                "body": [
                    "Fine-grained 1x128 tile FP8 scaling eliminates activation outlier accuracy drops natively in hardware cleanly, while native <code>MTP</code> speculative heads verify multiple drafted tokens free inside decode steps!"
                ],
                "code": {
                    "language": "python",
                    "title": "mla_latent_size_calc.py",
                    "snippet": "def mla_vs_mha_kv_kb(layers=61, heads=128, d_head=128, mla_latent=512, mla_rope=64):\n    mha_kb = (2 * layers * heads * d_head * 2) / 1024\n    mla_kb = (layers * (mla_latent + mla_rope) * 2) / 1024  # compressed shared KV vector\n    return {\"mha_kb_per_tok\": mha_kb, \"mla_kb_per_tok\": round(mla_kb, 1), \"ratio\": round(mha_kb / mla_kb, 1)}"
                },
                "key": "Co-designed FP8 + MTP + MLA delivers unprecedented frontier economics cleanly.",
                "stats": {},
            },
            {
                "name": "Traffic cost",
                "tag": "MATH",
                "title": "Real daily cluster economics cleanly: cost slashes down to pennies/1M tokens",
                "body": [
                    "Putting MLA (-90% KV) + FP8 (-50% weight & compute) + wide EP + continuous batching together slashes total frontier API inference cost over an order of magnitude vs naive dense setups!"
                ],
                "key": "Architecture-to-silicon co-design multiplies AI accessibility economically.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Part 7 Complete: Bottleneck -> Trick lookup table",
                "body": [
                    "KV bloat -> MLA/GQA + Paging. Compute stall -> Prefill/Decode split + FP8. Comm wait -> Ping-pong microbatches. Decode bandwidth -> Large batch + MTP speculation. Now descend straight onto GPU silicon in Part 8 (`L087 CUDA Basics`)!"
                ],
                "key": "Every frontier serving trick directly targets one exact Roofline hardware bottleneck.",
                "stats": {},
            },
        ],
    },
    "cuda-basics": {
        "summary": "Understand GPU SIMT parallelism: Grids, Blocks, Thread ID math, Global HBM vs on-chip SRAM, 32-thread Warps in lockstep, SM occupancy, and async error checks.",
        "family": "gpu",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["hier", "Grid/Block/Thr"], ["idx", "Global ID"], ["warp", "32-Thr Warp"], ["occ", "Occupancy"]],
        "prerequisite_slugs": ["latency-throughput-and-the-roofline", "tensors"],
        "related_slugs": ["cuda-intermediate", "attention-kernels-and-triton"],
        "practical_applications": [
            "Writing custom high-speed CUDA C++ PyTorch extensions when compiler fusion falls short",
            "Understanding exact SM warp scheduling & memory hierarchies behind every Nsight trace",
        ],
        "common_mistakes": [
            "Launching threads WITHOUT `if (idx < N) return;` boundary guards when array length N isn't divisible by block size!",
            "Ignoring asynchronous CUDA error propagation so crashes appear silently lines later at sync points cleanly",
        ],
        "learn": [
            ["Contrast CPU low-latency big cores vs GPU massive parallel SIMT SM arrays", 1],
            ["Organize threads cleanly into Grids of Blocks containing up to 1,024 Threads", 2],
            ["Compute unique global index `blockIdx.x * blockDim.x + threadIdx.x` cleanly", 3],
            ["Write a bounds-guarded elementwise CUDA kernel cleanly", 4],
            ["Distinguish fast on-chip SRAM/Registers vs slow high-capacity Global HBM", 5],
            ["Explain 32-thread Warp lockstep execution, latency hiding occupancy & async traps", 7],
        ],
        "steps": [
            {
                "name": "CPU vs GPU",
                "tag": "CONCEPT",
                "title": "A few elite professors (CPU) vs 5,000 coordinated workers (GPU)",
                "body": [
                    "CPUs burn silicon on giant branch predictors & megabyte L3 caches cleanly so 1 tricky loop runs ultra-fast. GPUs strip caches down cleanly to pack <code>thousands of lightweight ALU/Tensor cores</code> executing identical tensor math concurrently!"
                ],
                "key": "CPUs optimize serial latency; GPUs optimize massively parallel throughput.",
                "stats": {},
            },
            {
                "name": "Grid/Block",
                "tag": "SYSTEM",
                "title": "Thread hierarchy cleanly: Threads inside Blocks inside a Grid",
                "body": [
                    "Launch thousands of <code>Blocks</code> spanning a <code>Grid</code>; each Block holds up to <code>1,024 Threads</code> assigned statically to ONE Streaming Multiprocessor (SM) cleanly where they share fast SRAM!"
                ],
                "key": "Threads inside one Block cooperate fast via Shared Memory; different Blocks cannot synchronize directly cleanly.",
                "stats": {"hier": "Grid > Block > Thread"},
            },
            {
                "name": "Global ID",
                "tag": "MATH",
                "title": "Who am I? `int i = blockIdx.x * blockDim.x + threadIdx.x`",
                "body": [
                    "Every single running thread executes identical kernel source code—differing strictly via built-in coordinate registers telling Thread #42 inside Block #3 to compute global array index <code>3 * 256 + 42 = 810</code>!"
                ],
                "key": "Always check bounds `if (i < N)` because Grid counts round upward cleanly via `ceil(N / blockDim)`!",
                "stats": {"idx": "blk*dim + tid"},
            },
            {
                "name": "Kernel code",
                "tag": "CODE",
                "title": "A CUDA kernel expresses strictly ONE thread's exact calculation",
                "body": [
                    "Replace explicit <code>for (i=0; i&lt;N; i++)</code> loops cleanly with `if (i &lt; N) c[i] = a[i] + b[i];`—hardware dispatches all indices concurrently!"
                ],
                "code": {
                    "language": "cpp",
                    "title": "vec_add_cuda.cu",
                    "snippet": "__global__ void vec_add(const float* a, const float* b, float* c, int N) {\n    int i = blockIdx.x * blockDim.x + threadIdx.x;\n    if (i < N) c[i] = a[i] + b[i];\n}\n// Host launch: int blk = 256; vec_add<<<(N + blk - 1) / blk, blk>>>(d_a, d_b, d_c, N);"
                },
                "key": "Zero Python/C++ outer loops needed—one thread writes one element cleanly.",
                "stats": {},
            },
            {
                "name": "2 memories",
                "tag": "SYSTEM",
                "title": "Registers & Shared SRAM (~cycle latency) vs Global HBM (~400 cycles!)",
                "body": [
                    "Fetching one uncached float across off-chip HBM burns ~400 clock cycles—whereas local Registers (~0 cycles) and Shared SRAM (~20 cycles) scream fast inside the SM!"
                ],
                "key": "Load data from slow HBM into fast SRAM/registers ONCE, reuse heavily, write back cleanly.",
                "stats": {},
            },
            {
                "name": "Host launch",
                "tag": "SYSTEM",
                "title": "Host CPU queues kernels asynchronously via <<<grid, block>>>",
                "body": [
                    "Allocate device pointers cleanly (<code>cudaMalloc</code>), copy inputs (<code>cudaMemcpy</code>), enqueue kernel asynchronously, synchronize cleanly before reading results."
                ],
                "key": "Minimize slow PCIe host<->device copies cleanly; keep tensors resident on GPU!",
                "stats": {},
            },
            {
                "name": "Warps 32",
                "tag": "CONCEPT",
                "title": "Hardware executes strictly in 32-thread Warps moving in lockstep",
                "body": [
                    "SM hardware groups every 32 consecutive threads into ONE <code>Warp</code> executing identical instructions synchronously! Pick block sizes strictly as multiples of 32 (commonly 128 or 256) cleanly!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does CUDA blockDim cleanly default to multiples of 32 (e.g. 128, 256) and why is Thread Divergence expensive?",
                    "options": [
                        "GPUs execute threads strictly in 32-thread lockstep Warps—if threads inside one Warp diverge onto `if` and `else` paths, the hardware executes BOTH branches serially masking inactive lanes cleanly!",
                        "CUDA crashes unless threads are powers of 10",
                        "Warps share global CPU L3 cache cleanly",
                        "Multiples of 32 double Global HBM bandwidth directly"
                    ],
                    "correct_index": 0,
                    "hint": "All 32 threads in a warp share one instruction counter—splitting branches serializes execution!",
                    "explanation": "Lockstep 32-lane SIMT hardware masks inactive threads during divergent branches—while non-multiple-of-32 blocks waste empty lanes cleanly."
                },
                "key": "Avoid branch divergence inside warps cleanly; diverging BETWEEN separate blocks costs zero penalty!",
                "stats": {"warp": "32-lane SIMT"},
            },
            {
                "name": "Occupancy",
                "tag": "SYSTEM",
                "title": "High Warp Occupancy hides ~400-cycle HBM latency via 0-cost warp swaps!",
                "body": [
                    "When Warp 0 waits 400 cycles on an HBM read, the SM instantly swaps cleanly to ready Warp 1 with ZERO context-switch cost! Register/SRAM bloat limiting resident warps kills latency hiding!"
                ],
                "key": "Balance per-thread register/shared usage vs keeping enough concurrent warps active per SM.",
                "stats": {"occ": "Zero-cost swap"},
            },
            {
                "name": "Async errors",
                "tag": "PITFALL",
                "title": "Beware async kernel errors surfacing late—always check `cudaGetLastError()`!",
                "body": [
                    "Because kernel launches return immediately asynchronously to CPU, out-of-bounds memory violations blow up pages later unless synchronizing cleanly during debugging (<code>CUDA_LAUNCH_BLOCKING=1</code>)."
                ],
                "key": "Set CUDA_LAUNCH_BLOCKING=1 solely when locating asynchronous kernel crashes cleanly.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "CUDA Basics on one page",
                "body": [
                    "Grid > Block > 32-Thread Warp -> Global ID + bounds guard -> Register/SRAM speed vs HBM latency -> Occupancy hiding. Next in `L088`, master Coalescing, Shared Tiling & Bank Conflicts!"
                ],
                "key": "Now you read GPU architecture diagrams directly from a programmer's perspective cleanly.",
                "stats": {},
            },
        ],
    },
    "cuda-intermediate": {
        "summary": "Optimize GPU kernels cleanly via 128B global memory coalescing, SRAM 4x4 shared-memory matmul tiling, bank-conflict padding, warp divergence avoidance, and warp shuffles.",
        "family": "gpu",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["coal", "128B Coalesce"], ["tile", "TILE Reuse"], ["bank", "32 SRAM Banks"], ["shuf", "__shfl_xor"]],
        "prerequisite_slugs": ["cuda-basics"],
        "related_slugs": ["attention-kernels-and-triton", "codegen-tiling-gpu-mapping"],
        "practical_applications": [
            "Writing fast tiled matrix multiply, parallel reductions, and Softmax kernels 10x+ faster than naive loops",
            "Debugging Nsight Compute bottlenecks cleanly via memory-transaction & bank-conflict metrics",
        ],
        "common_mistakes": [
            "Reading strided column-major hops inside a row-major tensor across consecutive threads -> wasting 31/32 of every HBM cache line!",
            "Allocating shared memory tile `[32][32]` causing 32-way SRAM bank conflicts on column reads -> fix cleanly via `[32][33]` padding!",
        ],
        "learn": [
            ["Rank GPU memory latencies cleanly from Registers -> SRAM -> L2 -> Global HBM", 1],
            ["Achieve 100% HBM efficiency cleanly via consecutive-thread 128B coalesced reads", 2],
            ["Calculate massive global HBM traffic reductions via shared-memory KxK tiling", 3],
            ["Write a tiled shared-memory matmul cleanly with `__syncthreads()` barriers", 5],
            ["Eliminate 32-bank SRAM serialization conflicts using +1 padding cleanly", 6],
            ["Run register-only warp shuffle reductions & multi-stream async overlaps", 7],
        ],
        "steps": [
            {
                "name": "Memory ladder",
                "tag": "CONCEPT",
                "title": "The GPU memory speed hierarchy spans three orders of magnitude",
                "body": [
                    "Per-thread <code>Registers</code> (~0 cycles) -> per-block <code>Shared SRAM</code> (~20 cycles, 100+ KB/SM) -> chip <code>L2 Cache</code> (~200 cycles) -> off-chip <code>HBM</code> (~400 cycles, 80 GB)."
                ],
                "key": "Maximize register & shared-memory data reuse per HBM byte loaded.",
                "stats": {},
            },
            {
                "name": "Coalescing",
                "tag": "SYSTEM",
                "title": "Memory Coalescing: adjacent threads MUST read adjacent memory addresses!",
                "body": [
                    "GPUs read Global HBM strictly in wide 32B/128B burst sectors! When Warp threads <code>0..31</code> read consecutive floats <code>A[base + threadIdx.x]</code> cleanly, 1 single transaction feeds all 32 threads! Striding cleanly by 1024 burns 32 separate full HBM reads wasting 97% bandwidth!"
                ],
                "key": "Let threadIdx.x always index the contiguous innermost tensor dimension!",
                "stats": {"coal": "Adjacent tx -> [i]"},
            },
            {
                "name": "Naive traffic",
                "tag": "MATH",
                "title": "Naive matmul reads EVERY matrix element N times from slow HBM!",
                "body": [
                    "Computing <code>N x N</code> output elements naively loads an entire row + column (<code>2N</code> HBM floats) per single cell = <code>2 * N^3</code> HBM reads!"
                ],
                "key": "Blocking reads cleanly into Shared Memory slashes redundant global reads by factor TILE_SIZE!",
                "stats": {},
            },
            {
                "name": "4x4 Tiling",
                "tag": "CONCEPT",
                "title": "Loop over KxK tiles: load jointly once into SRAM, compute TILE^2 ops!",
                "body": [
                    "Partition output into <code>TILE x TILE</code> blocks (e.g. 32x32). Step along inner dot dimension K in chunks of TILE: all threads cooperatively load 1 A-tile + 1 B-tile cleanly into Shared Memory, barrier sync, crunch partial products locally cleanly from fast SRAM -> cutting HBM reads cleanly <code>32x</code>!"
                ],
                "key": "Shared-memory tiling converts memory-bound matmul straight onto Tensor Core compute ceilings cleanly!",
                "stats": {"tile": "32x fewer HBM reads"},
            },
            {
                "name": "Tiled code",
                "tag": "CODE",
                "title": "Tiled Shared-Memory GEMM cleanly with two __syncthreads() barriers",
                "body": [
                    "Barrier 1 waits cleanly until every thread finishes loading shared tiles before anyone computes; Barrier 2 waits cleanly until everyone finishes reading current tiles before the next iteration overwrites SRAM!"
                ],
                "code": {
                    "language": "cpp",
                    "title": "tiled_matmul_shared.cu",
                    "snippet": "__shared__ float As[32][33]; // +1 padding avoids 32-way SRAM bank conflicts!\n__shared__ float Bs[32][33];\n// Load tile coalesced -> __syncthreads() -> accumulate acc += As[ty][k] * Bs[k][tx] -> __syncthreads()"
                },
                "key": "Remember BOTH barriers cleanly (load->compute barrier, AND compute->overwrite barrier)!",
                "stats": {},
            },
            {
                "name": "Bank conflicts",
                "tag": "PITFALL",
                "title": "Shared Memory Bank Conflicts serialize 32 threads back down to 1/32 speed!",
                "body": [
                    "On-chip SRAM splits across 32 interleaved 4-byte memory banks cleanly. When all 32 threads read column <code>0</code> of a <code>float[32][32]</code> tile simultaneously, ALL 32 addresses land modulo 32 on Bank 0—serializing 32x cleanly! Padding cleanly to <code>[32][33]</code> shifts every row by 1 bank resolving collisions cleanly!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does declaring `__shared__ float tile[32][33]` (instead of `[32][32]`) cleanly accelerate column-wise shared-memory reads by up to 32x in CUDA?",
                    "options": [
                        "Adjacent threads reading down column 0 of `[32][32]` hit identical SRAM Bank `(r * 32) % 32 == 0` causing 32-way serialization; adding +1 stride padding shifts each row across distinct banks cleanly!",
                        "It expands shared memory capacity from 48KB cleanly to 4MB",
                        "It eliminates Global HBM coalescing completely",
                        "It skips `__syncthreads()` safely cleanly"
                    ],
                    "correct_index": 0,
                    "hint": "Compute (row * 32) mod 32 vs (row * 33) mod 32 cleanly across rows 0..31!",
                    "explanation": "With stride 33, row r maps to bank r % 32 cleanly—spreading all 32 column accesses smoothly across 32 parallel SRAM banks simultaneously."
                },
                "key": "Pad square power-of-2 shared tiles (+1) or use XOR swizzling to guarantee zero bank conflicts.",
                "stats": {"bank": "[32][33] pad / XOR"},
            },
            {
                "name": "Divergence",
                "tag": "CONCEPT",
                "title": "Avoid warp branch divergence inside tight inner loops",
                "body": [
                    "Rewriting dynamic branching into clean branchless arithmetic (`pred ? a : b`) or aligning splits cleanly along warp boundaries avoids executing serial double passes."
                ],
                "key": "Predicated branchless instructions run smoothly inside lockstep warps.",
                "stats": {},
            },
            {
                "name": "Warp shuffles",
                "tag": "SYSTEM",
                "title": "Warp Shuffles reduce across 32 threads in Registers cleanly with ZERO SRAM!",
                "body": [
                    "Computing sums or softmax row maxes across 32 threads via <code>__shfl_xor_sync</code> exchanges values directly across hardware thread registers in 5 log2 steps—skipping Shared Memory and block barriers completely cleanly!"
                ],
                "key": "Register-to-register warp shuffles power ultra-fast Softmax & LayerNorm reductions cleanly.",
                "stats": {"shuf": "Register reduction"},
            },
            {
                "name": "Streams & Async",
                "tag": "SYSTEM",
                "title": "Overlap PCIe copies and concurrent small kernels cleanly via CUDA Streams",
                "body": [
                    "Separate independent GPU queues (<code>Streams</code>) + asynchronous <code>cp.async</code> HBM-to-SRAM double buffering hide global memory latency cleanly behind ongoing compute!"
                ],
                "key": "Double buffering (prefetch tile k+1 while computing tile k) approaches peak silicon limits cleanly.",
                "stats": {},
            },
            {
                "name": "Profile first",
                "tag": "RECAP",
                "title": "Always profile Nsight Compute before hand-tuning!",
                "body": [
                    "Check Roofline %, memory coalescing efficiency, bank conflicts, and stall reasons in Nsight Compute—never guess blindly where time went cleanly."
                ],
                "key": "Coalesced Global HBM + Shared Tiling + Conflict-free SRAM + Warp Shuffles form the entire CUDA playbook.",
                "stats": {},
            },
        ],
    },
    "attention-kernels-and-triton": {
        "summary": "Build IO-aware FlashAttention cleanly in Pythonic OpenAI Triton: program entire SRAM blocks instead of threads, compute online softmax in registers, and autotune warps.",
        "family": "attention",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["triton", "Block Program"], ["sram", "Never write S"], ["onl", "Online Softmax"], ["tune", "Autotune"]],
        "prerequisite_slugs": ["cuda-intermediate", "efficient-attention-flash-gqa"],
        "related_slugs": ["codegen-tiling-gpu-mapping", "decode-kernels-and-fusion"],
        "practical_applications": [
            "Writing custom fused Attention variants, LoRA kernels, and FP8 LayerNorm cleanly in <80 lines of Python Triton",
            "Serving & compiling PyTorch Inductor ops cleanly down into PTX without writing C++ bank-conflict boilerplate",
        ],
        "common_mistakes": [
            "Trying to compute standard multi-block Softmax without tracking running max + rescaling prior output accumulators O_i cleanly",
            "Setting Triton `BLOCK_M/BLOCK_N` blindly too huge -> exhausting SM Shared SRAM & dropping occupancy cleanly to 1 warp!",
        ],
        "learn": [
            ["Explain why standard PyTorch attention moves gigantic O(T^2) HBM tensors", 1],
            ["Tile Q, K, V blocks cleanly inside SRAM so scores S never leave chip", 2],
            ["Walk online softmax running max m and sum l step-by-step numerically", 3],
            ["Combine online softmax + Tensor Core @ V cleanly into full FlashAttention", 5],
            ["Contrast CUDA per-thread scalar thinking cleanly vs Triton per-block tile programming", 6],
            ["Write a fused Triton row-softmax/attention block + autotune block specs", 7],
        ],
        "steps": [
            {
                "name": "HBM waste",
                "tag": "PROBLEM",
                "title": "Unfused attention streams massive (T x T) scores out to HBM twice!",
                "body": [
                    "Even clean PyTorch executes 3 disjoint kernels flushing intermediate scores <code>S</code> and probabilities <code>P</code> out across slow memory pins cleanly."
                ],
                "key": "Keep attention intermediates strictly inside fast SM SRAM + registers cleanly.",
                "stats": {},
            },
            {
                "name": "SRAM tile S",
                "tag": "SYSTEM",
                "title": "Load a Q_i tile once in registers; stream K_j, V_j blocks cleanly from HBM",
                "body": [
                    "Each program instance owns one <code>Q_i</code> block of queries cleanly, looping sequentially across <code>K_j, V_j</code> key/value tiles cleanly—accumulating output <code>O_i</code> directly on-chip before writing <code>O_i</code> back to HBM strictly ONCE!"
                ],
                "key": "S_ij stays transiently inside registers/SRAM—zero global HBM footprint for attention matrices!",
                "stats": {"sram": "Zero HBM S_ij"},
            },
            {
                "name": "Online formula",
                "tag": "MATH",
                "title": "Exact Online Softmax maintains running max m and denominator l",
                "body": [
                    "On tile <code>j</code>: compute local <code>m_ij = max(S_ij)</code> -> new max <code>m_new = max(m_prev, m_ij)</code> -> rescale old accumulator <code>exp(m_prev - m_new) * l_prev</code> + new <code>sum(exp(S_ij - m_new))</code>, AND scale accumulated output <code>O_i</code> identically cleanly before adding <code>exp(S_ij - m_new) @ V_j</code>!"
                ],
                "key": "Scaling previous O_i by exp(m_prev - m_new) maintains exact unnormalized numerator smoothly cleanly!",
                "stats": {"onl": "m_new, l_new, O_i"},
            },
            {
                "name": "4-num check",
                "tag": "MATH",
                "title": "Verify Online Softmax numerically across [2, 4] then [1, 5]",
                "body": [
                    "Tile 1 sees <code>[2, 4]</code> (m=4, l=e^-2 + 1 = 1.135). Tile 2 sees <code>[1, 5]</code> (m_new=5): multiply old l by <code>e^(4-5)</code> (= 0.418) + Tile 2 weights <code>e^-4 + 1</code> (= 1.018) = <code>1.436</code>—exact full-row sum <code>e^-3+e^-1+e^-4+1 = 1.436</code>!"
                ],
                "key": "Online softmax turns two-pass global normalization cleanly into one single streaming loop.",
                "stats": {},
            },
            {
                "name": "Full FlashAttn",
                "tag": "SYSTEM",
                "title": "FlashAttention-2 outer-Q loop minimizes non-matmul rescaling cleanly",
                "body": [
                    "Putting <code>Q</code> in the outer parallel grid loop keeps <code>O_i</code> stationary inside fast thread registers across all KV tiles cleanly—eliminating repeated SRAM writeback!"
                ],
                "key": "Outer-Q parallelization maximizes Tensor Core utilization (up to ~70%+ H100 FLOPs cleanly!).",
                "stats": {},
            },
            {
                "name": "Triton blocks",
                "tag": "CONCEPT",
                "title": "Triton programs at the BLOCK/TILE level—compiler automates coalescing & banks!",
                "body": [
                    "Instead of fighting scalar <code>threadIdx.x</code> indices, shared-memory padding, and Tensor Core MMA fragments in raw CUDA C++, write clean blocked NumPy-like Python operations (`tl.load`, `tl.dot`, `tl.store`)—Triton's MLIR backend compiles optimal SRAM layouts, coalesced bursts, and bank-free swizzles cleanly!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "What key programming abstraction makes OpenAI Triton ~3–5x more concise than hand-tuned CUDA C++ for writing fused kernels like FlashAttention or RMSNorm?",
                    "options": [
                        "Programming whole 2D/1D blocks/tiles (`tl.dot`, `tl.load`) cleanly while Triton's compiler handles thread-level coalescing, bank-conflict SRAM swizzling, and Tensor Core MMA scheduling automatically!",
                        "Triton executes pure single-threaded Python loops on CPU cleanly",
                        "Triton removes SRAM memory hierarchies cleanly",
                        "Triton supports only integer addition"
                    ],
                    "correct_index": 0,
                    "hint": "CUDA programs 1 scalar thread; Triton programs 1 entire block tile cleanly!",
                    "explanation": "Block-level programming shifts tedious micro-architecture layout & bank tuning cleanly onto the Triton compiler while preserving ~90–100% custom CUDA speed."
                },
                "key": "Triton bridges developer productivity cleanly to near-peak GPU assembly performance cleanly!",
                "stats": {"triton": "Block-level Python"},
            },
            {
                "name": "Triton Softmax",
                "tag": "CODE",
                "title": "Clean fused Triton row-softmax kernel cleanly in ~15 lines",
                "body": [
                    "One Triton program handles one entire row cleanly inside registers—never writing intermediate row max or denominator sums to HBM!"
                ],
                "code": {
                    "language": "python",
                    "title": "triton_fused_softmax.py",
                    "snippet": "import triton, triton.language as tl\n\n@triton.jit\ndef fused_softmax_kernel(out_ptr, in_ptr, stride, n_cols, BLOCK: tl.constexpr):\n    row = tl.program_id(0)\n    cols = tl.arange(0, BLOCK)\n    mask = cols < n_cols\n    x = tl.load(in_ptr + row * stride + cols, mask=mask, other=float(\"-inf\"))\n    num = tl.exp(x - tl.max(x, axis=0))\n    tl.store(out_ptr + row * stride + cols, num / tl.sum(num, axis=0), mask=mask)"
                },
                "key": "Mask out-of-bounds trailing lanes cleanly via `mask=cols < n_cols` whenever sizes aren't exact powers of 2.",
                "stats": {},
            },
            {
                "name": "Autotune",
                "tag": "SYSTEM",
                "title": "Decorator `@triton.autotune` searches optimal BLOCK_M, BLOCK_N & warps!",
                "body": [
                    "Hardware SRAM limits vary between T4, A100, and H100! Annotating candidate block sizes + <code>num_warps / num_stages</code> benchmarks automatically on first call cleanly caching the fastest silicon schedule!"
                ],
                "key": "Autotuning guarantees cross-GPU portability across different SRAM & register budgets.",
                "stats": {"tune": "@triton.autotune"},
            },
            {
                "name": "Tool choice",
                "tag": "CONCEPT",
                "title": "When to pick cuBLAS/FlashAttention libs vs Triton vs raw CUDA/CuTe",
                "body": [
                    "Always call vendor libraries first (cuBLAS / official FlashAttention-3!). Write Triton whenever fusing custom activations, norms, or novel attention masks cleanly; reserve raw CUTLASS/CuTe CUDA solely for bleeding-edge Hopper WGMMA/TMA assembly tuning!"
                ],
                "key": "Triton covers ~90% of custom ML kernel needs in a fraction of CUDA engineering time cleanly.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Part 8 Complete: Attention kernels & Triton mastery",
                "body": [
                    "Tile Q/K/V cleanly inside SRAM -> Online Softmax -> Block-level Triton + Autotune -> Next in Part 9 (`L090`), see how PyTorch compilers generate these graphs automatically!"
                ],
                "key": "Understanding FlashAttention + Triton connects high-level Transformers directly to silicon memory wires cleanly.",
                "stats": {},
            },
        ],
    },
    "graph-ir-rewrites-and-the-scheduler": {
        "summary": "Trace ML compiler frontends: capture eager ops cleanly into static SSA Graph IR, optimize via constant folding/CSE/fusion/BN-folding, plan buffer aliasing, and survive graph breaks.",
        "family": "gpu",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["ir", "SSA Graph IR"], ["fold", "Rewrites"], ["mem", "Buffer Reuse"], ["brk", "Graph Breaks"]],
        "prerequisite_slugs": ["pytorch", "jax-and-tinygrad", "decode-kernels-and-fusion"],
        "related_slugs": ["codegen-tiling-gpu-mapping", "cuda-basics"],
        "practical_applications": [
            "Speeding up PyTorch models 1.5–3x automatically cleanly via torch.compile (Dynamo + Inductor)",
            "Eliminating memory spills via static compiler buffer lifetime planning cleanly",
        ],
        "common_mistakes": [
            "Calling `print()` or `.item()` mid-forward inside `torch.compile`, shattering the static IR into slow un-fused graph breaks!",
            "Assuming compilers fuse across arbitrary data-dependent Python shapes cleanly without dynamic symint markers",
        ],
        "learn": [
            ["Explain eager op-by-op execution overhead motivating compiled execution", 1],
            ["Capture Python tensor code into typed Static Single Assignment (SSA) Graph IR", 2],
            ["Apply algebraic simplification, constant folding, DCE, and Common Subexpression Elim", 3],
            ["Fuse chains vertically & horizontally to slash slow HBM reads cleanly", 4],
            ["Fold Conv+BatchNorm cleanly and simplify layouts (NHWC vs NCHW) at compile time", 5],
            ["Optimize peak SRAM/VRAM via topological scheduling, buffer aliasing & zero graph breaks", 6],
        ],
        "steps": [
            {
                "name": "Eager overhead",
                "tag": "PROBLEM",
                "title": "Eager execution inspects every op blindly one step at a time",
                "body": [
                    "Running <code>y = relu(x * a + b)</code> eagerly triggers 3 separate Python calls and 3 full HBM tensor round-trips cleanly because op #1 has no clue op #2 immediately reads it!"
                ],
                "key": "Whole-graph visibility unlocks cross-operator fusion and global memory lifetime reuse cleanly.",
                "stats": {},
            },
            {
                "name": "Capture SSA IR",
                "tag": "CONCEPT",
                "title": "Capture operations into an explicit typed SSA computation graph",
                "body": [
                    "Frontends like <code>TorchDynamo</code> or JAX tracing convert tensor flow cleanly into a DAG in Static Single Assignment (SSA) form where every tensor node carries known shape, stride, and dtype metadata cleanly."
                ],
                "key": "Tracing/bytecode interception builds clean pure IR graphs without rewriting user PyTorch code cleanly.",
                "stats": {"ir": "TorchDynamo FX"},
            },
            {
                "name": "Fold / DCE / CSE",
                "tag": "SYSTEM",
                "title": "Classical compiler cleanups: Constant Folding, Dead-Code & CSE",
                "body": [
                    "Precompute static RoPE sin/cos tables at compile time (<code>Constant Folding</code>), drop unused diagnostic branches cleanly (<code>DCE</code>), and merge duplicate expressions computed twice cleanly (<code>CSE</code>)!"
                ],
                "key": "Clean algebraic passes shrink graphs cleanly before expensive Fusion & Codegen even begin.",
                "stats": {},
            },
            {
                "name": "Op Fusion",
                "tag": "SYSTEM",
                "title": "Operator fusion merges pointwise chains & reductions into 1 single pass!",
                "body": [
                    "Both vertical producer-consumer fusion (<code>add -> gelu -> mul</code>) AND horizontal sibling fusion (two projections sharing the SAME input read) coalesce cleanly inside single registers cleanly!"
                ],
                "key": "Operator fusion is consistently the #1 compiler win across memory-bound layers cleanly.",
                "stats": {},
            },
            {
                "name": "BN & Algebra",
                "tag": "MATH",
                "title": "Algebraic & inference rewrites: fold Conv+BatchNorm cleanly into 1 Conv!",
                "body": [
                    "At inference, linear <code>Conv</code> followed directly by affine frozen <code>BatchNorm</code> folds analytically into updated Conv weights + bias cleanly—eliminating the entire Norm op completely at zero accuracy loss!"
                ],
                "code": {
                    "language": "python",
                    "title": "bn_conv_fold.py",
                    "snippet": "def fold_linear_bn(W, b_lin, gamma, beta, mean, var, eps=1e-5):\n    inv_std = gamma / ((var + eps) ** 0.5)\n    W_fused = W * inv_std[:, None]\n    b_fused = beta + (b_lin - mean) * inv_std\n    return W_fused, b_fused  # exact affine collapse cleanly!"
                },
                "key": "Compilers also rewrite layouts cleanly (NCHW -> NHWC) matching hardware Tensor Core preferences.",
                "stats": {"fold": "Zero-op BN fold"},
            },
            {
                "name": "Memory plan",
                "tag": "SYSTEM",
                "title": "Static liveness analysis recycles dead memory buffers without malloc overhead",
                "body": [
                    "Knowing exact graph boundaries lets the compiler detect when Buffer A dies permanently after op 4—aliasing op 8 directly onto the identical VRAM address cleanly with zero allocator overhead!"
                ],
                "key": "Liveness reuse slashes peak workspace RAM cleanly.",
                "stats": {"mem": "In-place alias"},
            },
            {
                "name": "Scheduling",
                "tag": "MATH",
                "title": "Topological execution ordering changes peak intermediate memory wildly!",
                "body": [
                    "Executing all parallel wide branches upfront keeps 10 giant tensors alive simultaneously! Depth-first execution finishes branch 1 cleanly down to a tiny scalar before starting branch 2—shrinking peak VRAM dramatically cleanly!"
                ],
                "key": "Smart graph schedulers minimize peak live tensor footprint cleanly.",
                "stats": {},
            },
            {
                "name": "Graph breaks",
                "tag": "PITFALL",
                "title": "Graph breaks & dynamic shape guards shatter compiler optimizations!",
                "body": [
                    "Calling <code>.item()</code>, Python <code>if x.sum() > 0:</code>, or unsupported external C-APIs forces TorchDynamo cleanly to split the graph into disjoint fragments paying CPU overhead between fragments! Inspect cleanly with <code>TORCH_LOGS=graph_breaks</code>!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does inserting `if tensor.max() > 1.0: ...` or `print(loss.item())` inside a `torch.compile()` model forward method hurt speedup sharply?",
                    "options": [
                        "Data-dependent Python branching / host synchronization forces a Graph Break, cutting the single optimizable IR graph cleanly into tiny disconnected compiled islands interrupted by eager Python cleanly",
                        "It flips gradients from FP32 back into INT4 cleanly",
                        "It crashes CUDA Drivers cleanly",
                        "It disables weight initialization completely"
                    ],
                    "correct_index": 0,
                    "hint": "Compilable graphs cannot trace runtime values sitting on GPU into host Python `if` control flow without pausing cleanly!",
                    "explanation": "Eliminate mid-forward .item() / data-dependent Python branches (use `torch.where` cleanly instead) so TorchDynamo captures one uninterrupted whole graph."
                },
                "key": "Use branchless `torch.where` cleanly instead of Python `if` on tensor values inside compiled graphs.",
                "stats": {"brk": "Use torch.where"},
            },
            {
                "name": "Dynamic shapes",
                "tag": "SYSTEM",
                "title": "Symbolic shapes (`SymInt`) compile once cleanly across varying sequence lengths!",
                "body": [
                    "Tracking symbolic dimensions avoids recompiling cleanly on every sequence length 511, 512, 513!"
                ],
                "key": "Mark dynamic axes explicitly cleanly when serving variable chat/batch sizes.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Frontend Graph Compiler stack cleanly summarized",
                "body": [
                    "Capture FX/SSA IR -> Fold/DCE/Fuse ops -> Plan memory aliasing -> Eliminate graph breaks -> Now lower loops straight onto GPU hardware in `L091 Codegen`!"
                ],
                "key": "Clean static graphs unlock automatic hardware fusion cleanly without writing manual C++.",
                "stats": {},
            },
        ],
    },
    "codegen-tiling-gpu-mapping": {
        "summary": "Lower abstract MLIR/Inductor tensor graphs cleanly down to machine code via loop tiling, vectorization, shared-memory staging, Tensor Core MMA, and TorchInductor Triton emission.",
        "family": "gpu",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["loop", "Loop Nest"], ["tile", "Cache Tiles"], ["mma", "Tensor Core"], ["ind", "Inductor->Triton"]],
        "prerequisite_slugs": ["graph-ir-rewrites-and-the-scheduler", "cuda-intermediate", "attention-kernels-and-triton"],
        "related_slugs": ["latency-throughput-and-the-roofline", "cuda-basics"],
        "practical_applications": [
            "Inspecting TorchInductor's auto-generated readable Python/Triton kernels cleanly via `TORCH_COMPILE_DEBUG=1`",
            "Targeting heterogeneous NPUs, TPUs, and GPUs seamlessly from unified MLIR scheduling dialects",
        ],
        "common_mistakes": [
            "Assuming compilers magically generate Tensor Core peaks cleanly across bizarre odd unaligned matrix strides (use multiples of 16/64!)",
            "Never inspecting compiler-emitted code when torch.compile fails to beat eager on irregular shapes",
        ],
        "learn": [
            ["Lower declarative tensor expressions cleanly into nested explicit index loops", 1],
            ["Apply loop tiling (blocking) cleanly for cache & register reuse", 2],
            ["Reorder memory strides, unroll inner bounds, and emit SIMD vector loads", 3],
            ["Bind parallel outer loops cleanly onto GPU thread blocks and warps", 4],
            ["Stage reused tiles in SRAM + map inner tiles directly onto Tensor Core MMA", 5],
            ["Navigate TorchInductor's pipeline emitting tuned Python Triton code cleanly", 8],
        ],
        "steps": [
            {
                "name": "IR -> Loops",
                "tag": "CONCEPT",
                "title": "From abstract Matmul/Elementwise Graph IR down to explicit index loop nests",
                "body": [
                    "Every tensor operator expands mathematically cleanly into nested <code>for (m, n, k)</code> loops indexing flat linear strides—the exact starting point of polyhedral / Halide / TVM schedules!"
                ],
                "key": "Notice loop calculation order (schedule) alters speed 100x while keeping exact mathematical output identical!",
                "stats": {"loop": "Index Nests"},
            },
            {
                "name": "Loop tiling",
                "tag": "MATH",
                "title": "Split giant loops cleanly into nested outer-tile + inner-tile cache blocks",
                "body": [
                    "Break <code>for i in 0..4096</code> cleanly into outer <code>i_outer by 64</code> + inner <code>i_inner in 0..64</code>—guaranteeing working tiles fit comfortably inside fast cache/SRAM cleanly!"
                ],
                "key": "Splitting & reordering loops cleanly maps identical math seamlessly onto tiered cache hierarchies.",
                "stats": {"tile": "Cache / SRAM Blocks"},
            },
            {
                "name": "Vectorize",
                "tag": "SYSTEM",
                "title": "Loop reorder (stride-1 innermost) + Unroll + 128-bit Vector Loads",
                "body": [
                    "Permute loops so contiguous memory stride-1 dims always sit innermost cleanly, unroll small fixed inner steps to fill hardware pipelines, and emit wide <code>float4 / vectorised</code> instructions moving 16 bytes cleanly per load!"
                ],
                "key": "Never run stride-large dims innermost during vectorization or cache lines thrash cleanly.",
                "stats": {},
            },
            {
                "name": "Bind GPU",
                "tag": "SYSTEM",
                "title": "Bind outer loops cleanly to Grid Blocks and inner loops to Threads/Warps",
                "body": [
                    "Codegen explicitly tags outer tile indices onto <code>blockIdx.x / y</code> across SMs while binding vectorized innermost loads cleanly across consecutive threads cleanly!"
                ],
                "key": "Separating algorithmic definition cleanly from loop-to-hardware binding enables targeting CPU AVX-512 vs NVIDIA CUDA from ONE IR cleanly.",
                "stats": {},
            },
            {
                "name": "SRAM stage",
                "tag": "SYSTEM",
                "title": "Insert shared-memory prefetch staging & async barrier swaps automatically",
                "body": [
                    "Codegen inserts cooperative HBM->SRAM copy buffers + XOR bank-conflict swizzled index layouts + double-buffered async copies cleanly!"
                ],
                "key": "Compilers emit swizzled bank-free indices error-free cleanly without manual human pointer math.",
                "stats": {},
            },
            {
                "name": "Register tile",
                "tag": "MATH",
                "title": "Micro-kernel register tiling keeps inner products completely register-resident",
                "body": [
                    "Each thread holds a small e.g. <code>8x8</code> mini-accumulator inside ultra-fast private registers—performing 64 outer-product FMAs from just 16 loaded floats!"
                ],
                "key": "Register blocking maximizes arithmetic reuse cleanly at the very top of the memory pyramid.",
                "stats": {},
            },
            {
                "name": "Tensor Cores",
                "tag": "SYSTEM",
                "title": "Lower inner register micro-tiles onto hardware Tensor Core MMA ops!",
                "body": [
                    "Instead of scalar multiply-add instructions, map fixed e.g. <code>16x8x16</code> tiles straight onto Hopper/Ampere matrix-multiply-accumulate hardware units—blasting ~10x more FLOPs cleanly (keep hidden widths aligned cleanly to multiples of 8/16/64!)!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why do ML compilers and Tensor Core libraries advise sizing LLM hidden dims, batch sizes, and vocabulary counts as clean multiples of 64 or 128?",
                    "options": [
                        "Hardware Tensor Core MMA tile instructions & 128-byte coalesced memory bursts execute at peak speed cleanly only when aligned cleanly to power-of-2 tile widths without unaligned partial masks!",
                        "GPUs throw hardware divide-by-zero cleanly on odd numbers",
                        "Odd widths double cross-entropy loss mathematically",
                        "Padding eliminates gradient descent cleanly"
                    ],
                    "correct_index": 0,
                    "hint": "Padding V=50257 up cleanly to V=50304 in GPT-2 gave massive real throughput wins because 50304 divides cleanly by 64!",
                    "explanation": "Aligning GEMM dimensions (like 50,257 -> 50,304) prevents falling back off fast aligned Tensor Core kernels onto slower ragged tail tiles cleanly."
                },
                "key": "Even simple vocab padding (50,257 -> 50,304 cleanly div by 64!) jumps throughput ~15–25% cleanly!",
                "stats": {"mma": "Multiple of 64/128"},
            },
            {
                "name": "Cost search",
                "tag": "CONCEPT",
                "title": "Navigate huge schedule search spaces cleanly via learned cost models",
                "body": [
                    "Millions of tiling splits, loop orders, and unroll combos exist cleanly per shape—TVM Ansor / Triton autotuners prune invalid sizes fast cleanly using hardware cost estimators!"
                ],
                "key": "Automated search discovers subtle non-obvious schedules faster than manual hand tuning.",
                "stats": {},
            },
            {
                "name": "Inductor->Triton",
                "tag": "CODE",
                "title": "How PyTorch Inductor cleanly writes readable Triton kernels automatically",
                "body": [
                    "TorchInductor converts PyTorch FX graphs down cleanly into simple loop IR -> fuses pointwise + reduction loops -> emits clean readable Python <code>@triton.jit</code> source code directly to cache!"
                ],
                "code": {
                    "language": "python",
                    "title": "torch_compile_inductor.py",
                    "snippet": "import torch\n\n@torch.compile(mode=\"max-autotune\")  # Inductor emits Triton fused kernels + CUDA graphs cleanly!\ndef fused_gelu_bias(x, w, bias):\n    return torch.nn.functional.gelu(x @ w + bias)"
                },
                "key": "Inspect generated code directly cleanly via TORCH_LOGS='output_code' to learn compiler tricks firsthand!",
                "stats": {"ind": "Inductor -> Triton"},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Part 9 Complete: End-to-End Compiler Stack",
                "body": [
                    "PyTorch FX Graph -> Fusion & Aliasing Rewrites -> Loop Tiling & Vectorization -> SRAM & Tensor Core Lowering -> Tuned Triton/PTX! Next in Part 10 (`L092`), tackle AI Safety, Privacy & Launch Governance!"
                ],
                "key": "Modern ML systems stand on two pillars: compiler automation + hardware-aware architecture.",
                "stats": {},
            },
        ],
    },
    "proxies-privacy-fairness-and-gates": {
        "summary": "Build safe responsible AI releases: stop Goodhart proxy gaming, protect PII & membership via k-anonymity/DP-SGD, navigate fairness impossibility tradeoffs, and enforce launch gates.",
        "family": "pipeline",
        "view_box": "0 0 920 520",
        "mobile_view_box": "0 0 400 472",
        "legend": [["var(--vio)", "proxy vs true goal"], ["var(--ok)", "privacy & fairness"], ["var(--acc)", "red-team launch gates"]],
        "chips": [["good", "Proxy vs Goal"], ["priv", "DP-SGD (eps)"], ["fair", "Calib vs Parity"], ["gate", "Release Gates"]],
        "prerequisite_slugs": ["evaluating-llms", "a-b-testing-and-drift-monitoring"],
        "related_slugs": ["agents-and-tool-use", "preference-alignment-rlhf-dpo"],
        "practical_applications": [
            "Preventing engagement-bait recommendation collapse and PII training-data extraction leaks",
            "Gating regulated healthcare/credit/enterprise LLM deployments cleanly with automated CI red-teaming",
        ],
        "common_mistakes": [
            "Dropping protected columns (`race`, `gender`) blindly ('fairness through unawareness')—zip code & purchase history still reconstruct them cleanly!",
            "Optimizing raw click rate without long-term retention & satisfaction guardrails -> instant clickbait Goodhart drift!",
        ],
        "learn": [
            ["Explain Goodhart's Law: when noisy metrics break under intense optimization", 1],
            ["Understand why offline metrics diverge from online human impact", 2],
            ["Debunk 'fairness through unawareness' (proxy reconstruction cleanly via correlated columns)", 3],
            ["Compare PII redaction, k-anonymity, and Differential Privacy (eps, delta) DP-SGD", 4],
            ["Measure confusion-matrix fairness definitions & prove impossibility tradeoffs", 7],
            ["Design multi-layer automated launch gates, red-teaming, and kill switches cleanly", 9],
        ],
        "steps": [
            {
                "name": "Goodhart proxy",
                "tag": "CONCEPT",
                "title": "A measurable proxy metric is never identical cleanly to your true human goal",
                "body": [
                    "You truly want healthy long-term user satisfaction, yet optimize short-term <code>clicks</code>! Goodhart's Law warns: when a proxy becomes an intense optimization target, models exploit the divergence gap via sensationalism cleanly."
                ],
                "key": "Always counterbalance short-term click/reward proxies with long-term retention & quality guardrails.",
                "stats": {"good": "Proxy != True Goal"},
            },
            {
                "name": "Offline vs Online",
                "tag": "DIAGNOSIS",
                "title": "Offline holdout AUC improves cleanly while online satisfaction drops!",
                "body": [
                    "Historical click logs only test what old policies displayed cleanly—ignoring novel feedback distortion, UI position changes, and latency drops unless tested cleanly via controlled online A/B + shadow canary evals."
                ],
                "key": "Offline metrics screen candidates; online randomized tests prove real human value cleanly.",
                "stats": {},
            },
            {
                "name": "Proxy leak trap",
                "tag": "PITFALL",
                "title": "Deleting 'gender' or 'race' columns cleanly fails due to correlated proxy features!",
                "body": [
                    "Dropping explicit sensitive attributes ('fairness through unawareness') still leaves zip code, school name, income patterns, and browsing times reconstructing protected groups accurately—AND removes your ability to even measure demographic bias cleanly!"
                ],
                "key": "Measure fairness explicitly across protected attributes during audits cleanly rather than running blind!",
                "stats": {},
            },
            {
                "name": "PII & k-anon",
                "tag": "SYSTEM",
                "title": "Scrub PII cleanly—and understand why naive 'anonymization' re-identifies fast",
                "body": [
                    "Just <code>ZIP + Birthdate + Gender</code> uniquely re-identifies <code>87%</code> of people cleanly! Requiring <code>k-anonymity</code> (every quasi-identifier combo matches at least <code>k</code> rows) plus scrubbing names/emails/keys before training stops trivial linkage leaks."
                ],
                "key": "Hash/scrub secrets and rare verbatim strings cleanly BEFORE tokenization and pretraining!",
                "stats": {},
            },
            {
                "name": "Mem Inf & DP",
                "tag": "SYSTEM",
                "title": "Membership Inference & Differential Privacy (DP-SGD + Federated Learning)",
                "body": [
                    "Overfit models memorize rare training secrets verbatim cleanly—allowing attackers to verify whether Patient X sat inside your training hospital split (<code>Membership Inference</code>)! <code>DP-SGD</code> clips per-example gradient norms cleanly and injects calibrated Gaussian noise limiting individual influence cleanly within budget <code>epsilon</code>!"
                ],
                "key": "Per-sample clipping + calibrated Gaussian noise mathematically bounds individual memorization cleanly.",
                "stats": {"priv": "DP-SGD (eps, delta)"},
            },
            {
                "name": "Rand Response",
                "tag": "MATH",
                "title": "Differential Privacy intuition cleanly via Randomized Response coin flips",
                "body": [
                    "Flip a secret coin before answering sensitive surveys—guaranteeing plausible deniability cleanly for any single person while letting exact true aggregate percentages be recovered cleanly across large populations!"
                ],
                "key": "Differential Privacy protects individuals provably while preserving population statistics.",
                "stats": {},
            },
            {
                "name": "Fairness metrics",
                "tag": "MATH",
                "title": "Audit Confusion-Matrix Fairness: Demographic Parity, Equalized Odds, Calibration",
                "body": [
                    "Check group parity across: (1) <code>Demographic Parity</code> (equal positive approval rates), (2) <code>Equalized Odds</code> (equal TPR & FPR across groups), and (3) <code>Calibration</code> (<code>score = 0.80</code> means exact 80% true rate in every group!)."
                ],
                "key": "Choose fairness definitions explicitly cleanly based on domain harm (lending access vs false criminal alerts).",
                "stats": {},
            },
            {
                "name": "Impossibility",
                "tag": "MATH",
                "title": "Chouldechova/Kleinberg Impossibility: you CANNOT satisfy every fairness metric simultaneously!",
                "body": [
                    "Whenever two protected populations have unequal true underlying base rates cleanly, no imperfect classifier can achieve equal Calibration, equal False-Positive Rate, AND equal False-Negative Rate all at once! Organizations must explicitly choose & justify ethical policy tradeoffs."
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does simply deleting sensitive attributes (race/gender) from a tabular credit model fail as a fairness defense cleanly?",
                    "options": [
                        "Correlated proxy features (zip code, income patterns, school, device) reconstruct sensitive attributes implicitly while removing visibility needed to measure disparate impact cleanly",
                        "Models crash unless every string column stays categorical",
                        "Deleting columns converts logistic regression cleanly into SVM",
                        "Fairness impossible theorem guarantees 100% accuracy cleanly"
                    ],
                    "correct_index": 0,
                    "hint": "Think correlated redundant predictors (`L007 VIF`) + inability to audit blind!",
                    "explanation": "Fairness through unawareness hides demographic disparities without fixing proxy correlation; keep sensitive groups isolated for auditing and post-processing calibration."
                },
                "code": {
                    "language": "python",
                    "title": "dp_sgd_clip_noise.py",
                    "snippet": "import torch\n\ndef dp_aggregate_grads(per_sample_grads, max_norm=1.0, noise_mult=0.8):\n    # Clip EACH individual example gradient independently before averaging + Gaussian noise\n    norms = per_sample_grads.flatten(1).norm(2, dim=1).clamp(min=1e-6)\n    scales = torch.clamp(max_norm / norms, max=1.0).view(-1, *([1]*(per_sample_grads.ndim - 1)))\n    clipped_mean = (per_sample_grads * scales).mean(dim=0)\n    return clipped_mean + torch.randn_like(clipped_mean) * (noise_mult * max_norm / len(per_sample_grads))"
                },
                "key": "Algorithmic fairness requires explicit domain tradeoff decisions—no math trick fixes unequal base rates magically.",
                "stats": {"fair": "Explicit Tradeoffs"},
            },
            {
                "name": "Launch gates",
                "tag": "SYSTEM",
                "title": "Layered launch gates: automated red-team, guardrails, canary & kill switch",
                "body": [
                    "Block deployment unless passing automated injection/jailbreak probes, subgroup error slices, PII output scanners, shadow drift checks—plus instant config feature-flag kill switches in production!"
                ],
                "key": "Defense in depth pairs input/output deterministic classifiers cleanly with aligned weights & rollbacks.",
                "stats": {"gate": "Red-Team + Flag Gate"},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Part 10 Complete: Responsible AI Governance",
                "body": [
                    "Watch Goodhart proxies -> scrub PII + DP-SGD bounds -> audit group slices explicitly -> automate pre-launch red-team gates! Next in Part 11 Toolbox (`L093`), sharpen SQL, pandas, DSA, and Robotics math!"
                ],
                "key": "Safety & governance are engineering requirements measured inside CI, not afterthought checklists.",
                "stats": {},
            },
        ],
    },
}
