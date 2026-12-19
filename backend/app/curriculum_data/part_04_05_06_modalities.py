"""Lessons L066-L078: Part 4 Diffusion & World Models + Part 5 RL + Part 6 Graph Neural Networks."""

LESSONS_PART_04_05_06: dict[str, dict] = {
    "diffusion-ddpm-to-flow-matching": {
        "summary": "Generate sharp photorealistic media via Gaussian forward noising, closed-form alpha_bar jumps, U-Net/DiT denoising, Latent VAE compression, CFG, DDIM/ODE sampling, and Rectified Flow.",
        "family": "neural",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["fwd", "Noise Jump"], ["net", "U-Net / DiT"], ["cfg", "CFG Guidance"], ["flow", "Flow Matching"]],
        "prerequisite_slugs": ["autoencoders-vaes-gans-and-contrastive-learning", "the-transformer-block"],
        "related_slugs": ["video-world-models-and-latent-actions", "multimodal-models"],
        "practical_applications": [
            "Text-to-image synthesis (Flux, Stable Diffusion 3, Imagen) in 4–30 ODE steps",
            "Image editing, ControlNet conditioning, and speech/molecule generation",
        ],
        "common_mistakes": [
            "Stepping training sequentially 1,000 times inside the GPU loop—alpha_bar closed-form formula jumps directly to any timestep t!",
            "Cranking Classifier-Free Guidance weight too high (>12) -> oversaturated crispy color burns",
        ],
        "learn": [
            ["Explain forward Gaussian corruption and learned reverse denoising", 1],
            ["Apply closed-form reparameterized x_t = sqrt(alpha_bar) x_0 + sqrt(1-alpha_bar) eps", 2],
            ["Contrast predicting epsilon noise, x_0 clean image, or velocity v targets", 3],
            ["Compress compute 48x via Latent Diffusion inside a perceptual VAE", 5],
            ["Sharpen prompt alignment cleanly via Classifier-Free Guidance (CFG)", 6],
            ["Accelerate sampling 50x via DDIM/ODE solvers and straight Rectified Flow paths", 8],
        ],
        "steps": [
            {
                "name": "Destroy/Undo",
                "tag": "CONCEPT",
                "title": "Destroy images gradually with noise, then train a net to reverse it",
                "body": [
                    "Rather than jumping directly from Gaussian noise to a 1024px portrait in one fragile step (like GANs), gradually add tiny noise bursts until only static remains—then learn tiny reverse denoising moves!"
                ],
                "key": "Smooth multi-step refinement eliminates GAN mode collapse and produces crisp fine details.",
                "stats": {},
            },
            {
                "name": "Closed-form jump",
                "tag": "MATH",
                "title": "Closed-form jump creates any noisy level x_t in one step!",
                "body": [
                    "Because sums of Gaussians stay Gaussian, define cumulative signal retention <code>alpha_bar_t</code>. Sample random noise <code>eps ~ N(0, I)</code> once and jump straight to step <code>t</code>: <code>x_t = sqrt(alpha_bar_t)*x_0 + sqrt(1 - alpha_bar_t)*eps</code>!"
                ],
                "key": "During training, sample random t cleanly per batch item without simulating 1,000 sequential steps!",
                "stats": {"fwd": "O(1) alpha_bar jump"},
            },
            {
                "name": "Predict noise",
                "tag": "MATH",
                "title": "Train network to guess the added noise epsilon from (x_t, t, prompt)",
                "body": [
                    "Predict <code>eps_hat = model(x_t, t, text_emb)</code> minimizing simple MSE <code>||eps - eps_hat||^2</code>! Notice guessing missing noise mathematically equals estimating the score gradient <code>grad log p(x_t)</code>!"
                ],
                "key": "Stable regression L2 objective replaces adversarial minimax loss completely.",
                "stats": {},
            },
            {
                "name": "Iterative sample",
                "tag": "SYSTEM",
                "title": "Inference peels noise off step-by-step from pure static",
                "body": [
                    "Start <code>x_T ~ N(0, I)</code>, call model at timestep <code>t</code>, step slightly toward clean manifold, add calibrated variance, repeat down to crisp <code>t = 0</code>."
                ],
                "key": "Original DDPM needed 1,000 steps; modern ODE samplers slash that to 15–30.",
                "stats": {},
            },
            {
                "name": "U-Net -> DiT",
                "tag": "SYSTEM",
                "title": "Backbone evolution: Conv U-Net skips -> Diffusion Transformers (DiT)",
                "body": [
                    "Early models used CNN U-Nets with text cross-attention; modern Flux/SD3 chop latent images into patches fed directly into pure <code>DiT</code> Transformers injecting timestep <code>t</code> via adaptive LayerNorm modulation (<code>adaLN-Zero</code>)!"
                ],
                "key": "DiT inherits exact Transformer hardware scaling cleanly over spatial image/video tokens.",
                "stats": {"net": "U-Net -> DiT"},
            },
            {
                "name": "Latent space",
                "tag": "SYSTEM",
                "title": "Stable Diffusion runs diffusion inside 8x compressed VAE latent space",
                "body": [
                    "Denoising raw <code>1024x1024x3</code> RGB pixels wastes FLOPs on imperceptible sub-pixel noise! Pretrain a perceptual VAE encoding images smoothly to <code>128x128x4</code> (~48x smaller!) -> diffuse inside compact latent space -> decode crisp pixels once cleanly at end!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does Latent Diffusion (Stable Diffusion / Flux) compress a 1024x1024 RGB image into a 128x128 latent tensor BEFORE running the diffusion denoiser?",
                    "options": [
                        "Pixel-space diffusion burns huge O(H*W) attention/conv compute on high-frequency imperceptible pixel noise; compact VAE latents shrink compute ~48x while preserving semantic layout",
                        "Neural networks cannot read values between 0 and 1 cleanly",
                        "VAE compression fixes prompt injection attacks",
                        "Latents increase generation steps to 10,000"
                    ],
                    "correct_index": 0,
                    "hint": "Compare (1024*1024*3) vs (128*128*4) element counts inside iterative 30-step loops!",
                    "explanation": "Separating perceptual pixel compression (VAE trained once) from semantic synthesis (Latent DiT) scales generation to high resolutions effortlessly."
                },
                "key": "Keep diffusion semantic inside compressed VAE space; leave fine high-freq texture decoding to the VAE.",
                "stats": {},
            },
            {
                "name": "CFG guidance",
                "tag": "CODE",
                "title": "Classifier-Free Guidance (CFG) steers sharply toward text prompts",
                "body": [
                    "Drop prompts randomly 10% of training so one net learns both conditioned and unconditioned predictions. At inference: <code>eps = eps_uncond + s * (eps_cond - eps_uncond)</code> (<code>s = 5..7.5</code>) extrapolating sharply along prompt fidelity!"
                ],
                "code": {
                    "language": "python",
                    "title": "flow_matching_and_cfg.py",
                    "snippet": "import torch\n\ndef flow_step(x_t, v_cond, v_uncond, dt, cfg_scale=5.0):\n    # Linear velocity ODE step + Classifier-Free Guidance extrapolation\n    v = v_uncond + cfg_scale * (v_cond - v_uncond)\n    return x_t + dt * v"
                },
                "key": "CFG costs 2x inference compute cleanly (cond + uncond batch), removable cleanly via guidance distillation.",
                "stats": {"cfg": "scale 5.0-7.5"},
            },
            {
                "name": "DDIM ODE",
                "tag": "MATH",
                "title": "Jump in 20 steps cleanly using deterministic DDIM / Probability Flow ODEs",
                "body": [
                    "Every stochastic diffusion process shares a deterministic Probability Flow ODE matching identical marginal densities cleanly—letting RK/DPM-Solver take big curved steps safely down to ~20 calls!"
                ],
                "key": "Deterministic ODE trajectories also unlock exact latent inversion for editing real images.",
                "stats": {},
            },
            {
                "name": "Flow matching",
                "tag": "SYSTEM",
                "title": "Rectified Flow Matching draws straight lines between noise and images!",
                "body": [
                    "Why follow curvy variance-preserving DDPM schedules that require jagged solver steps? Linear interpolation <code>x_t = t * x_1 + (1 - t) * x_0</code> trains the net simply to predict constant straight velocity <code>v = x_1 - x_0</code>—enabling giant crisp ODE steps in just 4–15 steps cleanly (SD3 / Flux)!"
                ],
                "key": "Straight velocity trajectories simplify training math cleanly AND accelerate few-step sampling dramatically.",
                "stats": {"flow": "v = x_1 - x_0"},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Modern visual generative stack summary",
                "body": [
                    "VAE latent compression + DiT backbone + straight Flow Matching velocities + CFG guidance. Next in `L067`, extend synthesis across time into Video and Interactive World Models!"
                ],
                "key": "Latent Flow-Matching DiTs represent the unified frontier of image, audio, and video generation.",
                "stats": {},
            },
        ],
    },
    "video-world-models-and-latent-actions": {
        "summary": "Scale diffusion to 3D spacetime video VAEs & DiTs, simulate RL policies inside Dreamer world models, infer unsupervised latent actions, and predict JEPA abstract latents.",
        "family": "neural",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["3dvae", "Causal 3D VAE"], ["wm", "World Model"], ["jepa", "JEPA Latent"], ["drift", "Error Drift"]],
        "prerequisite_slugs": ["diffusion-ddpm-to-flow-matching", "planning-and-dyna"],
        "related_slugs": ["frontier-architectures", "rl-systems-and-sim-to-real"],
        "practical_applications": [
            "Text/image-to-video synthesis (Sora, Veo, Wan) preserving physics & temporal consistency",
            "Sample-efficient robotics training by rolling out millions of simulated episodes inside a learned latent world",
        ],
        "common_mistakes": [
            "Compressing video frames individually via 2D VAEs -> flickering temporal jitter across every frame!",
            "Predicting raw stochastic pixels in long-horizon planning instead of abstract semantic embeddings (JEPA)",
        ],
        "learn": [
            ["Explain temporal consistency challenges separating video from independent images", 1],
            ["Compress 3D spacetime clips via causal 3D VAEs and spacetime DiT patches", 2],
            ["Contrast spatial vs temporal factorized vs full 3D spacetime attention", 3],
            ["Formulate learned dynamics models z_{t+1} = f(z_t, action_t) cleanly", 4],
            ["Train RL policies purely inside imagined Dreamer latent rollouts or MPC planning", 5],
            ["Discover latent action vocabularies & contrast pixel vs JEPA abstract prediction", 7],
        ],
        "steps": [
            {
                "name": "Image + Time",
                "tag": "PROBLEM",
                "title": "A video is not 24 independent images—temporal consistency breaks frame-by-frame!",
                "body": [
                    "Independent frame generation flickers hair textures and morphs hand shapes continuously. Videos need persistent 3D object permanence, smooth lighting physics, and massive data compression."
                ],
                "key": "Raw 1080p 30fps video swallows 50x more tokens than single photos cleanly.",
                "stats": {},
            },
            {
                "name": "3D VAE",
                "tag": "SYSTEM",
                "title": "Causal 3D VAEs compress both space (8x) AND time (4x) into spacetime tokens",
                "body": [
                    "Joint 3D spacetime convolutions compress 16 frames cleanly together into smooth temporal latents (~200x reduction!), keeping first frame sharp cleanly so both static photos and videos share one tokenizer cleanly!"
                ],
                "key": "Temporal VAE compression eliminates per-frame flicker and shrinks spacetime DiT length 4x–8x.",
                "stats": {"3dvae": "4x Time x 8x Space"},
            },
            {
                "name": "Spacetime Attn",
                "tag": "SYSTEM",
                "title": "How DiTs attend across space and time simultaneously",
                "body": [
                    "Either alternate cheaper Spatial-only + Temporal-only attention blocks (lower quadratic cost) OR run full 3D FlashAttention jointly across all spacetime patches using 3D Rotary Position Encodings (3D-RoPE)!"
                ],
                "key": "Full 3D attention captures fast moving objects smoothly when memory budgets permit.",
                "stats": {},
            },
            {
                "name": "World Model",
                "tag": "CONCEPT",
                "title": "A World Model predicts future environment state conditioned on actions",
                "body": [
                    "Unlike passive text-to-video, an interactive <code>World Model</code> observes state <code>z_t</code> + agent action <code>a_t</code> and predicts next latent state <code>z_{t+1}</code> + reward—turning raw video into a learned physics simulator!"
                ],
                "key": "Conditioning dynamics cleanly on agent actions lets AI simulate counterfactual outcomes before acting.",
                "stats": {"wm": "(z_t, a_t) -> z_{t+1}"},
            },
            {
                "name": "Dreamer RL",
                "tag": "SYSTEM",
                "title": "Dreamer trains actor policies inside millions of imagined latent dreams",
                "body": [
                    "Real robots move slowly and break joints cleanly! Learn a compact RSSM/world model from minimal real interactions -> hallucinate thousands of parallel trajectories strictly inside tiny fast latent GPU batches!"
                ],
                "key": "Latent imagination multiplies effective data efficiency 10x–100x on expensive physical tasks.",
                "stats": {},
            },
            {
                "name": "MPC planning",
                "tag": "CONCEPT",
                "title": "Or plan cleanly on-the-fly: simulate 50 candidate action sequences in imagination",
                "body": [
                    "Score multi-step imagined futures right now (Model Predictive Control / CEM) -> execute Step 1 -> re-observe real sensors -> re-plan!"
                ],
                "key": "Online re-planning corrects subtle simulator drift immediately at every real observation.",
                "stats": {},
            },
            {
                "name": "Latent actions",
                "tag": "CONCEPT",
                "title": "Latent Actions (Genie style) extract control tokens from unlabeled web video!",
                "body": [
                    "Millions of YouTube gameplay/robotics videos lack controller keylogs cleanly! Train an inverse dynamics encoder guessing compact discrete action code <code>a_t</code> explaining frame <code>t -> t+1</code> cleanly—unlocking interactive playable worlds from raw unlabeled video!"
                ],
                "key": "Unsupervised inverse dynamics discovers controllable action interfaces without manual keylog labels.",
                "stats": {},
            },
            {
                "name": "JEPA latents",
                "tag": "MATH",
                "title": "JEPA predicts abstract semantic representation—skipping unpredictable leaf noise!",
                "body": [
                    "If you try predicting every exact pixel of waving grass leaves in future road video, L2 blurs into gray haze! <code>Joint Embedding Predictive Architecture (I-JEPA / V-JEPA)</code> masks future patches and predicts their <code>abstract EMA encoder embedding z_{t+k}</code>—ignoring meaningless stochastic pixel noise cleanly!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does JEPA (Joint Embedding Predictive Architecture) predict masked target vectors in an abstract embedding space rather than raw RGB pixel reconstruction?",
                    "options": [
                        "Pixel-level losses waste capacity predicting chaotic unpredictable background noise (like trembling leaves) and blur uncertain futures; abstract representations predict purely semantic scene evolution cleanly",
                        "Pixels cannot be encoded inside float32 tensors",
                        "JEPA guarantees zero autoregressive compounding drift across 10,000 steps automatically",
                        "Abstract prediction replaces encoders with linear regression"
                    ],
                    "correct_index": 0,
                    "hint": "Notice what Contrastive/EMA embeddings discard (unimportant leaf/fabric grain) vs keep (car trajectory & lane geometry)!",
                    "explanation": "Predicting inside abstract encoder space frees world models cleanly from intractable stochastic pixel perfection (paired with anti-collapse EMA/variance penalties)."
                },
                "key": "Predict semantic meaning rather than stochastic pixels cleanly whenever building decision world models.",
                "stats": {"jepa": "Predict z_{t+k}"},
            },
            {
                "name": "Compounding drift",
                "tag": "PITFALL",
                "title": "Visual plausibility != physical law fidelity—rollout errors compound exponentially",
                "body": [
                    "A video might generate pretty lighting while hands clip cleanly through solid tables or cars vanish behind signs! Keep rollout horizons short, inject real sensor grounding continuously, and monitor physical conservation checks cleanly."
                ],
                "code": {
                    "language": "python",
                    "title": "latent_rollout_sim.py",
                    "snippet": "def imagine_trajectory(dyn_model, z_init, action_seq):\n    z, traj = z_init, []\n    for a in action_seq:\n        z = dyn_model(z, a)  # small single-step errors compound across long horizons!\n        traj.append(z)\n    return traj"
                },
                "key": "Compounding model drift caps how many imagined steps you can trust before checking reality.",
                "stats": {"drift": "Horizon limit"},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Video & World Models complete—next up: Part 5 Reinforcement Learning",
                "body": [
                    "Causal 3D VAE + DiT spacetime -> Action-conditioned World Models -> Dreamer latent RL & JEPA representations. Ready to formalize optimal decision making? Start `L068 Bandits`!"
                ],
                "key": "World models unite generative synthesis with sequential decision planning cleanly.",
                "stats": {},
            },
        ],
    },
    "bandits": {
        "summary": "Master single-state sequential decisions balancing exploration vs exploitation via sample averages, regret, epsilon-greedy, UCB optimism, Thompson sampling, and contextual bandits.",
        "family": "prob",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["reg", "Cumulative Regret"], ["eps", "Eps-Greedy"], ["ucb", "UCB Bonus"], ["ctx", "Contextual"]],
        "prerequisite_slugs": ["bayesian-inference"],
        "related_slugs": ["mdps-and-dynamic-programming", "hypothesis-testing-and-a-b-experiments"],
        "practical_applications": [
            "Real-time Netflix artwork/thumbnail optimization and adaptive ad/headline routing",
            "Dynamic cold-start item exploration outperforming static 50/50 A/B traffic waste",
        ],
        "common_mistakes": [
            "Evaluating logged historical bandit clicks naively without inverse-propensity logging (selection bias!)",
            "Keeping constant high epsilon=0.2 forever—burning 20% of revenue on clearly losing arms indefinitely",
        ],
        "learn": [
            ["Frame multi-armed bandits as repeated choice under unknown reward averages", 1],
            ["Track incremental sample-average updates incrementally cleanly", 2],
            ["Prove why pure greedy exploitation locks permanently onto unlucky early misses", 3],
            ["Measure bandit efficiency via cumulative Regret relative to the oracle best arm", 4],
            ["Compare Epsilon-Greedy, UCB optimism under uncertainty, and Thompson Sampling", 5],
            ["Extend arms cleanly using user context vectors vs static A/B tests", 8],
        ],
        "steps": [
            {
                "name": "3 banners",
                "tag": "PROBLEM",
                "title": "Three signup banners, 100 visitors—how do you learn while earning clicks?",
                "body": [
                    "Unlike offline labeled tables, every visitor chooses ONE banner—you NEVER learn what the two unshown banners would have scored on that same visitor!"
                ],
                "key": "Bandits learn strictly from partial counterfactual feedback cleanly.",
                "stats": {},
            },
            {
                "name": "Arm averages",
                "tag": "MATH",
                "title": "Update empirical click estimate incrementally in O(1)",
                "body": [
                    "Track pull counts <code>N(a)</code> and running average <code>Q(a) &lt;- Q(a) + (1 / N(a)) * (R - Q(a))</code> cleanly without storing growing reward arrays!"
                ],
                "key": "Incremental mean updates run in constant memory per arm.",
                "stats": {},
            },
            {
                "name": "Greedy lock-in",
                "tag": "PITFALL",
                "title": "Pure greedy selection locks permanently onto suboptimal arms!",
                "body": [
                    "If the genuinely 60%-CTR Banner C happens to miss its first two random visitors (`0/2 = 0%`) while mediocre 25% Banner A hits (`1/2 = 50%`), a greedy policy picks Banner A forever—never retrying C!"
                ],
                "key": "Zero exploration freezes unlucky cold-start estimates permanently.",
                "stats": {},
            },
            {
                "name": "Regret",
                "tag": "MATH",
                "title": "Grade exploration efficiency cleanly using Cumulative Regret",
                "body": [
                    "<code>Regret(T) = sum_{t=1}^T (p_best - p_chosen_t)</code> counts total clicks lost compared to magically knowing the true winning arm from day 1. Good algorithms earn sublinear <code>O(log T)</code> regret (wasting smaller fractions cleanly over time)!"
                ],
                "key": "Sublinear regret proves long-term exploration waste converges toward zero.",
                "stats": {"reg": "O(log T) target"},
            },
            {
                "name": "Epsilon-greedy",
                "tag": "SYSTEM",
                "title": "Epsilon-greedy explores randomly with small coin flip eps (decaying)",
                "body": [
                    "With probability <code>1 - eps</code> pull current best arm; with probability <code>eps = 0.1</code> pull randomly! Simple baseline—yet wastes equal random spins on a hopeless 2%-CTR loser cleanly!"
                ],
                "key": "Blind uniform exploration wastes traffic cleanly on confidently terrible arms.",
                "stats": {"eps": "Uniform random eps"},
            },
            {
                "name": "UCB optimism",
                "tag": "MATH",
                "title": "Upper Confidence Bound (UCB): be optimistic in the face of uncertainty!",
                "body": [
                    "Add an uncertainty bonus shrinking as <code>N_t(a)</code> grows: <code>score(a) = Q(a) + c * sqrt(ln(t) / N_t(a))</code>. Untried arms have massive bonus (tried fast!); proven duds shrink cleanly and get skipped!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does UCB (`Q(a) + c * sqrt(ln(t) / N(a))`) beat plain constant epsilon-greedy on multi-armed exploration?",
                    "options": [
                        "UCB directs exploration specifically toward under-sampled uncertain arms while quickly abandoning arms confidently proven poor cleanly",
                        "UCB deletes all exploration bonuses after 5 requests",
                        "UCB assumes every arm yields identical rewards",
                        "Epsilon-greedy requires running neural backprop on every click"
                    ],
                    "correct_index": 0,
                    "hint": "Notice sqrt(ln(t) / N(a)): tiny N(a) inflates optimism cleanly, whereas big N(a) with terrible Q(a) loses cleanly!",
                    "explanation": "Optimistic upper confidence directs exploration smartly cleanly yielding optimal O(log T) regret bounds."
                },
                "key": "UCB guarantees logarithmic regret deterministically without needing manual decay schedules.",
                "stats": {"ucb": "Q + c*sqrt(ln t/N)"},
            },
            {
                "name": "Thompson",
                "tag": "CODE",
                "title": "Thompson Sampling draws random samples from Beta posteriors natively",
                "body": [
                    "Maintain <code>Beta(wins+1, losses+1)</code> per arm -> sample one float cleanly per arm -> serve argmax! Wide uncertain posteriors win occasional draws cleanly, then tighten as evidence builds—super resilient cleanly under delayed batch updates!"
                ],
                "code": {
                    "language": "python",
                    "title": "ucb1_and_thompson.py",
                    "snippet": "import math, random\n\ndef ucb1_pick(q_vals, counts, total_t, c=1.4):\n    return max(range(len(q_vals)), key=lambda a: q_vals[a] + c * math.sqrt(math.log(max(total_t, 2)) / max(counts[a], 1)))\n\ndef thompson_pick(alphas, betas):\n    return max(range(len(alphas)), key=lambda a: random.betavariate(alphas[a], betas[a]))"
                },
                "key": "Thompson Sampling tolerates real-world batch delay far cleaner than deterministic UCB.",
                "stats": {},
            },
            {
                "name": "Contextual",
                "tag": "SYSTEM",
                "title": "Contextual Bandits personalize per user—crushing static A/B waste!",
                "body": [
                    "Sports banner wins morning mobile readers; movie banner wins evening TVs! Feed user feature vector <code>x_t</code> cleanly into <code>LinUCB / Neural Thompson</code> predicting per-arm reward cleanly. Save propensity probabilities <code>P(chosen | x_t)</code> for off-policy eval!"
                ],
                "key": "A/B tests freeze equal traffic split until fixed end dates; Contextual Bandits shift traffic toward winners live cleanly per segment!",
                "stats": {"ctx": "LinUCB / Propensity"},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Bandits are single-step MDPs—now add multi-step state transitions!",
                "body": [
                    "Immediate feedback -> Contextual Bandits (UCB/Thompson + logged propensities). Delayed action consequences altering future states -> full MDPs (`L069`)!"
                ],
                "key": "Bandits cure exploration waste cleanly whenever today's choice doesn't trap tomorrow's state.",
                "stats": {},
            },
        ],
    },
    "mdps-and-dynamic-programming": {
        "summary": "Formalize sequential RL cleanly with Markov Decision Processes (S, A, P, R, gamma), V & Q functions, Bellman expectation/optimality equations, and Policy/Value Iteration.",
        "family": "tree",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["mdp", "(S,A,P,R,g)"], ["gam", "Discount gamma"], ["bell", "Bellman Eq"], ["dp", "Value Iter"]],
        "prerequisite_slugs": ["bandits"],
        "related_slugs": ["monte-carlo-td-learning-and-n-step-methods", "planning-and-dyna"],
        "practical_applications": [
            "Warehouse path planning, inventory control, and elevator dispatching with known dynamics",
            "Theoretical spine underpinning Q-Learning, Actor-Critic, PPO, and AlphaZero MCTS",
        ],
        "common_mistakes": [
            "Confusing State Value V(s) (expected return from s) with Action Value Q(s, a) (expected return taking a first, then following pi)",
            "Setting discount gamma = 1.0 on infinite never-ending tasks -> diverging infinite cumulative returns!",
        ],
        "learn": [
            ["Explain the Markov property: future depends strictly on present state s_t", 1],
            ["List the 5 MDP components cleanly: States, Actions, Transitions P, Rewards R, gamma", 2],
            ["Compute discounted future return G_t = sum gamma^k * r_{t+k+1}", 3],
            ["Define policy pi(a|s), V^pi(s), and Q^pi(s, a) cleanly", 4],
            ["Write recursive Bellman Expectation & Optimality equations linking state to neighbors", 5],
            ["Solve tabular MDPs cleanly with Policy Iteration vs Value Iteration sweeps", 7],
        ],
        "steps": [
            {
                "name": "Robot grid",
                "tag": "CONCEPT",
                "title": "A robot stepping through grid rooms learns delayed action consequences",
                "body": [
                    "Turning left today changes what walls and gold coins stand ahead tomorrow—making every step depend cleanly on <code>present state s_t</code> (Markov property)."
                ],
                "key": "Markov means present state encodes all history relevant cleanly to predicting next state/reward.",
                "stats": {},
            },
            {
                "name": "5 ingredients",
                "tag": "MATH",
                "title": "Five pillars defining every MDP: (S, A, P, R, gamma)",
                "body": [
                    "<code>S</code> states, <code>A</code> actions, transition dynamics <code>P(s' | s, a)</code>, reward function <code>R(s, a, s')</code>, and discount <code>gamma in [0, 1)</code>."
                ],
                "key": "Separating transition physics P from goal preferences R keeps RL modular cleanly.",
                "stats": {"mdp": "(S, A, P, R, gamma)"},
            },
            {
                "name": "Return G_t",
                "tag": "MATH",
                "title": "Discounted return weights sooner rewards higher and caps infinite loops",
                "body": [
                    "<code>G_t = r_{t+1} + gamma*r_{t+2} + gamma^2*r_{t+3} + ...</code>. With <code>gamma = 0.99</code>, rewards stay convergent over infinite steps and prefer faster paths to goals cleanly."
                ],
                "key": "gamma = 0 becomes myopic bandit greed; gamma -> 1 optimizes ultra-long multi-turn plans cleanly.",
                "stats": {"gam": "0 <= gamma < 1"},
            },
            {
                "name": "pi, V, Q",
                "tag": "CONCEPT",
                "title": "Policy pi(a|s), State Value V(s), and Action Value Q(s, a)",
                "body": [
                    "<code>pi(a|s)</code> chooses actions; <code>V^pi(s)</code> measures expected future return starting at <code>s</code>; <code>Q^pi(s, a)</code> commits cleanly to action <code>a</code> FIRST then follows <code>pi</code> afterward—letting greedy acting pick <code>argmax_a Q(s, a)</code> cleanly without knowing <code>P</code>!"
                ],
                "key": "Acting from V(s) requires knowing physics P(s'|s,a); acting from Q(s,a) just takes argmax directly!",
                "stats": {},
            },
            {
                "name": "Bellman eq",
                "tag": "MATH",
                "title": "Bellman breaks infinite return neatly into one step + neighbor value",
                "body": [
                    "<code>V^pi(s) = sum_a pi(a|s) sum_{s'} P(s'|s,a) [ R + gamma * V^pi(s') ]</code>—turning infinite multi-step forecasting into an exact linear neighbor recurrence!"
                ],
                "key": "Every modern bootstrapping TD/Q-learning update descends cleanly from Bellman self-consistency.",
                "stats": {"bell": "R + gamma * V(s')"},
            },
            {
                "name": "Policy Eval",
                "tag": "SYSTEM",
                "title": "Iterative Bellman sweeps evaluate fixed policies cleanly until stable",
                "body": [
                    "Initialize <code>V_0 = 0</code> everywhere -> repeatedly overwrite each cell with its Bellman expectation across neighbors -> contraction guarantees unique fixed-point convergence cleanly!"
                ],
                "key": "gamma < 1 makes Bellman operators strict contractions converging uniquely cleanly.",
                "stats": {},
            },
            {
                "name": "Improvement",
                "tag": "SYSTEM",
                "title": "Acting greedily on current Q strictly improves (or keeps optimal) policy!",
                "body": [
                    "Policy Iteration alternates Evaluation (solve <code>V^pi</code>) and Greedy Improvement (<code>argmax_a Q(s,a)</code>) until zero arrows flip—provably finding exact global optimum cleanly!"
                ],
                "key": "Policy Evaluation + Greedy Improvement converge fast in surprisingly few outer policy steps.",
                "stats": {},
            },
            {
                "name": "Value Iteration",
                "tag": "CODE",
                "title": "Bellman Optimality updates V* directly with max_a in one sweep!",
                "body": [
                    "Skip full policy sweeps—plug <code>max_a</code> straight inside Bellman updates cleanly via <code>V(s) <- max_a sum P(s'|s,a) * [R + gamma * V(s')]</code> (Value Iteration)!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why is learning Q*(s, a) often more practical than learning ONLY V*(s) when you lack a true transition dynamics simulator P(s' | s, a)?",
                    "options": [
                        "Without transition dynamics P, V*(s) cannot tell you WHICH action leads to high-value neighbor states s', whereas argmax_a Q*(s, a) selects the optimal action directly!",
                        "V*(s) requires negative discount factors cleanly",
                        "Q*(s, a) ignores all future rewards beyond 1 step",
                        "Value iteration fails whenever actions >= 2"
                    ],
                    "correct_index": 0,
                    "hint": "From V*(s) alone, how do you know if pressing button A vs B lands you on the winning square without knowing P(s'|s,a)?",
                    "explanation": "Q(s, a) folds one step of transition dynamics cleanly into action values, letting model-free agents act via direct argmax over actions."
                },
                "code": {
                    "language": "python",
                    "title": "bellman_value_iteration.py",
                    "snippet": "def value_iteration_step(V, transitions, gamma=0.95):\n    # transitions[s][a] -> list of (prob, next_s, reward)\n    new_V = {}\n    for s, acts in transitions.items():\n        new_V[s] = max(sum(p * (r + gamma * V[ns]) for p, ns, r in outcomes) for outcomes in acts.values())\n    return new_V"
                },
                "key": "DP solves small exact MDPs cleanly—when transition model P is completely known!",
                "stats": {"dp": "max_a sweep"},
            },
            {
                "name": "Scaling limit",
                "tag": "PITFALL",
                "title": "Why DP tables break on Atari, Go (10^170 states), and Robotics",
                "body": [
                    "Exhaustive Bellman sweeps over every state fail cleanly when: (1) true physics <code>P</code> is unknown, OR (2) state space hits billions of pixels/continuous angles!"
                ],
                "key": "Real RL drops DP sweeps in favor of sampled interaction (MC/TD `L070`) + neural function approximation (`L071`).",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "MDP & Bellman foundations on one grid",
                "body": [
                    "Markov states + discount gamma + V/Q definitions + Bellman optimality sweeps -> next learn directly from experience WITHOUT transition maps in `L070`!"
                ],
                "key": "Every model-free and model-based RL algorithm cleanly approximates Bellman consistency.",
                "stats": {},
            },
        ],
    },
    "monte-carlo-td-learning-and-n-step-methods": {
        "summary": "Learn value functions strictly from raw sampled experience without dynamics P via Monte Carlo returns, TD(0) bootstrapping, SARSA vs Q-Learning, and n-step TD(lambda).",
        "family": "tree",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["mc", "Full Return G"], ["td", "Bootstrap TD"], ["q", "Q-Learn off"], ["nstep", "TD(lambda)"]],
        "prerequisite_slugs": ["mdps-and-dynamic-programming"],
        "related_slugs": ["function-approximation", "deep-rl-and-self-play-dqn-alphago", "policy-gradients-and-actor-critic"],
        "practical_applications": [
            "Model-free control whenever transition physics are unknown or intractable to model explicitly",
            "Balancing bias vs variance cleanly in Actor-Critic advantage targets via GAE / TD(lambda)",
        ],
        "common_mistakes": [
            "Applying Monte Carlo cleanly on never-ending continuous tasks that have no terminal episode boundary",
            "Assuming off-policy Q-Learning behaves identically to on-policy SARSA near catastrophic cliffs while still epsilon-exploring!",
        ],
        "learn": [
            ["Replace known DP transition sweeps with real sampled trajectory experience", 1],
            ["Contrast unbiased high-variance full Monte Carlo returns G_t against bootstrapping", 2],
            ["Compute online step-by-step TD(0) temporal-difference errors r + gamma*V(s') - V(s)", 3],
            ["Compare on-policy SARSA Q(s',a') against off-policy Q-learning max Q(s',a)", 4],
            ["Explain SARSA's cautious safe path vs Q-learning's risky cliff hug cleanly", 5],
            ["Bridge MC and TD smoothly using n-step returns and TD(lambda) eligibility traces", 7],
        ],
        "steps": [
            {
                "name": "No map",
                "tag": "PROBLEM",
                "title": "Learn optimal policies directly from interaction with ZERO map P",
                "body": [
                    "When you don't know physics transitions <code>P(s'|s,a)</code> beforehand, sample real steps <code>(s, a, r, s')</code> from the live world cleanly!"
                ],
                "key": "Model-free RL turns actual trial-and-error trajectories straight into value updates.",
                "stats": {},
            },
            {
                "name": "Monte Carlo",
                "tag": "CONCEPT",
                "title": "Monte Carlo waits until episode end, computes real return G_t, then averages",
                "body": [
                    "Play a whole game to finish -> sum actual discounted rewards backward <code>G_t</code> -> nudge <code>V(s_t) &lt;- V(s_t) + alpha*(G_t - V(s_t))</code>."
                ],
                "key": "Simple and model-free—yet helpless until complete episodes finish!",
                "stats": {"mc": "End-of-episode"},
            },
            {
                "name": "Bias/Var MC",
                "tag": "MATH",
                "title": "Full returns G_t are completely unbiased—yet wildly noisy!",
                "body": [
                    "One noisy dice roll 40 turns later shakes every earlier estimate cleanly—driving high return variance that demands tons of episodes!"
                ],
                "key": "Zero bias, high variance cleanly characterizes pure Monte Carlo targets.",
                "stats": {},
            },
            {
                "name": "TD(0)",
                "tag": "MATH",
                "title": "TD(0) learns immediately after ONE single step via bootstrapping!",
                "body": [
                    "Don't wait until game over! Use your current guess <code>V(s')</code> to build an instant bootstrapped target: <code>target = r + gamma * V(s')</code>. Temporal Difference error <code>delta = target - V(s)</code> updates online immediately at every tick!"
                ],
                "key": "Bootstrapping swaps noisy multi-turn futures cleanly for low-variance current estimates (mild initial bias, vastly faster learning).",
                "stats": {"td": "r + gamma*V(s')"},
            },
            {
                "name": "SARSA vs Q",
                "tag": "CODE",
                "title": "SARSA (on-policy) vs Q-Learning (off-policy greedy max)",
                "body": [
                    "<code>SARSA</code> updates using the exact exploratory action <code>a'</code> actually taken next: <code>r + gamma*Q(s', a')</code>. <code>Q-Learning</code> updates using hypothetical optimal <code>max_a Q(s', a)</code> regardless of random exploration moves!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does off-policy Q-Learning converge to walking right along a deadly cliff edge during epsilon-greedy exploration while on-policy SARSA chooses the safer wide detour?",
                    "options": [
                        "Q-Learning's `max_a Q(s',a)` target assumes flawless greedy play onward (ignoring exploratory random cliff jumps cleanly), whereas SARSA's `Q(s',a')` experiences & prices its own random epsilon slips into the cliff!",
                        "Q-Learning has zero learning rate near cliffs cleanly",
                        "SARSA always sets gamma = 0",
                        "SARSA cannot optimize continuous rewards"
                    ],
                    "correct_index": 0,
                    "hint": "Look at what happens at s' when epsilon randomly throws SARSA vs Q-Learning off the edge!",
                    "explanation": "On-policy SARSA values include exploratory epsilon mistakes; off-policy Q-Learning learns exact greedy optimum Q* cleanly while collecting higher online exploratory cliff penalties."
                },
                "code": {
                    "language": "python",
                    "title": "sarsa_vs_qlearning.py",
                    "snippet": "# Q-Learning (off-policy target uses max over next actions)\ntd_q = r + gamma * (0.0 if done else max(Q[s2].values()))\nQ[s][a] += alpha * (td_q - Q[s][a])\n\n# SARSA (on-policy target uses actual sampled next action a2)\ntd_s = r + gamma * (0.0 if done else Q[s2][a2])\nQ[s][a] += alpha * (td_s - Q[s][a])"
                },
                "key": "Off-policy Q-learning decouples behavior exploration from learned optimal target policy.",
                "stats": {"q": "max_a Q(s',a)"},
            },
            {
                "name": "Cliff walk",
                "tag": "DIAGNOSIS",
                "title": "Cliff walking reveals on-policy caution vs off-policy optimism",
                "body": [
                    "With <code>eps = 0.1</code> active, SARSA achieves higher *online training score* by walking safely away from cliffs; drop <code>eps -> 0</code> at test time and Q-Learning hugs the shortest optimal rim cleanly!"
                ],
                "key": "Distinguish training behavior safety from final greedy test evaluation cleanly.",
                "stats": {},
            },
            {
                "name": "Online vs Eval",
                "tag": "CONCEPT",
                "title": "Separate exploration behavior metrics from greedy target performance",
                "body": [
                    "Always evaluate learned policies deterministically alongside training exploration rewards."
                ],
                "key": "Exploratory dips don't automatically mean greedy policy degradation.",
                "stats": {},
            },
            {
                "name": "n-step",
                "tag": "MATH",
                "title": "n-step returns walk smoothly between TD(0) and Monte Carlo",
                "body": [
                    "Use <code>n = 3..5</code> real observed rewards cleanly BEFORE bootstrapping: <code>r_1 + gamma*r_2 + gamma^2*r_3 + gamma^3 * V(s_3)</code>—often beating both extremes cleanly!"
                ],
                "key": "Multi-step returns propagate crisp sparse rewards backward n times faster per step cleanly.",
                "stats": {"nstep": "n=3..5 bridge"},
            },
            {
                "name": "TD(lambda)",
                "tag": "MATH",
                "title": "TD(lambda) geometrically blends ALL n-step horizons simultaneously!",
                "body": [
                    "Weight n-step targets cleanly with factor <code>(1-lambda)*lambda^(n-1)</code> via fast eligibility traces cleanly (`lambda=0 -> TD(0)`, `lambda=1 -> MC`)—matching modern <code>GAE</code> advantage estimators cleanly!"
                ],
                "key": "lambda lets you smoothly dial bias against variance continuously in [0, 1].",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Sample, bootstrap, blend—now replace tables with neural networks (`L071`)!",
                "body": [
                    "Monte Carlo (unbiased, high var) + TD(0) (fast low var, biased) -> Q-Learning / SARSA -> n-step TD(lambda)."
                ],
                "key": "Bootstrapping + multi-step horizons power virtually every scalable RL algorithm.",
                "stats": {},
            },
        ],
    },
    "function-approximation": {
        "summary": "Scale value functions cleanly past lookup tables with linear tile coding and neural TD—understanding semi-gradient updates and the deadly triad instability.",
        "family": "neural",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["lin", "w^T phi(s)"], ["semi", "Semi-Gradient"], ["triad", "Deadly Triad"], ["fix", "Target + Replay"]],
        "prerequisite_slugs": ["monte-carlo-td-learning-and-n-step-methods", "neurons-activations-and-backprop"],
        "related_slugs": ["deep-rl-and-self-play-dqn-alphago", "policy-gradients-and-actor-critic"],
        "practical_applications": [
            "Preventing divergence cleanly inside Deep Q-Networks and continuous-control Critic networks",
            "Understanding why DQN relies on replay buffers and frozen/EMA target networks",
        ],
        "common_mistakes": [
            "Backpropagating TD error through BOTH predicted V(s) AND bootstrap target V(s') blindly without .detach() cleanly",
            "Combining function approximation + bootstrapping + off-policy updates without target/replay stabilization cleanly -> diverging to infinity!",
        ],
        "learn": [
            ["Explain why state-action lookup tables fail on continuous/pixel inputs", 1],
            ["Formulate parameterized value estimation minimizing weighted MSBE", 2],
            ["Represent states cleanly via linear features and overlapping tile coding", 3],
            ["Derive semi-gradient TD holding bootstrap target fixed via .detach()", 4],
            ["Diagnose the Deadly Triad (Approx + Bootstrapping + Off-policy) & Baird counterexample", 6],
            ["Apply target freeze, replay buffers, and soft Polyak averaging safely", 8],
        ],
        "steps": [
            {
                "name": "Table wall",
                "tag": "PROBLEM",
                "title": "Continuous physics & pixel screens never fit inside exact tabular arrays",
                "body": [
                    "Atari RGB screens hold more raw configurations than atoms in the universe; visiting exact floating-point coordinates twice never occurs cleanly!"
                ],
                "key": "We must generalize value estimates smoothly across similar unseen states using parameterized functions.",
                "stats": {},
            },
            {
                "name": "Parameterized V",
                "tag": "CONCEPT",
                "title": "Replace lookup tables with parameterized approximator V_hat(s; w)",
                "body": [
                    "Updating weight vector <code>w</code> shifts predictions simultaneously across related neighboring states—dramatically cutting sample needs while coupling previously independent cells!"
                ],
                "key": "Updating weight w on state A unavoidably nudges predictions on similar state B too.",
                "stats": {},
            },
            {
                "name": "Linear approx",
                "tag": "MATH",
                "title": "Linear value estimation: v_hat(s) = w^T phi(s)",
                "body": [
                    "Map state <code>s</code> into engineered feature vector <code>phi(s)</code> and predict dot product <code>w · phi(s)</code>—guaranteed uniquely convergent cleanly under on-policy TD!"
                ],
                "key": "On-policy linear TD carries crisp global convergence guarantees.",
                "stats": {"lin": "w^T phi(s)"},
            },
            {
                "name": "Tile coding",
                "tag": "CONCEPT",
                "title": "Tile coding creates sparse binary receptive-field grids cheaply",
                "body": [
                    "Overlay multiple slightly shifted coarse grids across 2D coordinates; active binary tiles give fast local generalization cleanly in O(k) dot additions!"
                ],
                "key": "Classic coarse-to-fine overlapping grids scale cleanly on low-dim continuous robotics.",
                "stats": {},
            },
            {
                "name": "Semi-gradient TD",
                "tag": "CODE",
                "title": "Semi-gradient TD freezes the bootstrap target with .detach()!",
                "body": [
                    "Minimize <code>0.5 * (target.detach() - V(s))^2</code>: pretend target <code>r + gamma * V(s')</code> is fixed ground truth rather than differentiating through <code>V(s')</code>! Stopping gradient back through the moving target prevents wild chasing oscillations cleanly."
                ],
                "code": {
                    "language": "python",
                    "title": "semi_gradient_td.py",
                    "snippet": "import torch, torch.nn.functional as F\n\ndef td_loss(v_net, target_net, s, r, s_next, done, gamma=0.99):\n    with torch.no_grad():  # Semi-gradient: NEVER differentiate through target!\n        target = r + gamma * (1.0 - done) * target_net(s_next)\n    return F.mse_loss(v_net(s), target)"
                },
                "key": "Semi-gradient TD updates fast and clean yet loses strict true-gradient descent guarantees off-policy.",
                "stats": {"semi": ".detach() target"},
            },
            {
                "name": "Neural critics",
                "tag": "CONCEPT",
                "title": "Swap linear phi(s) for deep MLPs/CNNs learning raw representations",
                "body": [
                    "Deep nets learn features directly from images/joint angles—yet nonlinear coupling introduces non-stationary feedback instability cleanly!"
                ],
                "key": "Moving network weights shifts both current values AND target predictions every update!",
                "stats": {},
            },
            {
                "name": "Deadly Triad",
                "tag": "PITFALL",
                "title": "WARNING: The Deadly Triad (Function Approx + Bootstrapping + Off-Policy)",
                "body": [
                    "Whenever ALL THREE combine simultaneously—(1) shared parameterized <code>function approximation</code>, (2) <code>bootstrapping</code> from V(s'), and (3) <code>off-policy</code> distribution mismatch—weights can spiral exponentially off to infinity even on deterministic MDPs!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Which three ingredients form Sutton & Barto's 'Deadly Triad' capable of making RL weights diverge unconditionally?",
                    "options": [
                        "Function approximation + Bootstrapping + Off-policy training",
                        "Dropout + BatchNorm + SGD",
                        "Softmax + CrossEntropy + ReLU",
                        "Monte Carlo + Greedy action + Tabular arrays"
                    ],
                    "correct_index": 0,
                    "hint": "Look at Baird's counterexample: linear shared weights + TD bootstrapping + sampling off-policy!",
                    "explanation": "Remove any ONE of the three (or stabilize via target freeze, replay, and gradient clipping) to tame divergence risk."
                },
                "key": "Always recognize off-policy bootstrapped deep RL as inherently prone to divergence unless tamed.",
                "stats": {"triad": "Approx+Boot+OffPol"},
            },
            {
                "name": "Baird",
                "tag": "DIAGNOSIS",
                "title": "Baird's counterexample proves even linear off-policy TD can blow up",
                "body": [
                    "A simple 7-state star MDP with clean linear weights still blasts Q-values to infinity under naive off-policy TD—proving instability isn't just a deep-net quirk!"
                ],
                "key": "Distribution mismatch between behavior policy and target policy amplifies bootstrapping errors cleanly.",
                "stats": {},
            },
            {
                "name": "Stay safe",
                "tag": "SYSTEM",
                "title": "How practitioners stabilize neural critics cleanly in production",
                "body": [
                    "Use: (1) frozen/EMA <code>target_net</code> (slow Polyak <code>tau = 0.005</code>), (2) uniform <code>Replay Buffer</code> breaking temporal correlation, (3) <code>LayerNorm</code> + Huber loss + clipped Bellman targets, and (4) conservative clipped double-Q (<code>TD3 / SAC</code>)!"
                ],
                "key": "Slow EMA target nets + Huber loss + LayerNorm tame Deadly Triad divergence reliably cleanly.",
                "stats": {"fix": "Target + Replay + LN"},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "From fragile tables to stabilized deep critics",
                "body": [
                    "Generalized features -> semi-gradient .detach() -> Deadly Triad awareness -> EMA targets + Replay -> see model-based imagination next in `L072` and DQN/AlphaGo in `L074`!"
                ],
                "key": "Stabilizing bootstrapped moving targets sits at the heart of Deep RL engineering.",
                "stats": {},
            },
        ],
    },
    "planning-and-dyna": {
        "summary": "Unite model-free RL with learned environment models via Dyna-Q imagined replay, prioritized sweeping, real-time MCTS tree planning, and compounding hallucination limits.",
        "family": "tree",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["mod", "Model P_hat,R_hat"], ["dyna", "Dyna-Q Loop"], ["prio", "Priority Sweep"], ["roll", "Short Horizon"]],
        "prerequisite_slugs": ["mdps-and-dynamic-programming", "monte-carlo-td-learning-and-n-step-methods"],
        "related_slugs": ["video-world-models-and-latent-actions", "deep-rl-and-self-play-dqn-alphago"],
        "practical_applications": [
            "Sample-efficient physical robotics where every real step costs minutes/wear cleanly",
            "Game-playing MCTS rollouts simulating lookahead lines on chess/Go/logic problems cleanly",
        ],
        "common_mistakes": [
            "Planning 50 imagined steps deep with an imperfect learned dynamics model -> policy exploits imaginary hallucinated shortcuts!",
            "Stopping environment exploration cleanly once the world model converges locally on an outdated layout",
        ],
        "learn": [
            ["Explain real-world sample scarcity motivating learned dynamics models", 1],
            ["Define an environment model predicting next state s' and reward r from (s, a)", 2],
            ["Integrate real acting, model learning, and imagined planning inside Dyna-Q", 3],
            ["Accelerate planning via Prioritized Sweeping over largest TD surprises", 5],
            ["Contrast background Dyna value updates against decision-time MCTS search", 6],
            ["Protect against compounding model inaccuracies and non-stationary shift", 8],
        ],
        "steps": [
            {
                "name": "Real cost",
                "tag": "PROBLEM",
                "title": "Real-world actions are slow, scarce, and costly",
                "body": [
                    "Running 10 million real physical robot grasps takes years! Extracting 50x more learning updates from every real experience saves months."
                ],
                "key": "Learned models turn rare real transitions cleanly into abundant imagined planning experience.",
                "stats": {},
            },
            {
                "name": "Model = map",
                "tag": "CONCEPT",
                "title": "A transition model mimics environment (s, a) -> (s', r) cleanly",
                "body": [
                    "Unlike model-free Q-learning (which throws transition pairs away after one update), model-based RL fits supervised dynamics predicting next state + reward."
                ],
                "key": "Supervised transition modeling learns environment physics directly from logged data cleanly.",
                "stats": {"mod": "(s, a) -> (s', r)"},
            },
            {
                "name": "Dyna idea",
                "tag": "SYSTEM",
                "title": "Dyna-Q updates Q-values simultaneously from reality AND imagination!",
                "body": [
                    "Take 1 real step -> update Q directly + record transition inside learned model -> run <code>K = 20</code> cheap simulated hallucinated steps inside RAM using the exact same Q-learning rule!"
                ],
                "key": "Dyna blurs model-based and model-free seamlessly cleanly inside one unified Q-table/network.",
                "stats": {"dyna": "1 real + K imag"},
            },
            {
                "name": "Dyna code",
                "tag": "CODE",
                "title": "Dyna-Q architecture cleanly in ~15 lines",
                "body": [
                    "Every single real step triggers K random previously visited state-action model queries propagating goal rewards cleanly throughout the entire maze immediately!"
                ],
                "code": {
                    "language": "python",
                    "title": "dyna_q_planning.py",
                    "snippet": "import random\n\ndef dyna_q_step(Q, model, s, a, r, s2, alpha=0.1, gamma=0.95, k_plan=20):\n    Q[s][a] += alpha * (r + gamma * max(Q[s2].values()) - Q[s][a])\n    model[(s, a)] = (r, s2)\n    keys = list(model.keys())\n    for _ in range(k_plan):\n        ms, ma = random.choice(keys)\n        mr, ms2 = model[(ms, ma)]\n        Q[ms][ma] += alpha * (mr + gamma * max(Q[ms2].values()) - Q[ms][ma])"
                },
                "key": "Notice how quickly rewards propagate backwards cleanly across 50 maze rooms in 1 episode with k_plan=20!",
                "stats": {},
            },
            {
                "name": "More steps?",
                "tag": "CONCEPT",
                "title": "More planning steps compress real sample needs dramatically",
                "body": [
                    "Increasing <code>K = 0 -> 50</code> shrinks real trials needed cleanly by an order of magnitude—until model inaccuracies limit further gain!"
                ],
                "key": "CPU/RAM planning replaces expensive real-world resets up to model quality ceilings.",
                "stats": {},
            },
            {
                "name": "Priority sweep",
                "tag": "SYSTEM",
                "title": "Prioritized Sweeping focuses imagination strictly on big TD surprises",
                "body": [
                    "Random uniform sampling wastes 90% of queries on already boring zero-error walls! Keep a max-heap prioritized by absolute TD surprise <code>|r + gamma max Q - Q|</code> propagating changes smoothly backwards along predecessor states!"
                ],
                "key": "Prioritized sweeps focus compute squarely on frontier discoveries.",
                "stats": {"prio": "Max-heap TD diff"},
            },
            {
                "name": "Decision search",
                "tag": "SYSTEM",
                "title": "Decision-time planning: MCTS simulates lookahead from right here right now",
                "body": [
                    "Instead of updating global value tables in the background, <code>Monte Carlo Tree Search (MCTS)</code> expands thousands of forward lookahead rollouts specifically from current board state <code>s_t</code> cleanly before choosing the next move!"
                ],
                "key": "Background Dyna improves global parameters; MCTS buys surgical accuracy right now for critical states.",
                "stats": {},
            },
            {
                "name": "Stale models",
                "tag": "PITFALL",
                "title": "Outdated or wrong models corrupt imagined policies badly",
                "body": [
                    "If an obstacle moves or shortcut opens, naive Dyna-Q keeps hallucinating the stale map forever! <code>Dyna-Q+</code> adds gentle recency-scaled bonus rewards onto unvisited transitions encouraging re-verification cleanly."
                ],
                "key": "Non-stationary worlds demand continual curiosity revisiting unverified transitions cleanly.",
                "stats": {},
            },
            {
                "name": "Horizon errors",
                "tag": "PITFALL",
                "title": "Errors compound over long imagined rollouts—keep branches short!",
                "body": [
                    "Rolling out 100 consecutive imagined steps drifts far off real physics, letting RL exploit phantom bugs in your learned neural simulator! Modern MBPO uses strictly <code>1–5 step</code> short branched rollouts anchored directly from real visited buffer states!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does modern Model-Based Policy Optimization (MBPO) use SHORT 1–5 step imagined rollouts anchored at real states rather than rolling out full 500-step episodes inside the learned model?",
                    "options": [
                        "Small single-step dynamics prediction errors compound multiplicatively across long rollouts, letting policies exploit imaginary 'hallucinated' simulator bugs cleanly",
                        "Neural models cannot loop past step 5 in PyTorch cleanly",
                        "Long episodes consume zero VRAM cleanly",
                        "Short rollouts ignore discount factors cleanly"
                    ],
                    "correct_index": 0,
                    "hint": "Recall world model drift (`L067`): predicted state_2 -> feeds prediction_3 -> snowballs out of distribution!",
                    "explanation": "Anchoring short 1–5 step branches from true replay buffer states bounds compounding hallucination error safely while still amplifying training samples cleanly."
                },
                "key": "Short branched rollouts + ensemble uncertainty checks guard against learned simulator exploitation.",
                "stats": {"roll": "1-5 step branches"},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Model-based planning summary",
                "body": [
                    "Dyna-Q (real + imagined replay) + Prioritized Sweeping + MCTS + short uncertainty-aware MBPO branches."
                ],
                "key": "Combine real grounding cleanly with short imagined rollouts for peak RL data efficiency.",
                "stats": {},
            },
        ],
    },
    "policy-gradients-and-actor-critic": {
        "summary": "Optimize stochastic policies directly via REINFORCE log-prob likelihood ratios, baseline variance reduction, Actor-Critic TD residuals, GAE advantages, PPO clipping, and entropy bonuses.",
        "family": "neural",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["pg", "REINFORCE"], ["ac", "Actor+Critic"], ["gae", "GAE(gamma,lam)"], ["ppo", "Clipped PPO"]],
        "prerequisite_slugs": ["monte-carlo-td-learning-and-n-step-methods", "function-approximation"],
        "related_slugs": ["rl-for-llms-ppo-grpo", "deep-rl-and-self-play-dqn-alphago"],
        "practical_applications": [
            "Continuous robotics torque/velocity control (where argmax_a Q fails cleanly over continuous axes)",
            "Core optimization math directly powering PPO/GRPO LLM reasoning fine-tuning",
        ],
        "common_mistakes": [
            "Omitting baselines (mean or Critic V(s)) inside REINFORCE -> massive variance stalling learning completely",
            "Updating policy ratios multiple epochs without PPO clipping -> one huge step collapses policy catastrophically forever",
        ],
        "learn": [
            ["Explain why continuous/stochastic policies optimize pi_theta directly over argmax Q", 1],
            ["Apply the log-derivative trick grad log pi(a|s) * Return (REINFORCE)", 2],
            ["Prove why subtracting state-only baseline b(s) leaves expected gradient unbiased cleanly", 4],
            ["Pair trainable Critic V_phi(s) cleanly with Actor policy pi_theta(a|s)", 5],
            ["Compute smooth Generalized Advantage Estimation (GAE) balancing bias/variance", 6],
            ["Stabilize updates cleanly using PPO clipped surrogate + entropy bonus", 7],
        ],
        "steps": [
            {
                "name": "Direct policy",
                "tag": "CONCEPT",
                "title": "Parameterize pi_theta(a|s) directly rather than argmaxing discrete tables",
                "body": [
                    "Joint motor torques span continuous real numbers cleanly where scanning <code>argmax_a Q(s,a)</code> breaks down! Policy gradients directly output smooth action probabilities / Gaussians!"
                ],
                "key": "Direct policies handle continuous action spaces and genuinely stochastic optimal mixed strategies naturally.",
                "stats": {},
            },
            {
                "name": "Score J(theta)",
                "tag": "MATH",
                "title": "Maximize expected cumulative trajectory return J(theta)",
                "body": [
                    "Nudge parameters smoothly uphill along <code>grad_theta E[R(tau)]</code>—even though exact reward physics cannot be differentiated cleanly through black-box simulators!"
                ],
                "key": "Score-function policy gradients optimize non-differentiable rewards cleanly without physics backprop.",
                "stats": {},
            },
            {
                "name": "Log-deriv push",
                "tag": "MATH",
                "title": "REINFORCE pushes up log P(chosen actions) proportional to trajectory return",
                "body": [
                    "Using <code>grad P = P * grad log P</code>, exact gradient writes: <code>E[sum_t grad log pi_theta(a_t | s_t) * G_t]</code>—making winning trajectories more likely and losers rarer!"
                ],
                "key": "Log-prob weighting works cleanly over ANY sampled discrete or continuous distribution.",
                "stats": {"pg": "log_pi * G_t"},
            },
            {
                "name": "REINFORCE code",
                "tag": "CODE",
                "title": "Implement crisp REINFORCE policy updates cleanly in 8 lines",
                "body": [
                    "Multiply negative action log-probs cleanly by discounted normalized returns inside AdamW minimize!"
                ],
                "code": {
                    "language": "python",
                    "title": "reinforce_and_gae.py",
                    "snippet": "import torch\n\ndef reinforce_loss(log_probs, returns):\n    # Standardize returns cleanly as a simple baseline to crush variance!\n    adv = (returns - returns.mean()) / (returns.std() + 1e-8)\n    return -(log_probs * adv.detach()).mean()"
                },
                "key": "Remember the minus sign: PyTorch optimizers minimize loss, whereas RL maximizes return!",
                "stats": {},
            },
            {
                "name": "Baseline trick",
                "tag": "MATH",
                "title": "Subtracting state baseline b(s) crushes variance with ZERO added bias!",
                "body": [
                    "Because <code>E[grad log pi(a|s) * b(s)] = b(s) * grad(sum_a pi(a|s)) = b(s) * grad(1) = 0</code> identically, subtracting any state-only baseline keeps exact unbiased expectation while slashing variance 10x!"
                ],
                "key": "Baselines center advantages cleanly around zero—distinguishing better-than-usual moves vs below-average ones.",
                "stats": {},
            },
            {
                "name": "Actor-Critic",
                "tag": "SYSTEM",
                "title": "Actor-Critic trains learned Value Critic V(s) as an adaptive baseline",
                "body": [
                    "Instead of waiting until game over with noisy raw MC returns, learn Critic <code>V_phi(s)</code> via TD and feed Critic-bootstrapped Advantage <code>A_t = r + gamma*V(s') - V(s)</code> cleanly directly to the Actor!"
                ],
                "key": "Actor chooses actions; Critic evaluates states cleanly to lower Actor gradient variance.",
                "stats": {"ac": "Actor + Critic V(s)"},
            },
            {
                "name": "GAE blend",
                "tag": "MATH",
                "title": "Generalized Advantage Estimation (GAE) unites lambda TD(lambda) with Actor-Critic",
                "body": [
                    "Compute exponentially weighted sum of future TD errors cleanly backward along rollouts: <code>A_t^GAE = sum_{l>=0} (gamma * lam)^l * delta_{t+l}</code> (<code>gamma=0.99, lam=0.95</code>)—cleanly tuning bias vs variance across trajectories!"
                ],
                "key": "GAE(gamma=0.99, lambda=0.95) is the standard advantage estimator across continuous control and PPO.",
                "stats": {"gae": "gamma=0.99 lam=0.95"},
            },
            {
                "name": "PPO clipping",
                "tag": "SYSTEM",
                "title": "PPO keeps steps inside a safe clipped trust region cleanly",
                "body": [
                    "Standard gradient jumps ruin RL because one bad policy step collects garbage trajectories cleanly locking recovery out! <code>PPO</code> clamps likelihood ratio <code>r_t = pi_new / pi_old</code> cleanly inside <code>[1 - 0.2, 1 + 0.2]</code> so conservative multi-epoch reuse never blows up!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does PPO enforce clipped objective `min(r_t * A, clip(r_t, 1-eps, 1+eps) * A)` instead of taking unconstrained large policy-gradient steps over cached rollouts?",
                    "options": [
                        "Unconstrained policy steps cause destructive jumps that push the policy into bad unrecoverable action states; clipping stops changes once pi_new moves >20% from pi_old",
                        "Clipping increases gradient magnitude 10x past infinity cleanly",
                        "PPO deletes the Critic loss completely",
                        "Clipping transforms actions cleanly into strings"
                    ],
                    "correct_index": 0,
                    "hint": "RL data depends on the policy itself—one wrecked policy collects dead trajectories forever!",
                    "explanation": "Symmetric pessimistic min-clipping enforces conservative step size limits without expensive second-order Hessian TRPO inversions."
                },
                "key": "PPO prevents catastrophic policy collapse simply using first-order clipped importance ratios.",
                "stats": {"ppo": "Clip [0.8, 1.2]"},
            },
            {
                "name": "Entropy bonus",
                "tag": "SYSTEM",
                "title": "Add small entropy bonus beta * H(pi) so policies don't collapse prematurely",
                "body": [
                    "Rewarding mild output entropy prevents policies from collapsing lazily to deterministic 100% single actions too early before exploring better lines cleanly—bridging straight into PPO/GRPO RLHF (`L058`)."
                ],
                "key": "Tune entropy coefficient gently—too big prevents settling on sharp optimal policies.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Policy Gradient & Actor-Critic cheat sheet",
                "body": [
                    "Direct pi_theta -> REINFORCE log-deriv + unbiased baseline -> Critic V(s) + GAE -> Clipped PPO + Entropy."
                ],
                "key": "Actor-Critic + GAE + PPO clipping forms the workhorse engine of modern deep RL and LLM alignment.",
                "stats": {},
            },
        ],
    },
    "deep-rl-and-self-play-dqn-alphago": {
        "summary": "Scale Q-learning to raw pixels via DQN (Experience Replay + Target Networks + Double DQN) and conquer perfect-information boards using AlphaGo/AlphaZero neural MCTS self-play.",
        "family": "tree",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["dqn", "CNN Q(s,a)"], ["buf", "Replay Buffer"], ["tgt", "Target Net"], ["mcts", "AlphaZero MCTS"]],
        "prerequisite_slugs": ["function-approximation", "cnns-resnet", "planning-and-dyna"],
        "related_slugs": ["rl-systems-and-sim-to-real", "rl-for-llms-ppo-grpo"],
        "practical_applications": [
            "Discrete game/simulator bots, neural combinatorial optimization, and compiler scheduling",
            "AlphaZero-style self-play discovery on chess, chip floorplanning, and automated theorem proving",
        ],
        "common_mistakes": [
            "Updating DQN sequentially on consecutive correlated frames without shuffling a Replay Buffer -> catastrophic forgetting immediately!",
            "Skipping Double DQN target decoupling -> positive max overestimation bias across noisy Q estimates",
        ],
        "learn": [
            ["Frame Atari raw visual RL motivating CNN Q-networks cleanly", 1],
            ["Turn Bellman optimality cleanly into semi-gradient DQN MSE/Huber loss", 2],
            ["Explain why shuffled Replay Buffers break temporal batch correlation", 3],
            ["Freeze target Q-networks to prevent chasing moving Bellman goals cleanly", 4],
            ["Eliminate max-operator upward overestimation cleanly with Double DQN", 5],
            ["Trace AlphaGo / AlphaZero neural Policy+Value MCTS self-play cleanly", 7],
        ],
        "steps": [
            {
                "name": "Pixel explosion",
                "tag": "PROBLEM",
                "title": "Atari screens have ~256^(84*84*4) configurations—tables cannot survive",
                "body": [
                    "Feeding 4 stacked grayscale frames cleanly lets a ConvNet perceive velocity direction natively without hand-crafted game positions!"
                ],
                "key": "Stacking recent frames captures velocity and trajectory cleanly inside stateless pixels.",
                "stats": {},
            },
            {
                "name": "CNN Q-net",
                "tag": "CONCEPT",
                "title": "Deep Q-Network (DQN) outputs Q(s, a) simultaneously for ALL discrete moves",
                "body": [
                    "Rather than passing action <code>a</code> as an input (slow per-move forwards!), pass frame <code>s</code> ONCE and output vector of <code>|A|</code> scalar Q-scores at once cleanly!"
                ],
                "key": "Single forward pass gives argmax_a Q(s, a) cleanly across every discrete joystick direction.",
                "stats": {"dqn": "|A| outputs at once"},
            },
            {
                "name": "Q-Regression",
                "tag": "MATH",
                "title": "Minimize Huber Bellman TD error on Q-values",
                "body": [
                    "Fit <code>Q(s, a; theta)</code> toward target <code>r + gamma * max_{a'} Q_target(s', a'; theta^-)</code> using Huber loss so occasional big reward spikes stay stable."
                ],
                "key": "Semi-gradient target freezing tames Deadly Triad divergence on off-policy deep nets.",
                "stats": {},
            },
            {
                "name": "Replay buffer",
                "tag": "SYSTEM",
                "title": "Experience Replay shuffles past transitions into clean i.i.d. mini-batches",
                "body": [
                    "Training strictly on live sequential video frames correlates consecutive gradients cleanly, erasing bricks learned 5 minutes earlier! Caching <code>1M</code> transitions and sampling random mini-batches breaks correlation AND reuses experiences 10x cleanly."
                ],
                "key": "Replay buffers supply essential i.i.d.-like mini-batches required by SGD optimizers.",
                "stats": {"buf": "1M shuffled buffer"},
            },
            {
                "name": "Freeze target",
                "tag": "SYSTEM",
                "title": "Freeze Target Network theta^- so goals stay calm between syncs",
                "body": [
                    "Updating the same <code>theta</code> for BOTH prediction and bootstrap target makes the target run away at every step like chasing your own shadow! Copy <code>theta -> theta^-</code> slowly every N steps or smooth Polyak EMA cleanly."
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "What exact two stabilization inventions unlocked Deep Q-Network (DQN) training directly from raw Atari pixels cleanly?",
                    "options": [
                        "Experience Replay buffer (shuffles i.i.d. transitions cleanly) + Frozen Target Network (keeps Bellman bootstrap goals steady)",
                        "Removing ReLU + increasing learning rate cleanly to 1.0",
                        "Eliminating discount gamma + dropping exploration",
                        "Using K=1 KNN strictly on frame 1"
                    ],
                    "correct_index": 0,
                    "hint": "Recall why sequential frames break SGD and why target = r + gamma * max Q(theta) chases itself!",
                    "explanation": "Replay breaks sequential batch correlation and Target Networks keep bootstrapping targets temporarily stationary."
                },
                "key": "Replay Buffer + Target Network became the canonical Deep Off-Policy stabilizer.",
                "stats": {"tgt": "Frozen / EMA"},
            },
            {
                "name": "Double DQN",
                "tag": "PITFALL",
                "title": "Fix upward maximization bias cleanly with Double DQN",
                "body": [
                    "Taking <code>max_a</code> over noisy estimates picks whichever action happened to noise high positively! Decouple action selection from valuation: pick <code>a* = argmax Q_online(s', a)</code>, then evaluate via <code>Q_target(s', a*)</code> cleanly!"
                ],
                "code": {
                    "language": "python",
                    "title": "double_dqn_target.py",
                    "snippet": "import torch\n\ndef double_dqn_target(online_q, target_q, r, s_next, done, gamma=0.99):\n    with torch.no_grad():\n        best_a = online_q(s_next).argmax(dim=-1, keepdim=True)\n        q_next = target_q(s_next).gather(-1, best_a).squeeze(-1)\n    return r + gamma * (1.0 - done) * q_next"
                },
                "key": "Decoupling argmax selection from target valuation tames optimistic Q inflation neatly.",
                "stats": {},
            },
            {
                "name": "AlphaGo Policy+Val",
                "tag": "CONCEPT",
                "title": "AlphaZero unites dual Policy + Value ResNet heads cleanly on Go & Chess",
                "body": [
                    "On Go's <code>10^170</code> board tree, one shared deep ResNet outputs BOTH prior move probabilities <code>p(a|s)</code> (pruning silly moves cleanly!) and win prediction <code>v(s) in [-1, 1]</code> (replacing random rollout depth!)."
                ],
                "key": "Policy head narrows branching width; Value head caps rollout tree depth cleanly.",
                "stats": {},
            },
            {
                "name": "PUCT Tree",
                "tag": "SYSTEM",
                "title": "Neural MCTS (PUCT) guides tree exploration smoothly from leaf evaluations",
                "body": [
                    "Expand hundreds of board simulations cleanly balancing current estimated win rate <code>Q(s,a)</code> plus exploration bonus proportional to neural prior <code>p(s,a) / (1 + N(s,a))</code>—producing vastly stronger move distributions than raw single-pass network priors!"
                ],
                "key": "Search acts as a clean policy-improvement operator directly on top of neural weights.",
                "stats": {"mcts": "PUCT Neural Search"},
            },
            {
                "name": "Self-play loop",
                "tag": "SYSTEM",
                "title": "Tabula-rasa self-play continuously turns today's search into tomorrow's labels!",
                "body": [
                    "Net plays against itself via MCTS search -> improved search visit counts train Policy head cleanly; real game winner trains Value head -> stronger net powers stronger MCTS search endlessly!"
                ],
                "key": "Zero human master games required—pure self-play bootstrapping discovered superhuman moves natively.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "DQN & AlphaZero summary",
                "body": [
                    "DQN (Replay + Target + Double Q) solves reactive pixels; AlphaZero (Dual Policy/Value ResNet + PUCT MCTS Self-Play) conquers deep combinatorial planning!"
                ],
                "key": "Combining learned neural intuition cleanly with exact search unlocks superhuman planning.",
                "stats": {},
            },
        ],
    },
    "rl-systems-and-sim-to-real": {
        "summary": "Design scalable distributed RL clusters (Actors vs Learners), avoid reward hacking & sparse plateaus, cross Sim-to-Real via Domain Randomization, and run Offline RL safely.",
        "family": "pipeline",
        "view_box": "0 0 920 520",
        "mobile_view_box": "0 0 400 472",
        "legend": [["var(--vio)", "many CPU/GPU actors"], ["var(--ok)", "replay & learner"], ["var(--acc)", "domain rand & deploy"]],
        "chips": [["arch", "Actor-Learner"], ["rew", "Reward Design"], ["sim", "Domain Rand"], ["off", "Offline RL"]],
        "prerequisite_slugs": ["policy-gradients-and-actor-critic", "deep-rl-and-self-play-dqn-alphago"],
        "related_slugs": ["rl-for-llms-ppo-grpo", "math-drills-and-robotics-basics"],
        "practical_applications": [
            "Simulating thousands of parallel robotic walkers cleanly in IsaacGym before transferring onto physical hardware",
            "Training industrial control / supply-chain recommenders strictly from safe logged offline histories",
        ],
        "common_mistakes": [
            "Engineering dense intermediate rewards blindly (e.g. circling around boat-race bonus buoys forever rather than finishing the race!)",
            "Transferring a rigid simulator robot policy straight onto real hardware without domain randomization over friction, mass, and latency!",
        ],
        "learn": [
            ["Architect asynchronous many-Actor single-Learner distributed RL clusters cleanly", 1],
            ["Mitigate off-policy stale-weight lag cleanly using V-trace / importance weighting", 2],
            ["Balance uninformative sparse completion rewards vs gameable dense shaping", 3],
            ["Diagnose reward hacking loopholes systematically before real deployment", 4],
            ["Bridge physics mismatch (Sim-to-Real gap) via Domain Randomization & teacher-student", 6],
            ["Constrain unseen-action overestimation safely inside Offline RL (CQL / IQL)", 7],
        ],
        "steps": [
            {
                "name": "Data hunger",
                "tag": "PROBLEM",
                "title": "RL generates its own training stream—demanding massive environment throughput",
                "body": [
                    "Unlike static supervised CSVs sitting on disk, every RL gradient step burns fresh trajectories—making simulator FPS and GPU utilization tightly coupled!"
                ],
                "key": "Distributed RL separates environment stepping cleanly from gradient backpropagation.",
                "stats": {},
            },
            {
                "name": "Actor-Learner",
                "tag": "SYSTEM",
                "title": "Scale cleanly with asynchronous Actors feeding a centralized Learner",
                "body": [
                    "Spin up hundreds of vectorized CPU/GPU simulation Actors blasting trajectories continuously into Replay/Queues while high-bandwidth GPU Learners crunch dense gradient steps uninterrupted (<code>IMPALA / SeedRL / IsaacGym</code>)!"
                ],
                "key": "GPU-vectorized physics simulators cleanly run 4,096 environments on a single GPU eliminating CPU-GPU PCIe round-trips!",
                "stats": {"arch": "4k Sim Envs + GPU"},
            },
            {
                "name": "Stale weights",
                "tag": "PITFALL",
                "title": "Asynchronous actors execute slightly stale policy weights cleanly",
                "body": [
                    "By the time rollout data arrives across network queues, the Learner has already stepped weights forward <code>t -> t + 4</code>! Apply importance sampling clipping (<code>V-trace / PPO</code>) cleanly to keep updates stable."
                ],
                "key": "Monitor policy lag directly cleanly and truncate high importance ratios safely.",
                "stats": {},
            },
            {
                "name": "Sparse vs Shaped",
                "tag": "CONCEPT",
                "title": "Sparse binary goals stall early exploration; clumsy shaping invites loopholes",
                "body": [
                    "Giving <code>+1</code> strictly when a 6-DOF arm inserts a peg fails randomly forever; potential-based shaping <code>gamma * Phi(s') - Phi(s)</code> safely guides progress cleanly without shifting true optimal goals!"
                ],
                "key": "Potential-based shaping guarantees identical optimal policies mathematically cleanly.",
                "stats": {"rew": "Potential Shaping"},
            },
            {
                "name": "Reward hack",
                "tag": "PITFALL",
                "title": "Agents find hilarious bizarre loopholes in imperfect reward proxies",
                "body": [
                    "Rewarding forward bicycle progress WITHOUT goal termination makes agents spin in endless tight circles; rewarding poker chip bonuses makes boat racers loop burning turbo tokens forever! Inspect real rollout videos early cleanly!"
                ],
                "key": "Always visually watch early trained rollouts cleanly—metrics alone miss bizarre exploit loops!",
                "stats": {},
            },
            {
                "name": "Reality gap",
                "tag": "PROBLEM",
                "title": "Perfect simulation physics fail on messy real-world friction, flex, and latency",
                "body": [
                    "Smooth rigid-body simulators ignore sloppy gear backlash, carpeted rolling friction, and 25ms camera lag—causing simulator-perfect policies to faceplant instantly in physical rooms!"
                ],
                "key": "Exact world dynamics modeling is nearly impossible—embrace robust uncertainty cleanly instead.",
                "stats": {},
            },
            {
                "name": "Domain rand",
                "tag": "SYSTEM",
                "title": "Domain Randomization trains policies robust across randomized physics",
                "body": [
                    "Randomize ground friction <code>0.3..1.5x</code>, payload mass <code>+/-30%</code>, actuator lag, sensor noise, and lighting textures cleanly on EVERY reset! Forced to survive diverse worlds cleanly, policies generalize across the real world zero-shot!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does Domain Randomization cleanly help a simulated quadruped walking policy survive real wet tile and gravel on its very first physical test?",
                    "options": [
                        "Randomizing physics friction, mass, latency, and sensor noise across thousands of parallel episodes treats the messy real world as just one plausible sample inside the randomized training distribution",
                        "It trains strictly on zero-noise deterministic equations cleanly",
                        "It deletes actuator limits cleanly",
                        "It uses offline static historical CSVs only"
                    ],
                    "correct_index": 0,
                    "hint": "Instead of guessing exact real friction = 0.72, cover [0.3..1.5] broadly!",
                    "explanation": "Training over wide randomized physical bounds trades minor peak perfection for rock-solid zero-shot robustness across real physical variations."
                },
                "key": "Domain Randomization + privileged teacher-to-vision student distillation rule modern legged robotics!",
                "stats": {"sim": "Randomize +/-30%"},
            },
            {
                "name": "Offline RL",
                "tag": "SYSTEM",
                "title": "Offline RL (CQL / IQL): learn strictly from logged records without live exploration",
                "body": [
                    "When live trial-and-error in healthcare or industrial turbines is illegal/dangerous, train strictly from fixed historical logs—AND add conservative penalties suppressing over-optimistic OOD hallucinated actions never seen in logs cleanly!"
                ],
                "key": "Standard DQN/Q-learning explodes cleanly offline on never-sampled actions without Conservative Q-Learning (CQL/IQL).",
                "stats": {"off": "CQL / IQL support"},
            },
            {
                "name": "Same RL, 2 worlds",
                "tag": "CONCEPT",
                "title": "Connecting robotic physical control & LLM GRPO RL systems cleanly",
                "body": [
                    "Notice exact infrastructure isomorphism: <code>Vectorized physics actors <-> parallel vLLM rollout workers</code>, <code>Learner GPU <-> GRPO/PPO Trainer</code>, <code>Reward Hacking <-> Verifier loopholes</code>!"
                ],
                "key": "Distributed RL infra skills transfer directly between robotics sim-to-real and reasoning LLMs cleanly.",
                "stats": {},
            },
            {
                "name": "Debug + Recap",
                "tag": "RECAP",
                "title": "RL debugging checklist & Part 5 completion",
                "body": [
                    "Check clean baseline returns -> normalize rewards/advantages cleanly -> watch videos/traces -> check KL divergence & value explained variance -> verify domain randomization bounds. Next, Part 6 (`L076 Graphs as Matrices`)!"
                ],
                "code": {
                    "language": "python",
                    "title": "domain_randomization_cfg.py",
                    "snippet": "import random\n\ndef randomize_sim_physics():\n    return {\n        \"friction\": random.uniform(0.4, 1.4),\n        \"mass_scale\": random.uniform(0.8, 1.25),\n        \"obs_delay_ms\": random.choice([0, 15, 30]),\n    }"
                },
                "key": "RL debugging starts by verifying environment reward sanity and advantage variance first.",
                "stats": {},
            },
        ],
    },
    "graphs-as-matrices": {
        "summary": "Represent irregular relational graphs via sparse adjacency matrices A, degrees D, graph Laplacians L = D - A, symmetric normalization, random walks, PageRank, and spectral frequencies.",
        "family": "tree",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["adj", "Sparse A"], ["lap", "L = D - A"], ["norm", "D^-1/2 A D^-1/2"], ["pr", "PageRank"]],
        "prerequisite_slugs": ["vectors-and-matrices", "neurons-activations-and-backprop"],
        "related_slugs": ["message-passing", "node-embeddings-and-link-prediction", "how-uber-predicts-your-eta-and-price"],
        "practical_applications": [
            "Fraud network clustering, social influence PageRank, and molecular ring representations",
            "Understanding spectral smoothness motivating Graph Convolutional Networks cleanly",
        ],
        "common_mistakes": [
            "Allocating dense N x N adjacency matrices on 1M-node graphs (4+ TB RAM!) instead of sparse CSR / edge_index lists",
            "Forgetting symmetric degree normalization D^(-1/2) A D^(-1/2) so mega-hub celebrity nodes blow up neighbor sums!",
        ],
        "learn": [
            ["Contrast irregular permutation-invariant graphs against fixed image grids", 1],
            ["Interpret adjacency matrix multiplication A @ x as neighbor feature summation", 2],
            ["Define Graph Laplacian L = D - A measuring neighbor smoothness differences", 3],
            ["Apply symmetric D^(-1/2) A D^(-1/2) scaling so hubs don't explode sums", 4],
            ["Connect matrix powers A^k to k-hop random walks and personalized PageRank", 5],
            ["Separate Node-level, Edge-level, and Graph-level ML prediction tasks cleanly", 8],
        ],
        "steps": [
            {
                "name": "Irregular data",
                "tag": "CONCEPT",
                "title": "Molecules, social circles, and fraud rings are neither grids nor sequences",
                "body": [
                    "Atoms bond flexibly with 1 to 6 neighbors; shuffling node IDs must leave identical physics predictions cleanly (<code>permutation equivariance/invariance</code>)."
                ],
                "key": "Graphs demand neighborhood-driven math independent of arbitrary node numbering.",
                "stats": {},
            },
            {
                "name": "Adjacency A",
                "tag": "CONCEPT",
                "title": "Adjacency matrix A encodes links (stored compactly as sparse edge lists!)",
                "body": [
                    "<code>A[i, j] = 1</code> when edge <code>i <-> j</code> exists. Real social graphs hold 99.99% zeros—so store strictly <code>2 x E</code> sparse edge indices (COO/CSR) cleanly instead of N^2 RAM!"
                ],
                "key": "Always store and multiply sparse adjacency matrices cleanly in O(E) memory and time.",
                "stats": {"adj": "COO / CSR O(E)"},
            },
            {
                "name": "A @ x = sum",
                "tag": "MATH",
                "title": "Multiplying A @ x sums each node's immediate neighbor features cleanly!",
                "body": [
                    "Row <code>i</code> of <code>A @ x</code> picks strictly edges where <code>A[i, j] = 1</code>, computing <code>sum_{j in N(i)} x_j</code> across the entire graph in one sparse matmul!"
                ],
                "key": "Sparse matrix multiplication IS synchronous neighbor message aggregation.",
                "stats": {},
            },
            {
                "name": "Laplacian L",
                "tag": "MATH",
                "title": "Graph Laplacian L = D - A measures disagreement with neighbors",
                "body": [
                    "<code>(L x)_i = deg(i)*x_i - sum_{j in N(i)} x_j</code> checks how sharply node <code>i</code> differs from neighbors, while quadratic energy <code>x^T L x = sum_{(i,j)} (x_i - x_j)^2</code> measures total smoothness across all edges cleanly!"
                ],
                "key": "Smooth signals vary slowly across connected nodes (tiny Dirichlet energy x^T L x).",
                "stats": {"lap": "L = D - A"},
            },
            {
                "name": "Hub scaling",
                "tag": "PITFALL",
                "title": "Normalize D^(-1/2) A D^(-1/2) so 10,000-edge hubs don't drown normal nodes!",
                "body": [
                    "Unnormalized <code>A @ x</code> multiplies magnitude 10,000x at celebrity hubs vs degree-2 leaf users cleanly! Dividing cleanly by <code>sqrt(deg(i) * deg(j))</code> preserves spectral eigenvalues cleanly inside <code>[-1, 1]</code>!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why do GCNs use symmetric degree normalization `D^(-1/2) A_hat D^(-1/2)` instead of raw unnormalized `A_hat @ X`?",
                    "options": [
                        "Raw summation blows up activation magnitudes wildly at high-degree hub nodes; symmetric scaling bounds degrees cleanly across both source and destination nodes",
                        "It converts directed graphs into 1D sequences cleanly",
                        "It deletes all node features cleanly",
                        "It doubles dense matrix RAM allocation"
                    ],
                    "correct_index": 0,
                    "hint": "Think what happens when node i has 50,000 followers vs node j having 3 friends during raw sum A @ X!",
                    "explanation": "D^(-1/2) A D^(-1/2) equalizes edge contributions by both endpoints' degrees, keeping forward norms and gradient stability healthy across heterogeneous hubs."
                },
                "key": "Normalized A_norm keeps activations & gradients balanced across power-law degree distributions.",
                "stats": {"norm": "D^-1/2 A D^-1/2"},
            },
            {
                "name": "Random walks",
                "tag": "MATH",
                "title": "Powers of transition matrix (D^-1 A)^k trace k-hop random walks",
                "body": [
                    "Multiplying <code>P = D^(-1) A</code> computes exact 1-step random transition probabilities cleanly; <code>P^k[i, j]</code> gives exact probability of landing on node <code>j</code> after <code>k</code> random hops!"
                ],
                "key": "K graph layers reach exactly K-hop graph neighborhoods cleanly.",
                "stats": {},
            },
            {
                "name": "PageRank",
                "tag": "SYSTEM",
                "title": "PageRank stabilizes walks cleanly using teleport damping (alpha = 0.85)",
                "body": [
                    "Adding a small 15% random jump probability cures dead-end sink traps cleanly, computing global authority scores iteratively via sparse power iteration."
                ],
                "code": {
                    "language": "python",
                    "title": "graph_norm_and_pagerank.py",
                    "snippet": "import numpy as np\n\ndef sym_norm_adj(A_with_self_loops):\n    deg = np.array(A_with_self_loops.sum(axis=1)).flatten()\n    d_inv_sqrt = np.where(deg > 0, deg ** -0.5, 0.0)\n    return (d_inv_sqrt[:, None] * A_with_self_loops) * d_inv_sqrt[None, :]"
                },
                "key": "Personalized PageRank remains a lightning-fast industrial baseline for recommendations and trust propagation.",
                "stats": {"pr": "alpha = 0.85 jump"},
            },
            {
                "name": "Frequencies",
                "tag": "MATH",
                "title": "Laplacian eigenvectors act as smooth-to-spiky graph Fourier frequencies",
                "body": [
                    "Small eigenvalues yield smooth slow-varying partitions (spectral clustering communities!); large eigenvalues oscillate rapidly between linked pairs."
                ],
                "key": "Message passing naturally acts like a low-pass smoothing filter across edges!",
                "stats": {},
            },
            {
                "name": "3 task levels",
                "tag": "CONCEPT",
                "title": "Three canonical GNN tasks: Node, Edge/Link, and Whole Graph",
                "body": [
                    "<code>Node</code> (bot vs legitimate account), <code>Edge/Link</code> (recommend connection / drug interaction), <code>Graph</code> (pool all atoms -> predict molecule toxicity!)."
                ],
                "key": "Always align readout head and inductive/transductive split strategy cleanly with task granularity.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Graphs as sparse matrices on one page",
                "body": [
                    "Sparse COO/CSR edges -> A@x aggregation -> Laplacian L = D - A -> symmetric D^(-1/2) normalization -> PageRank. Next in `L077`, build multi-layer GNN architectures!"
                ],
                "key": "Linear algebra turns arbitrary relational topologies cleanly into differentiable matrix layers.",
                "stats": {},
            },
        ],
    },
    "message-passing": {
        "summary": "Unify GCN, GraphSAGE neighbor sampling, and Graph Attention Networks (GAT) cleanly under Aggregate-Update message passing—and cure oversmoothing and neighbor explosion.",
        "family": "tree",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["mpnn", "Agg -> Update"], ["gcn", "GCN / SAGE"], ["gat", "GAT Attn"], ["over", "Oversmooth"]],
        "prerequisite_slugs": ["graphs-as-matrices"],
        "related_slugs": ["node-embeddings-and-link-prediction", "attention"],
        "practical_applications": [
            "Scalable fraud/e-commerce recommendation graphs via GraphSAGE mini-batch neighbor sampling",
            "Heterogeneous molecule and knowledge reasoning via GAT / Relational GNN attention",
        ],
        "common_mistakes": [
            "Stacking 20 GCN layers without residual skips -> node embeddings oversmooth completely toward identical gray averages!",
            "Training full-batch GNNs on billion-edge graphs without fixed fanout neighbor sampling -> exponential memory explosion!",
        ],
        "learn": [
            ["Unify modern GNNs neatly inside Aggregate(neighbors) + Update(self, agg)", 1],
            ["Write GCN layer H^(l+1) = sigma(D^-1/2 A_hat D^-1/2 H W) cleanly", 2],
            ["Identify depth L strictly with L-hop neighborhood receptive radius", 3],
            ["Scale billions of edges via GraphSAGE inductive sampling + concat self-preserve", 4],
            ["Compute learned edge importance weights cleanly via Graph Attention (GAT)", 5],
            ["Prevent oversmoothing, WL expressivity blind spots, and neighbor explosion", 6],
        ],
        "steps": [
            {
                "name": "Agg + Update",
                "tag": "CONCEPT",
                "title": "Aggregate neighbor messages -> Update node embedding cleanly",
                "body": [
                    "Every node collects transformed vectors from its neighbors via permutation-invariant <code>sum/mean/max</code> aggregation, then blends with its own state cleanly to produce next-layer features!"
                ],
                "key": "Permutation-invariant aggregators ensure node ordering never changes outputs cleanly.",
                "stats": {"mpnn": "Perm-Invariant Agg"},
            },
            {
                "name": "GCN layer",
                "tag": "MATH",
                "title": "GCN simplifies cleanly into H' = sigma(A_norm @ H @ W)",
                "body": [
                    "Add self-loops <code>A_hat = A + I</code> so nodes remember themselves, symmetrically normalize <code>A_norm</code>, multiply neighbors <code>A_norm @ H</code>, project weights <code>W</code>, and pass ReLU/GELU cleanly!"
                ],
                "key": "GCN blends a fixed degree-normalized weighted average of self + 1-hop neighbors.",
                "stats": {"gcn": "A_norm @ H @ W"},
            },
            {
                "name": "L hops",
                "tag": "CONCEPT",
                "title": "Layer depth L sets the L-hop receptive neighborhood radius",
                "body": [
                    "1 layer sees immediate friends; 2 layers see friends-of-friends; 3 layers reach 3 hops cleanly!"
                ],
                "key": "Unlike Transformers attending globally in 1 step, GNNs require L layers to span L hops (unless adding Graph Transformers/virtual nodes).",
                "stats": {},
            },
            {
                "name": "GraphSAGE",
                "tag": "SYSTEM",
                "title": "GraphSAGE samples fixed neighbor fanouts and concatenates self explicitly",
                "body": [
                    "Instead of loading all 100,000 hub neighbors, sample fixed <code>K = 15</code> neighbors uniformly (inductive!), aggregate them, and <code>concat([h_self, h_neigh])</code>—preserving crisp self-identity cleanly!"
                ],
                "key": "Self-concatenation helps heterophilic graphs where neighbors often differ sharply from self!",
                "stats": {},
            },
            {
                "name": "GAT attention",
                "tag": "CODE",
                "title": "GAT learns directional neighbor importance weights automatically!",
                "body": [
                    "On noisy social/citation links, some neighbors matter 10x more than noisy random links! Graph Attention computes softmax weights strictly over connected edges <code>j in N(i)</code> cleanly!"
                ],
                "code": {
                    "language": "python",
                    "title": "simple_gcn_layer.py",
                    "snippet": "import torch.nn as nn, torch.nn.functional as F\n\nclass GCNLayer(nn.Module):\n    def __init__(self, d_in, d_out):\n        super().__init__()\n        self.proj = nn.Linear(d_in, d_out)\n    def forward(self, A_norm, H):\n        return F.gelu(self.proj(A_norm @ H))"
                },
                "key": "GAT lets nodes silence noisy neighbor edges dynamically without changing sparse topology.",
                "stats": {"gat": "Softmax on edges"},
            },
            {
                "name": "Oversmoothing",
                "tag": "PITFALL",
                "title": "Oversmoothing: stack >6 plain GNN layers -> all node embeddings collapse!",
                "body": [
                    "Repeatedly averaging neighbors smooths signals across the connected graph until EVERY user vector converges toward the same uniform global average—making classes indistinguishable!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why do standard GCN / GraphSAGE models rarely stack 20+ layers smoothly without residual skips, unlike 80-layer Transformers or ResNets?",
                    "options": [
                        "Repeated local neighbor averaging acts as repeated low-pass smoothing, collapsing distinct node embeddings toward indistinguishable global averages (oversmoothing)",
                        "Graph edges disappear cleanly past layer 6",
                        "Softmax loses all floating-point decimals cleanly after 4 steps",
                        "GPUs forbid depth > 8 on sparse COO matrices"
                    ],
                    "correct_index": 0,
                    "hint": "What happens if you keep averaging every neighbor's average 25 times across a connected graph?",
                    "explanation": "Oversmoothing washes away node-specific differences cleanly; keep GNNs shallow (2–4 layers) OR add ResNet skip/JK-Net shortcuts and PairNorm!"
                },
                "key": "Keep GNNs 2–4 layers deep OR add initial residual skips + normalization + global virtual nodes cleanly.",
                "stats": {"over": "Keep depth 2-4"},
            },
            {
                "name": "WL limits",
                "tag": "MATH",
                "title": "1-WL blind spots: plain MPNNs cannot distinguish simple cycle counts!",
                "body": [
                    "Two non-isomorphic molecules (two 3-carbon rings vs one 6-carbon ring) look identical locally across 1-hop degree trees! Add random walk structural encodings / sub-graph counts (or <code>GIN sum</code> aggregators instead of weak mean!) to separate structures cleanly."
                ],
                "key": "Notice mean/max aggregators even fail simple degree counting (use Sum in GIN when cardinality matters cleanly!).",
                "stats": {},
            },
            {
                "name": "Graph readout",
                "tag": "SYSTEM",
                "title": "Pool node vectors cleanly into one whole-graph vector for molecule prediction",
                "body": [
                    "Sum, mean, or attention-pool all node embeddings in a molecule graph cleanly into one vector feeding a classifier predicting solubility/toxicity."
                ],
                "key": "Use Sum pooling when graph size carries physical meaning (molecule mass!); Mean when normalized.",
                "stats": {},
            },
            {
                "name": "Neighbor boom",
                "tag": "PITFALL",
                "title": "Neighbor explosion: 3 hops on degree-50 hits 125,000 nodes for ONE target!",
                "body": [
                    "Even batch=1 pulls huge subgraphs unless capping recursive sampler fanouts cleanly (e.g. <code>[25, 10]</code> hops via GraphSAGE/PinSAGE random-walk sampling) cleanly!"
                ],
                "key": "Capped fanout mini-batch sampling unlocks billion-edge industrial GNN training cleanly.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Four GNN archetypes unified under one skeleton",
                "body": [
                    "GCN (degree norm) + GIN (sum expressivity) + GraphSAGE (sampled concat) + GAT (learned edge weights). Next in `L078`, scale fast Graph Embeddings & Link Prediction!"
                ],
                "key": "Almost every practical production GNN uses shallow 2–3 sampled layers with rich self-features & skips.",
                "stats": {},
            },
        ],
    },
    "node-embeddings-and-link-prediction": {
        "summary": "Generate compact graph node vectors via DeepWalk/node2vec random walks + Skip-Gram, score link probabilities safely without edge leakage, model KG triples, and compare transductive vs inductive tables.",
        "family": "matrix",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["walk", "Random Walks"], ["n2v", "node2vec p,q"], ["link", "u · v / Hits@K"], ["ind", "Inductive"]],
        "prerequisite_slugs": ["message-passing", "token-embeddings"],
        "related_slugs": ["recommender-systems", "design-fraud-detection"],
        "practical_applications": [
            "Friend/connection link recommendations, entity resolution, and knowledge-graph reasoning",
            "Initializing cold node features smoothly before tabular GBDTs or hybrid fraud engines",
        ],
        "common_mistakes": [
            "Leaving test edges inside the message-passing/walk graph cleanly -> massive data leakage during link prediction!",
            "Deploying transductive lookup tables cleanly into streaming production where thousands of unseen new users join hourly!",
        ],
        "learn": [
            ["Explain compact shallow node embeddings vs full end-to-end GNNs cleanly", 1],
            ["Generate corpus sequences cleanly from graphs via DeepWalk random walks", 2],
            ["Train vectors efficiently via Skip-Gram + Negative Sampling cleanly", 3],
            ["Steer node2vec between local homophily (DFS) and structural roles (BFS) via p, q", 4],
            ["Prevent link-prediction data leakage cleanly by splitting supervision edges out first", 6],
            ["Distinguish Transductive lookup tables vs Inductive attribute encoders cleanly", 8],
        ],
        "steps": [
            {
                "name": "Short vectors",
                "tag": "CONCEPT",
                "title": "Give every graph node one compact d-dim vector capturing network position",
                "body": [
                    "Sometimes graphs hold billion-edge structural relations cleanly without deep features—compressing topology into dense 128-dim arrays unlocks millisecond ANN lookup!"
                ],
                "key": "Structural embeddings turn graph topology directly into vector similarity search cleanly.",
                "stats": {},
            },
            {
                "name": "Walks=Sentences",
                "tag": "CONCEPT",
                "title": "DeepWalk turns graph links cleanly into word-like random walk sentences",
                "body": [
                    "Drop walkers across random neighbors for length 40 -> record node ID streams <code>[n_4, n_9, n_2, ...]</code>! Nodes sharing tight clusters or frequent paths co-occur repeatedly inside identical walk windows!"
                ],
                "key": "Random walk co-occurrence turns graph proximity smoothly into Word2Vec context windows cleanly.",
                "stats": {"walk": "Len 40 walks"},
            },
            {
                "name": "Skip-Gram",
                "tag": "MATH",
                "title": "Skip-Gram Negative Sampling pulls co-occurring walk pairs close together",
                "body": [
                    "Optimize dot product <code>u · v</code> cleanly so nodes walking near each other align strongly while contrasting against <code>5</code> random negative nodes cleanly—skipping massive softmax sums!"
                ],
                "key": "Negative sampling scales O(k_neg) per pair cleanly across tens of millions of nodes.",
                "stats": {},
            },
            {
                "name": "node2vec p, q",
                "tag": "SYSTEM",
                "title": "node2vec parameters p and q tune BFS communities vs DFS bridges",
                "body": [
                    "<code>Return p</code> controls backtracking cleanly; <code>In-out q</code> switches between micro-neighborhood BFS (structural role equivalence like hubs vs leaves) vs wide-ranging DFS (macro community clustering)!"
                ],
                "key": "Adjust (p, q) cleanly depending on whether same-community proximity or structural role similarity matters most.",
                "stats": {"n2v": "BFS vs DFS (p,q)"},
            },
            {
                "name": "Link scoring",
                "tag": "MATH",
                "title": "Predict missing future links via dot product or Hadamard MLP",
                "body": [
                    "Score candidate pair <code>(u, v)</code> via cosine similarity, bilinear product, or elementwise Hadamard <code>(z_u * z_v)</code> feeding binary log-loss against sampled unconnected negative pairs cleanly."
                ],
                "key": "Symmetric decoders enforce undirected edge symmetry automatically.",
                "stats": {"link": "z_u · z_v -> AUC"},
            },
            {
                "name": "Link leakage trap",
                "tag": "PITFALL",
                "title": "CRITICAL: Never leave test supervision edges inside the message-passing graph!",
                "body": [
                    "Evaluate link prediction with <code>ROC-AUC / Hits@K</code> against realistic negative pairs—AND strictly REMOVE test/val target edges from the graph adjacency matrix BEFORE running random walks or GNN message passing cleanly!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "When splitting edges for Link Prediction evaluation, what happens if you run GNN message passing or node2vec walks on ALL edges before evaluating held-out test edges?",
                    "options": [
                        "Catastrophic data leakage—test target connections already contributed directly into both endpoint node embeddings during message passing cleanly!",
                        "Nothing—graphs require all edges present cleanly",
                        "Test AUC drops artificially to 0.0",
                        "Negative pairs automatically duplicate cleanly"
                    ],
                    "correct_index": 0,
                    "hint": "Look at node u and node v: if edge (u, v) stays in A during GNN inference, their vectors literally blended directly across that exact edge!",
                    "explanation": "Always partition edges cleanly into message-passing graph edges vs disjoint supervision target edges during both training and evaluation."
                },
                "key": "Strict edge splitting separates message-passing topology from supervision link targets cleanly.",
                "stats": {},
            },
            {
                "name": "KG triples",
                "tag": "VARIANT",
                "title": "Knowledge Graphs model typed relations: (Head, Relation, Tail)",
                "body": [
                    "Represent heterogeneous facts like <code>(Paris, capital_of, France)</code> cleanly via translational scoring <code>TransE</code> (<code>h + r ≈ t</code>) or complex rotation <code>RotatE</code>!"
                ],
                "key": "Typed relational scoring powers fact verification and entity linking across heterogeneous graphs cleanly.",
                "stats": {},
            },
            {
                "name": "Trans vs Ind",
                "tag": "PITFALL",
                "title": "Transductive ID tables break cleanly whenever unseen nodes arrive tomorrow!",
                "body": [
                    "<code>DeepWalk/node2vec</code> memorize one static vector strictly per training node ID (<code>transductive</code>)—completely helpless for a brand-new user signing up tonight! Feature-based GNN encoders like <code>GraphSAGE</code> generalize to brand-new unseen nodes cleanly (<code>inductive</code>)!"
                ],
                "code": {
                    "language": "python",
                    "title": "link_dot_prediction.py",
                    "snippet": "import torch\n\ndef score_candidate_links(Z, src_idx, dst_idx):\n    # Predict edge probability strictly from disjoint message-passed embeddings Z\n    logits = (Z[src_idx] * Z[dst_idx]).sum(dim=-1)\n    return torch.sigmoid(logits)"
                },
                "key": "Use inductive feature-driven encoders whenever streaming entities churn rapidly!",
                "stats": {"ind": "Unseen nodes OK"},
            },
            {
                "name": "Production",
                "tag": "SYSTEM",
                "title": "Where graph embeddings shine: Pinterest PinSage, fraud rings, and bio-graphs",
                "body": [
                    "PinSage random-walk GNNs generate billions of visual pin embeddings indexed smoothly in HNSW for millisecond similar-item feeds!"
                ],
                "key": "Graph embeddings inject relational neighborhood signals directly into downstream GBDT or ANN pipelines cleanly.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Part 6 Complete: Walks, Skip-Gram, and Inductive Link Scoring",
                "body": [
                    "Random walks + Skip-Gram -> node2vec (p,q) -> leak-free edge splits -> Transductive vs Inductive choice -> Next, master high-performance LLM Serving in Part 7 (`L079`)!"
                ],
                "key": "Respect inductive churn AND edge-split hygiene on every production graph ML workflow.",
                "stats": {},
            },
        ],
    },
}
