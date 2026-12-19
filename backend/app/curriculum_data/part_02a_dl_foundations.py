"""Lessons L027-L036: 2.1 Neural Network Foundations + 2.2 Training Deep Networks."""

LESSONS_PART_02A: dict[str, dict] = {
    "tensors": {
        "summary": "Build concrete intuition for N-dimensional tensors from 0D scalars to 4D image batches (B, C, H, W), shapes, strides, and broadcasting rules.",
        "family": "matrix",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["rank", "Tensor Rank"], ["shape", "Batch Shape"], ["bcast", "Broadcast"], ["mem", "Layout"]],
        "prerequisite_slugs": ["vectors-and-matrices"],
        "related_slugs": ["neurons-activations-and-backprop", "pytorch", "cnns-resnet"],
        "practical_applications": [
            "Structuring image batches (B, C, H, W), token sequences (B, T, d), and audio spectrograms cleanly",
            "Eliminating Python loops via trailing-dimension tensor broadcasting",
        ],
        "common_mistakes": [
            "Silently broadcasting shape (32, 1) + (32,) into unintended (32, 32) explosion instead of aligning dims",
            "Assuming transpose/permute copies RAM—actually strides flip without copying until .contiguous()",
        ],
        "learn": [
            ["Map 0D scalars, 1D vectors, 2D matrices, 3D images, and 4D batches by rank", 1],
            ["Read NCHW batch shapes (B, C, H, W) fluently before touching tensor ops", 5],
            ["Verify inner dimensions and rank alignment on every tensor transform", 6],
            ["Apply right-aligned broadcasting rules safely without silent shape blowup", 7],
            ["Contrast contiguous row-major storage against view/stride metadata flips", 9],
        ],
        "steps": [
            {
                "name": "Image grid",
                "tag": "PROBLEM",
                "title": "How does a neural network read raw camera photos?",
                "body": [
                    "An image is not a magic object—it is a multidimensional table of brightness integers scaled cleanly into floating-point arrays called <code>tensors</code>."
                ],
                "key": "Tensors generalize scalars, vectors, and matrices cleanly to arbitrary axes.",
                "stats": {},
            },
            {
                "name": "0D Scalar",
                "tag": "CONCEPT",
                "title": "0D Scalar: start with a single grayscale pixel intensity",
                "body": [
                    "One greyscale brightness measurement (e.g. <code>0.72</code>) is a <code>0D tensor</code> (scalar) with shape <code>()</code>."
                ],
                "key": "Rank 0 = scalar, 0 axes.",
                "stats": {"rank": "0D -> 4D"},
            },
            {
                "name": "1D Vector",
                "tag": "CONCEPT",
                "title": "1D Vector: line up pixels across one row",
                "body": [
                    "A single horizontal scanline of <code>28</code> pixels forms a <code>1D tensor</code> of shape <code>(28,)</code>."
                ],
                "key": "Rank 1 = vector indexed by 1 coordinate.",
                "stats": {},
            },
            {
                "name": "2D Image",
                "tag": "CONCEPT",
                "title": "2D Matrix: stack 28 rows into one monochrome frame",
                "body": [
                    "Stacking 28 horizontal scanlines vertically makes a <code>2D tensor</code> of shape <code>(28, 28)</code> = 784 numbers."
                ],
                "key": "Rank 2 = height x width matrix.",
                "stats": {},
            },
            {
                "name": "3D RGB",
                "tag": "CONCEPT",
                "title": "3D Tensor: layer Red, Green, and Blue channels",
                "body": [
                    "A color RGB photo stacks 3 spatial color planes -> PyTorch channel-first shape <code>(3, 224, 224)</code>."
                ],
                "key": "PyTorch uses channel-first (C, H, W); NumPy/OpenCV images often arrive as (H, W, C).",
                "stats": {},
            },
            {
                "name": "4D Batch",
                "tag": "SYSTEM",
                "title": "4D Batch Tensor (B, C, H, W) saturates GPU Tensor Cores",
                "body": [
                    "Stacking <code>B = 64</code> images together yields <code>(64, 3, 224, 224)</code>—<code>9,633,792</code> floats moving together through parallel GPU cores."
                ],
                "key": "Leading axis 0 is almost universally Batch Size B across deep learning frameworks.",
                "stats": {"shape": "(64, 3, 224, 224)"},
            },
            {
                "name": "Inspect shapes",
                "tag": "PITFALL",
                "title": "Always read .shape, .dtype, and .device before transforming",
                "body": [
                    "Half of all tensor bugs come from mismatched axis positions or CPU-vs-GPU device mismatches. Print <code>x.shape, x.dtype, x.device</code> before chaining ops."
                ],
                "key": "Checking shapes & strides explicitly saves hours of silent broadcasting bugs.",
                "stats": {"mem": "Contiguous strides"},
            },
            {
                "name": "Scalar broadcast",
                "tag": "MATH",
                "title": "Broadcast a single scalar across millions of pixels cleanly",
                "body": [
                    "Evaluating <code>img * 1.1</code> automatically stretches scalar <code>()</code> cleanly across every pixel in zero extra memory."
                ],
                "key": "Broadcasting expands size-1 or missing leading dimensions logically without duplicating memory.",
                "stats": {},
            },
            {
                "name": "Channel broadcast",
                "tag": "CODE",
                "title": "Normalize RGB channels independently via shape (1, 3, 1, 1)",
                "body": [
                    "To scale each RGB channel by ImageNet per-channel means without looping, align 3 numbers cleanly on axis 1: shape <code>(1, 3, 1, 1)</code> broadcasts across <code>(64, 3, 224, 224)</code>!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "You accidentally add tensor A of shape (32, 1) and tensor B of shape (32,). What shape does NumPy/PyTorch broadcasting produce instead of throwing an error?",
                    "options": [
                        "(32, 32) because B aligns right as (1, 32) and both size-1 dims expand silently",
                        "(32, 1) automatically",
                        "Shape error because ranks differ",
                        "(64,) concatenated"
                    ],
                    "correct_index": 0,
                    "hint": "Right-align dimensions: A=(32, 1), B=( , 32) -> (32, 32)!",
                    "explanation": "A dangerous silent bug: (32, 1) + (32,) produces a (32, 32) outer sum! Always assert shapes or align explicitly with .unsqueeze(-1)."
                },
                "code": {
                    "language": "python",
                    "title": "tensor_broadcast_norm.py",
                    "snippet": "import torch\n\nbatch = torch.rand(64, 3, 224, 224)  # (B, C, H, W)\nmean = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)\nstd = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)\nnormed = (batch - mean) / std  # shape stays (64, 3, 224, 224)"
                },
                "key": "Right-align axes explicitly via .view(1, 3, 1, 1) so broadcasting never silently blows up rank.",
                "stats": {"bcast": "(1, 3, 1, 1)"},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "From one intensity float to GPU-ready tensor batches",
                "body": [
                    "Scalar -> vector -> matrix -> image -> batch -> stride-safe broadcasting. Next in `L028`, multiply tensors with weights and send gradients flowing backward!"
                ],
                "key": "Mastering tensor shapes, views, and right-aligned broadcasting makes PyTorch/JAX fluency effortless.",
                "stats": {},
            },
        ],
    },
    "neurons-activations-and-backprop": {
        "summary": "Build artificial neurons with non-linear activations (ReLU, GELU, SiLU) and trace forward values + reverse-mode chain-rule gradients step by step.",
        "family": "neural",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["act", "Activation"], ["fwd", "Forward Pass"], ["grad", "Chain Rule"], ["pit", "Dead / Vanish"]],
        "prerequisite_slugs": ["tensors", "vectors-and-matrices"],
        "related_slugs": ["training-an-mlp", "pytorch", "optimizers-and-lr-schedules-sgd-adam"],
        "practical_applications": [
            "Every gradient update inside CNNs, MLPs, Transformers, and Diffusion UNets/DiTs",
            "Debugging exploding, vanishing, or dead-ReLU layers during training runs",
        ],
        "common_mistakes": [
            "Omitting non-linear activations between stacked Linear layers—collapsing 50 layers back into a single flat line W_total @ x",
            "Stacking deep sigmoid activations that saturate gradients toward 0.25^L vanishing near zero",
        ],
        "learn": [
            ["Compute a weighted neuron sum plus non-linear activation", 1],
            ["Prove why stacking pure linear layers without non-linearities collapses mathematically", 2],
            ["Contrast ReLU, Sigmoid, Tanh, and modern smooth GELU / SiLU activations", 3],
            ["Diagnose sigmoid vanishing saturation and dead-ReLU zero traps", 4],
            ["Compute exact reverse-mode chain-rule gradients on a numeric DAG by hand", 6],
            ["Write matrix linear-layer vector-Jacobian backward rules X^T @ dL/dY cleanly", 7],
        ],
        "steps": [
            {
                "name": "Neuron",
                "tag": "CONCEPT",
                "title": "A neuron blends inputs linearly, then applies a bend",
                "body": [
                    "One artificial neuron computes weighted dot product <code>z = w · x + b</code>, then passes <code>z</code> through a scalar non-linear switch <code>a = sigma(z)</code>."
                ],
                "key": "Linear projection mixes features; non-linearity lets networks bend decision boundaries.",
                "stats": {},
            },
            {
                "name": "Layer matmul",
                "tag": "MATH",
                "title": "Compute an entire dense hidden layer cleanly via X @ W + b",
                "body": [
                    "Stacking <code>H</code> neurons side-by-side turns vector <code>(B, d)</code> into matrix <code>Z = X @ W + b</code> of shape <code>(B, H)</code> in one fast matmul."
                ],
                "key": "Dense Linear(d, H) layers simply run parallel dot products per output neuron.",
                "stats": {"fwd": "Y = act(XW + b)"},
            },
            {
                "name": "Why activate?",
                "tag": "MATH",
                "title": "Why stacking 100 linear layers still draws only a straight line",
                "body": [
                    "Without an activation function, <code>W_2(W_1 x) = (W_2 W_1) x = W_eff x</code>—algebraically identical to a single shallow linear layer regardless of depth!"
                ],
                "key": "Non-linearities break associativity so depth builds genuinely hierarchical curves.",
                "stats": {},
            },
            {
                "name": "Activations",
                "tag": "CONCEPT",
                "title": "Compare Sigmoid, Tanh, ReLU, and modern GELU / SwiGLU",
                "body": [
                    "<code>ReLU(z) = max(0, z)</code> avoids positive saturation and trains fast. Smooth variants like <code>GELU</code> and gated <code>SiLU/SwiGLU</code> improve gradient flow around zero inside modern Transformers."
                ],
                "key": "ReLU dominates lightweight CNNs/MLPs; GELU and SwiGLU lead modern Transformers.",
                "stats": {"act": "ReLU / GELU"},
            },
            {
                "name": "Vanish / Dead",
                "tag": "PITFALL",
                "title": "When sigmoid gradients vanish or ReLUs die permanently",
                "body": [
                    "Sigmoid derivative peaks at just <code>0.25</code>—across 10 layers, <code>0.25^10 &lt; 10^-6</code> starves early weights completely! Meanwhile, huge negative bias pushes ReLU permanently &lt; 0 (<code>dead ReLU</code>, derivative 0 forever)."
                ],
                "key": "Residual skips, He/Xavier initialization, and smooth GELU keep gradients flowing cleanly.",
                "stats": {"pit": "0.25^L vanish"},
            },
            {
                "name": "Numeric DAG",
                "tag": "MATH",
                "title": "Trace forward numbers step-by-step on a tiny compute graph",
                "body": [
                    "With <code>x = 2, w = 3, b = -1</code>: linear <code>z = 2*3 - 1 = 5</code>, ReLU <code>a = max(0, 5) = 5</code>, squared error to <code>y = 7</code> equals <code>L = (5 - 7)^2 = 4</code>."
                ],
                "key": "Forward passes save intermediate activations needed during reverse backprop.",
                "stats": {},
            },
            {
                "name": "Backprop",
                "tag": "MATH",
                "title": "Trace error sensitivity backward via the Chain Rule",
                "body": [
                    "Reverse step-by-step: <code>dL/da = 2*(5 - 7) = -4</code> -> <code>da/dz = 1</code> (since z &gt; 0) -> <code>dL/dz = -4</code> -> <code>dL/dw = dL/dz * x = -4 * 2 = -8</code>! Increasing <code>w</code> strongly decreases loss."
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does reverse-mode autodiff (backpropagation) beat forward-mode finite differences when training a 1-billion-parameter neural network on a scalar loss?",
                    "options": [
                        "One single backward pass computes exact gradients with respect to ALL 1 billion parameters simultaneously in ~2x forward cost",
                        "Forward-mode computes zero gradients on linear layers",
                        "Backpropagation deletes all intermediate weights to save RAM",
                        "Finite differences cannot differentiate quadratic functions"
                    ],
                    "correct_index": 0,
                    "hint": "Compare 1,000,000,000 parameter-perturbation runs vs 1 reverse sweep from scalar loss L.",
                    "explanation": "Scalar-output reverse-mode autodiff propagates scalar downstream sensitivities backward to every weight in O(1) passes regardless of parameter count."
                },
                "key": "Backprop multiplies local upstream gradient times local operator derivative cleanly at every node.",
                "stats": {"grad": "dL/dw = -8"},
            },
            {
                "name": "Matrix grad",
                "tag": "CODE",
                "title": "Linear layer backward rule cleanly in matrix form",
                "body": [
                    "Given forward <code>Y = X @ W + b</code> and upstream gradient <code>dY</code>: <code>dW = X^T @ dY</code>, <code>dX = dY @ W^T</code>, and <code>db = sum(dY, axis=0)</code>!"
                ],
                "code": {
                    "language": "python",
                    "title": "linear_backprop_numpy.py",
                    "snippet": "def linear_backward(X, W, dY):\n    dW = X.T @ dY          # matches W shape (d_in, d_out)\n    db = dY.sum(axis=0)    # matches b shape (d_out,)\n    dX = dY @ W.T          # passes gradient backward to previous layer (B, d_in)\n    return dX, dW, db"
                },
                "key": "Notice every matrix backward rule simply matches tensor shapes by transpose!",
                "stats": {},
            },
            {
                "name": "Grad check",
                "tag": "DIAGNOSIS",
                "title": "Verify custom backward math cleanly against finite differences",
                "body": [
                    "Compare analytic backward <code>grad</code> vs numeric <code>(L(w+eps) - L(w-eps)) / (2*eps)</code> on tiny doubles (<code>torch.autograd.gradcheck</code>) to catch sign or shape bugs immediately."
                ],
                "key": "Gradcheck guarantees custom differentiable kernels match exact calculus.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "How deep neural networks learn seamlessly from mistakes",
                "body": [
                    "Linear projections -> non-linear bends -> reverse chain rule -> update every weight in parallel. Next in `L029`, assemble complete multi-layer perceptrons!"
                ],
                "key": "Forward stores activations; backward pushes blame accurately back to every parameter.",
                "stats": {},
            },
        ],
    },
    "training-an-mlp": {
        "summary": "Assemble Multi-Layer Perceptrons to separate curved moons/rings, run mini-batch SGD training loops, tune learning rates, and stop overfitting.",
        "family": "neural",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["arch", "Architecture"], ["bs", "Mini-Batch"], ["lr", "Step Size"], ["reg", "Early Stop"]],
        "prerequisite_slugs": ["neurons-activations-and-backprop", "logistic-regression"],
        "related_slugs": ["pytorch", "optimizers-and-lr-schedules-sgd-adam", "regularization-and-losses-dropout-label-smoothing"],
        "practical_applications": [
            "Non-linear tabular/embedding classifiers and feed-forward (FFN) blocks inside every Transformer",
            "Debugging loss divergence vs plateaus systematically by inspecting batch sanity first",
        ],
        "common_mistakes": [
            "Training on shuffled batches WITHOUT checking whether the network can overfit 1 tiny 16-example batch first",
            "Forgetting zero_grad() before backward() or leaving LR un-tuned so loss blows up to NaN on epoch 1",
        ],
        "learn": [
            ["Explain why single hyperplanes fail on spirals/moons while 2-layer MLPs bend boundaries", 1],
            ["Design MLP hidden layer widths, activations, and output head loss pairings", 2],
            ["Execute the 5-step training cycle: forward -> loss -> zero_grad -> backward -> step", 4],
            ["Balance speed vs gradient noise with mini-batch sizing", 5],
            ["Diagnose underfitting vs overfitting via train and validation loss curves", 7],
            ["Verify pipeline correctness cleanly by overfitting a tiny single batch first", 9],
        ],
        "steps": [
            {
                "name": "Curved problem",
                "tag": "PROBLEM",
                "title": "Can a shallow MLP separate nested crescent moons cleanly?",
                "body": [
                    "Logistic regression cuts space with one straight line—missing interlocking moons cleanly. Combining just 16 hidden ReLU neurons lets linear hyperplanes fold into curved decision regions."
                ],
                "key": "Universal Approximation: even a single wide hidden layer bends boundaries arbitrarily cleanly.",
                "stats": {},
            },
            {
                "name": "Layer stack",
                "tag": "SYSTEM",
                "title": "Build an MLP layer-by-layer: Linear -> ReLU -> Linear",
                "body": [
                    "Input <code>2 -> Hidden 32 (ReLU) -> Hidden 32 (ReLU) -> Output 1 logit</code>. Leave output logits raw—never wrap final output in ReLU or hand-clamp softmax before PyTorch's fused cross-entropy!"
                ],
                "key": "Keep final prediction layer unactivated raw logits so BCEWithLogitsLoss / CrossEntropyLoss runs numerically stable log-sum-exp.",
                "stats": {"arch": "2->32->32->1"},
            },
            {
                "name": "Confidence loss",
                "tag": "MATH",
                "title": "Score wrong confident logits steeply with Cross-Entropy",
                "body": [
                    "Logits feed directly into sigmoid-BCE (binary) or softmax-CE (multi-class), delivering crisp slope gradients whenever predictions diverge from ground truth."
                ],
                "key": "Logits + fused cross-entropy prevents numerical overflow/underflow.",
                "stats": {},
            },
            {
                "name": "Training loop",
                "tag": "CODE",
                "title": "Five recurring moves inside every neural training step",
                "body": [
                    "(1) Forward logits -> (2) Compute scalar loss -> (3) Clear stale gradients <code>zero_grad()</code> -> (4) Compute <code>loss.backward()</code> -> (5) Optimizer <code>step()</code>!"
                ],
                "code": {
                    "language": "python",
                    "title": "mlp_training_cycle.py",
                    "snippet": "for xb, yb in train_loader:\n    logits = model(xb)                 # 1. Forward\n    loss = loss_fn(logits, yb)         # 2. Loss\n    optimizer.zero_grad(set_to_none=True)  # 3. Clear old grads\n    loss.backward()                    # 4. Backprop\n    optimizer.step()                   # 5. Update weights"
                },
                "key": "Forgetting zero_grad() accumulates gradients across batches into bloated explosions.",
                "stats": {},
            },
            {
                "name": "Mini-batches",
                "tag": "CONCEPT",
                "title": "Learn cleanly from mini-batches (e.g. 64 samples at once)",
                "body": [
                    "Full-dataset batch GD wastes GPU waits between updates; batch-1 SGD bounces wildly and starves parallel cores. Mini-batches (<code>32–256</code>) hit the hardware + noise sweet spot."
                ],
                "key": "Mini-batch gradient variance even adds mild implicit regularization escaping flat bad saddles.",
                "stats": {"bs": "64 rows"},
            },
            {
                "name": "Learning rate",
                "tag": "PITFALL",
                "title": "LR too small stalls forever; LR too high catapults to NaN",
                "body": [
                    "The learning rate is your single highest-leverage hyperparameter. Sweep powers of 3/10 on a short test run before training full epochs."
                ],
                "key": "Check initial step sanity: loss near log(num_classes) at step 0, dropping smoothly thereafter.",
                "stats": {"lr": "3e-4..1e-2"},
            },
            {
                "name": "Boundary bends",
                "tag": "CONCEPT",
                "title": "Watch hidden ReLU kinks stitch together smooth curves",
                "body": [
                    "Each hidden ReLU neuron draws one linear half-space hinge; the second layer mixes and folds those kinks cleanly around crescent moons!"
                ],
                "key": "Hidden neurons learn local feature detectors collaboratively across layers.",
                "stats": {},
            },
            {
                "name": "Learning vs Mem",
                "tag": "DIAGNOSIS",
                "title": "Monitor Train vs Validation curves to spot memorization",
                "body": [
                    "When training loss keeps falling while validation loss bottoms out and turns upward, the MLP has begun memorizing random noise labels."
                ],
                "key": "Plot train & val loss together—divergence reveals generalization loss instantly.",
                "stats": {},
            },
            {
                "name": "Stop overfit",
                "tag": "SYSTEM",
                "title": "Three defenses: Weight Decay, Dropout, and Early Stopping",
                "body": [
                    "Shrink weights via <code>weight_decay</code>, zero random hidden activations via <code>Dropout</code>, and snapshot weights whenever validation loss hits a fresh minimum."
                ],
                "stats": {"reg": "Decay+Dropout"},
                "key": "Early stopping + weight decay + dropout restrain excess MLP capacity smoothly.",
            },
            {
                "name": "Debug batch",
                "tag": "RECAP",
                "title": "Debug rule #1: overfit one tiny batch to near-zero loss first",
                "body": [
                    "Before launching multi-hour sweeps, force your MLP to memorize a tiny 16-row slice with dropout off. If loss fails to reach ~0, fix learning rates, labels, or normalization shapes immediately!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Your brand-new PyTorch classifier stalls at constant loss across 20 epochs. What fastest sanity test isolates bugs in your forward/loss/backward code cleanly?",
                    "options": [
                        "Disable dropout and verify the model can easily overfit a single tiny 16-example batch down to ~0 loss",
                        "Scale the dataset to 10 million rows immediately",
                        "Train for 5,000 more epochs with lr = 1e-8",
                        "Delete all activation functions"
                    ],
                    "correct_index": 0,
                    "hint": "If a model cannot even memorize 16 identical examples, training code or labels are buggy.",
                    "explanation": "Single-batch memorization checks gradient wiring, loss reduction, LR scale, and target alignment in under 3 seconds."
                },
                "key": "Tiny-batch memorization separates code/wiring bugs from genuine data difficulty instantly.",
                "stats": {},
            },
        ],
    },
    "pytorch": {
        "summary": "Master PyTorch devices, dynamic autograd graphs, nn.Module parameters, DataLoaders, train/eval modes, checkpointing, and common bugs.",
        "family": "neural",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["dev", "Device"], ["auto", "Autograd"], ["mode", "train/eval"], ["ckpt", "state_dict"]],
        "prerequisite_slugs": ["training-an-mlp"],
        "related_slugs": ["jax-and-tinygrad", "training-mechanics-mixed-precision-checkpointing", "cnns-resnet"],
        "practical_applications": [
            "Writing reproducible GPU training pipelines cleanly with DataLoader pinning and state_dict checkpoints",
            "Preventing subtle inference accuracy regressions from leftover Dropout / running BatchNorm statistics",
        ],
        "common_mistakes": [
            "Running validation without model.eval() + torch.inference_mode(), keeping Dropout active and wasting gradient graph RAM",
            "Storing tensor loss history with loss_list.append(loss) instead of loss.item()—leaking the entire compute graph in RAM!",
        ],
        "learn": [
            ["Manage explicit CPU/CUDA/MPS tensor device placement cleanly", 1],
            ["Explain dynamic define-by-run autograd graph construction", 2],
            ["Register learnable parameters and submodules cleanly via nn.Module", 4],
            ["Feed shuffled asynchronous mini-batches via Dataset and DataLoader", 5],
            ["Toggle model.train() vs model.eval() + torch.inference_mode() correctly", 7],
            ["Save portable checkpoints with state_dict and prevent graph memory leaks", 8],
        ],
        "steps": [
            {
                "name": "Devices",
                "tag": "SYSTEM",
                "title": "Where does a tensor live? CPU, CUDA GPU, or Apple MPS",
                "body": [
                    "Every tensor sits on one explicit device. Move both model AND batch tensors to <code>cuda</code> or <code>mps</code>—mixing CPU weights with GPU inputs throws instant runtime crashes."
                ],
                "key": "Keep device = torch.device('cuda' if torch.cuda.is_available() else 'cpu') explicit and consistent.",
                "stats": {"dev": "cuda / mps / cpu"},
            },
            {
                "name": "Autograd",
                "tag": "CONCEPT",
                "title": "Define-by-run: PyTorch builds compute graphs dynamically on forward",
                "body": [
                    "Whenever any tensor with <code>requires_grad=True</code> participates in math, PyTorch attaches a <code>grad_fn</code> pointer forming a fresh Python-native DAG dynamically on every pass—allowing arbitrary Python <code>if/for</code> branches seamlessly!"
                ],
                "key": "Dynamic eager graphs make debugging with standard Python breakpoints effortless.",
                "stats": {"auto": "Dynamic DAG"},
            },
            {
                "name": "backward()",
                "tag": "MATH",
                "title": "One loss.backward() call populates .grad on every leaf tensor",
                "body": [
                    "Calling <code>loss.backward()</code> traverses the saved forward graph backwards and accumulates derivatives cleanly into <code>param.grad</code>."
                ],
                "key": "Remember gradients accumulate into .grad—always zero cleanly via zero_grad(set_to_none=True).",
                "stats": {},
            },
            {
                "name": "nn.Module",
                "tag": "CODE",
                "title": "Turn layers into reusable, inspectable nn.Module trees",
                "body": [
                    "Assigning sub-layers onto <code>self</code> inside an <code>nn.Module</code> registers weights automatically inside <code>model.parameters()</code>, <code>model.to(device)</code>, and <code>model.state_dict()</code>."
                ],
                "code": {
                    "language": "python",
                    "title": "pytorch_module_eval.py",
                    "snippet": "import torch, torch.nn as nn\n\nclass MLP(nn.Module):\n    def __init__(self, d_in=16, d_out=2):\n        super().__init__()\n        self.net = nn.Sequential(nn.Linear(d_in, 64), nn.GELU(), nn.Dropout(0.1), nn.Linear(64, d_out))\n    def forward(self, x):\n        return self.net(x)"
                },
                "key": "Never store raw layer lists in plain Python lists—use nn.ModuleList so parameters register cleanly.",
                "stats": {},
            },
            {
                "name": "DataLoader",
                "tag": "SYSTEM",
                "title": "Stream shuffled batches asynchronously via DataLoader workers",
                "body": [
                    "<code>Dataset</code> indexes sample pairs <code>(x_i, y_i)</code>; <code>DataLoader(..., batch_size=64, shuffle=True, num_workers=4, pin_memory=True)</code> overlaps disk decoding on CPU workers while GPU crunches the current step!"
                ],
                "key": "Only shuffle training loaders; preserve deterministic sequential order on validation/test.",
                "stats": {},
            },
            {
                "name": "Full loop",
                "tag": "SYSTEM",
                "title": "Assemble DataLoader + Module + AdamW cleanly",
                "body": [
                    "Epoch loop wraps training steps, followed by a clean validation sweep logging scalar float losses via <code>loss.item()</code>."
                ],
                "key": "Never keep raw Tensor objects inside metric logging lists—call .item() to release graph memory.",
                "stats": {},
            },
            {
                "name": "train vs eval",
                "tag": "PITFALL",
                "title": "Always flip model.eval() + torch.inference_mode() during validation",
                "body": [
                    "Training activates stochastic Dropout and BatchNorm running updates; evaluation freezes Dropout and uses fixed population normalization statistics.",
                    "Wrapping validation inside <code>with torch.inference_mode():</code> disables autograd graph retention, slashing RAM and speeding eval cleanly!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "If you log training loss using `history.append(loss)` instead of `history.append(loss.item())`, what bug hits after ~50 iterations?",
                    "options": [
                        "Massive GPU/CPU OOM memory leak because every `loss` Tensor stays attached to its entire intermediate autograd graph",
                        "Gradients flip sign from negative to positive",
                        "DataLoader stops shuffling epochs",
                        "PyTorch silently converts float32 weights into strings"
                    ],
                    "correct_index": 0,
                    "hint": "Every PyTorch Tensor returned from forward holds backward links keeping activations alive!",
                    "explanation": "Calling .item() extracts a plain Python float, severing references so intermediate activations free immediately."
                },
                "key": "Validation discipline = model.eval() + torch.inference_mode() + remember model.train() afterward.",
                "stats": {"mode": "eval + inf_mode"},
            },
            {
                "name": "Checkpointing",
                "tag": "SYSTEM",
                "title": "Save weights safely via state_dict rather than pickled objects",
                "body": [
                    "<code>torch.save(model.state_dict(), path)</code> saves pure parameter/buffer tensors cleanly without tying files to fragile source-code module class paths."
                ],
                "key": "Include optimizer_state_dict and epoch/step metadata whenever resuming long runs cleanly.",
                "stats": {"ckpt": "state_dict"},
            },
            {
                "name": "Common bugs",
                "tag": "DIAGNOSIS",
                "title": "Top silent bugs: stale grads, forgot eval, wrong view vs transpose",
                "body": [
                    "Never reshape transposed dims blindly via <code>view()</code>—always use <code>permute()</code> to swap spatial/sequence axes vs <code>reshape()</code>!"
                ],
                "key": "Check axis swaps carefully: .view() merges adjacent storage memory blindly; .permute() swaps semantic dims.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "PyTorch mental model: eager, modular, inspectable",
                "body": [
                    "Device discipline -> dynamic DAG -> nn.Module -> pinned DataLoader -> eval/inference_mode -> clean state_dict saves. Next in `L031`, compare functional compiled JAX & tinygrad!"
                ],
                "key": "PyTorch prioritizes dynamic developer clarity—and adds speed via torch.compile when shapes settle.",
                "stats": {},
            },
        ],
    },
    "jax-and-tinygrad": {
        "summary": "Compare functional stateless JAX transformations (grad, vmap, jit, pure PRNG keys) and minimalist lazy tinygrad against eager PyTorch.",
        "family": "neural",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["style", "Functional"], ["xform", "grad/vmap/jit"], ["rng", "Explicit Key"], ["comp", "XLA Fusion"]],
        "prerequisite_slugs": ["pytorch"],
        "related_slugs": ["graph-ir-rewrites-and-the-scheduler", "cuda-basics", "training-mechanics-mixed-precision-checkpointing"],
        "practical_applications": [
            "Ultra-fast TPU/multi-GPU XLA-compiled RL rollouts, scientific PDE models, and Gemini/Gemma research",
            "Minimalist compiler hacking and single-file kernel experimentation with tinygrad",
        ],
        "common_mistakes": [
            "Mutating arrays in place inside JAX JIT-compiled pure functions or reusing the same PRNG key across draws",
            "Evaluating dynamic Python data-dependent loops inside @jax.jit causing slow repeated trace recompilations",
        ],
        "learn": [
            ["Contrast imperative OOP PyTorch state against pure functional stateless JAX", 1],
            ["Apply grad(), vmap(), and jit() composable function transforms cleanly", 3],
            ["Manage explicit functional PRNG key splitting safely", 4],
            ["Understand JIT tracing vs compilation cost and static shape constraints", 5],
            ["Vectorize single-example math seamlessly across batches via jax.vmap", 7],
            ["Explain tinygrad's lazy AST fusion philosophy across ~1k lines of core code", 9],
        ],
        "steps": [
            {
                "name": "Different tools",
                "tag": "CONCEPT",
                "title": "Same neural math—three completely different execution models",
                "body": [
                    "PyTorch stores weights inside mutable objects; JAX keeps pure stateless Python math + functional transforms; tinygrad compiles everything lazily onto minimal primitive ops."
                ],
                "key": "Knowing multiple execution paradigms deepens your grasp of compilers, memory, and parallelism.",
                "stats": {"style": "Pure Functional"},
            },
            {
                "name": "Functional NumPy",
                "tag": "CONCEPT",
                "title": "JAX starts as immutable NumPy running smoothly on TPUs and GPUs",
                "body": [
                    "<code>jax.numpy</code> mirrors NumPy syntax cleanly, except arrays are immutable—returning updated copies via <code>x.at[0].set(5)</code> so pure compilers reason cleanly without hidden side effects."
                ],
                "key": "Immutability unlocks fearless mathematical differentiation and XLA compiler fusion.",
                "stats": {},
            },
            {
                "name": "jax.grad",
                "tag": "MATH",
                "title": "Turn any scalar-returning Python function into its exact gradient",
                "body": [
                    "Calling <code>grad_fn = jax.grad(loss_fn)</code> takes a function <code>(params, x, y) -> scalar</code> and returns a brand-new function computing exact parameter gradients directly!"
                ],
                "key": "Parameters travel explicitly as arguments (pytrees) rather than hidden self fields.",
                "stats": {},
            },
            {
                "name": "Pure RNG keys",
                "tag": "PITFALL",
                "title": "Why JAX makes randomness an explicit split PRNG key",
                "body": [
                    "Global mutable random state breaks pure parallelism and determinism. JAX threads explicit keys <code>key, subkey = jax.random.split(key)</code> everywhere—making dropout & distributed sharding reproducible!"
                ],
                "key": "Never reuse a PRNG key directly twice or identical dropout masks repeat cleanly.",
                "stats": {"rng": "random.split(k)"},
            },
            {
                "name": "jax.jit trace",
                "tag": "SYSTEM",
                "title": "@jax.jit traces abstract shapes once, then fuses via XLA",
                "body": [
                    "Tracing runs Python once with abstract shape-dtype placeholders to capture an XLA graph, fusing pointwise chains + removing Python interpreter overhead completely."
                ],
                "key": "JIT fuses elementwise arithmetic into single fast HBM passes without intermediate allocations.",
                "stats": {"comp": "XLA Graph"},
            },
            {
                "name": "Compile cost",
                "tag": "PITFALL",
                "title": "Pay XLA compilation cost once—avoid dynamic changing shapes",
                "body": [
                    "Calling a JIT function on varying unpadded string/sequence lengths triggers expensive full XLA recompilation on every new shape! Pad inputs to bucketed static shapes cleanly."
                ],
                "key": "Keep tensor shapes predictable so XLA compiles once and flies afterward.",
                "stats": {},
            },
            {
                "name": "vmap magic",
                "tag": "CODE",
                "title": "Write code for ONE example, scale to batches cleanly with vmap",
                "body": [
                    "Instead of debugging tricky batch-index broadcasting manually, write <code>predict(params, single_x)</code> cleanly, then apply <code>jax.vmap(predict, in_axes=(None, 0))</code>!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does JAX forbid ordinary Python mutating random numbers inside `@jax.jit` and require explicit `key, sub = jax.random.split(key)`?",
                    "options": [
                        "Hidden global RNG mutation breaks functional purity, ruining parallel XLA compilation and deterministic reproducibility across devices",
                        "GPUs cannot generate 32-bit integers",
                        "vmap strips all negative values from arrays",
                        "split() reduces memory by deleting weights"
                    ],
                    "correct_index": 0,
                    "hint": "Notice @jax.jit executes the compiled graph rather than re-running Python side effects cleanly.",
                    "explanation": "Pure functions must yield identical outputs for identical inputs cleanly—explicit PRNG keys preserve determinism under XLA transformations and sharding."
                },
                "code": {
                    "language": "python",
                    "title": "jax_grad_vmap_jit.py",
                    "snippet": "import jax, jax.numpy as jnp\n\ndef mse(params, x, y):\n    pred = jnp.dot(x, params[\"w\"]) + params[\"b\"]\n    return (pred - y) ** 2\n\n@jax.jit\ndef batch_loss(params, X, y):\n    return jnp.mean(jax.vmap(mse, in_axes=(None, 0, 0))(params, X, y))"
                },
                "key": "Transforms compose cleanly in any order: jit(grad(vmap(fn))) works naturally!",
                "stats": {"xform": "jit(grad(vmap))"},
            },
            {
                "name": "Train step",
                "tag": "SYSTEM",
                "title": "Make the entire training update one pure compiled step",
                "body": [
                    "Pass <code>(params, opt_state)</code> into a single <code>@jax.jit</code> step returning updated pytrees—zero Python dispatch overhead between forward, backward, and optimizer!"
                ],
                "key": "Modern PyTorch torch.compile captures similar static regions via TorchDynamo + Inductor.",
                "stats": {},
            },
            {
                "name": "tinygrad",
                "tag": "CONCEPT",
                "title": "tinygrad: minimalism with lazy DAG execution (~15 core ops)",
                "body": [
                    "<code>tinygrad</code> demonstrates deep compiler truth cleanly: reduce every neural network down to just ~15 unary/binary/reduce/movement primitives, build graphs lazily, fuse chains, and call <code>.realize()</code>!"
                ],
                "key": "Lazy AST construction lets even tiny frameworks emit fused Metal/CUDA kernels without bloated opsets.",
                "stats": {},
            },
            {
                "name": "Choice",
                "tag": "RECAP",
                "title": "Choose the framework that matches your workload",
                "body": [
                    "Vast ecosystem + fast research iteration -> PyTorch (+ torch.compile). TPUs, per-sample grads/vmap, giant SPMD scaling -> JAX. Compiler education / ultra-compact runtime -> tinygrad."
                ],
                "key": "Understanding eager vs traced lazy compilation empowers you in any modern AI stack.",
                "stats": {},
            },
        ],
    },
    "optimizers-and-lr-schedules-sgd-adam": {
        "summary": "Accelerate deep network convergence using SGD with Momentum, per-parameter RMSProp/Adam adaptive steps, decoupled weight decay (AdamW), warmup, and cosine schedules.",
        "family": "scatter",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["mom", "Momentum"], ["adam", "Adam m/v"], ["wd", "AdamW Decay"], ["mem", "State RAM"]],
        "prerequisite_slugs": ["neurons-activations-and-backprop", "training-an-mlp"],
        "related_slugs": ["normalization-layers", "training-mechanics-mixed-precision-checkpointing", "pretraining-at-scale-scaling-laws-distributed-training"],
        "practical_applications": [
            "Standard LLM & Vision Transformer recipe: AdamW + linear warmup + cosine decay + gradient clipping",
            "Budgeting GPU VRAM accurately accounting for Adam's 8 bytes/param FP32 optimizer states",
        ],
        "common_mistakes": [
            "Coupling L2 penalty inside raw gradients with adaptive Adam instead of decoupled AdamW weight decay",
            "Skipping linear LR warmup on Transformers so huge initial noisy adaptive steps scramble early LayerNorm statistics",
        ],
        "learn": [
            ["Explain why vanilla SGD zigzags violently across narrow ravines", 1],
            ["Dampen oscillations using exponential velocity Momentum", 2],
            ["Adapt per-parameter step sizes using squared gradient averages (RMSProp/Adam)", 3],
            ["Decouple weight decay cleanly from adaptive gradients in AdamW", 5],
            ["Combine linear LR warmup with smooth cosine annealing decay", 6],
            ["Budget optimizer RAM states (1x SGD vs 2x Momentum vs 3x AdamW)", 9],
        ],
        "steps": [
            {
                "name": "Ravines",
                "tag": "PROBLEM",
                "title": "Finding valley bottoms when steep walls cause SGD to zigzag",
                "body": [
                    "Deep loss surfaces look like narrow steep-walled canyons: gradients swing violently across steep walls while creeping slowly along the flat valley floor."
                ],
                "key": "Plain fixed-LR SGD cannot simultaneously calm walls and accelerate gently along flat directions.",
                "stats": {},
            },
            {
                "name": "Momentum",
                "tag": "MATH",
                "title": "Give the optimizer physical velocity memory (beta ≈ 0.9)",
                "body": [
                    "Keep exponential moving gradient average <code>v_t = 0.9 * v_{t-1} + g_t</code>. Across zigzags, opposing wall signs cancel out cleanly; along steady valley slopes, velocity compounds smoothly!"
                ],
                "key": "Momentum dampens perpendicular oscillation while accelerating consistent downhill progress.",
                "stats": {"mom": "beta = 0.9"},
            },
            {
                "name": "Adaptive scale",
                "tag": "MATH",
                "title": "Rare parameters need larger steps than hyper-active weights",
                "body": [
                    "In embedding tables, frequent tokens (<code>\"the\"</code>) see massive gradients every batch while rare technical words barely tick. Scaling step inversely by root moving average squared gradients (<code>sqrt(v_sq) + eps</code>) normalizes per-weight step sizes automatically!"
                ],
                "key": "Adaptive RMS scaling shrinks noisy huge-gradient steps and amplifies sparse rare gradients.",
                "stats": {},
            },
            {
                "name": "Adam",
                "tag": "MATH",
                "title": "Adam unites Momentum (m_t) + RMS scaling (v_t) + bias correction",
                "body": [
                    "Track both mean gradient <code>m_t</code> (beta1=0.9) and squared magnitude <code>v_t</code> (beta2=0.999), debiasing early zero-start steps (<code>1 - beta^t</code>) and stepping cleanly via <code>m_hat / (sqrt(v_hat) + 1e-8)</code>."
                ],
                "key": "Adam stabilizes erratic transformer and sparse NLP training where plain SGD stalls.",
                "stats": {"adam": "m_t / sqrt(v_t)"},
            },
            {
                "name": "AdamW",
                "tag": "SYSTEM",
                "title": "Decouple weight decay cleanly in AdamW",
                "body": [
                    "Adding L2 directly into gradient <code>g_t</code> divides the L2 shrink by adaptive <code>sqrt(v_t)</code>—meaning huge-gradient weights ironically get LESS regularization!",
                    "<code>AdamW</code> decays weights directly outside adaptive scaling: <code>w <- (1 - lr * wd) * w - lr * adam_step</code>."
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why did AdamW replace naive L2-in-Adam across virtually all deep learning and LLM training?",
                    "options": [
                        "L2 added into gradient g_t gets divided by adaptive sqrt(v_t), shrinking large-gradient weights inconsistently; decoupled weight decay applies uniform proportional shrinkage",
                        "AdamW deletes momentum memory to run 2x faster",
                        "AdamW eliminates the need for learning rates",
                        "L2 penalty crashes FP16 training immediately"
                    ],
                    "correct_index": 0,
                    "hint": "Look at what happens when g_t += wd*w is fed into Adam's denominator sqrt(v_t).",
                    "explanation": "Decoupling ensures every parameter undergoes consistent multiplicative shrinkage regardless of historical gradient variance."
                },
                "key": "Always choose AdamW over legacy L2-Adam for deep nets and Transformers.",
                "stats": {"wd": "Decoupled wd"},
            },
            {
                "name": "Warmup",
                "tag": "SYSTEM",
                "title": "Start with linear LR warmup to protect early variance estimates",
                "body": [
                    "At step 1, Adam's variance accumulator <code>v_t</code> is noisy and random weights produce huge spikes. Ramping LR linearly from <code>0 -> peak_lr</code> over the first ~1–5% of steps prevents early divergence."
                ],
                "key": "Linear warmup lets initial variance estimates and LayerNorm scales settle safely.",
                "stats": {},
            },
            {
                "name": "Cosine decay",
                "tag": "MATH",
                "title": "Slow step size smoothly down a cosine curve toward the minimum",
                "body": [
                    "Decay LR smoothly via <code>eta_min + 0.5*(eta_max - eta_min)*(1 + cos(pi * t / T))</code> so the model takes bold exploratory steps mid-run and settles softly into wide flat minima at the end."
                ],
                "code": {
                    "language": "python",
                    "title": "adamw_warmup_cosine.py",
                    "snippet": "import torch, math\n\nopt = torch.optim.AdamW(model.parameters(), lr=3e-4, betas=(0.9, 0.95), weight_decay=0.1)\n# Linear warmup 200 steps -> cosine decay to 10% min_lr over total_steps\nsched = torch.optim.lr_scheduler.LambdaLR(\n    opt, lambda s: (s + 1) / 200 if s < 200 else 0.1 + 0.45 * (1 + math.cos(math.pi * (s - 200) / 9800))\n)"
                },
                "key": "Linear warmup + cosine decay is the standard stable LLM schedule.",
                "stats": {},
            },
            {
                "name": "Clip & scale",
                "tag": "SYSTEM",
                "title": "Clip gradient norms (1.0) and scale LR carefully with batch size",
                "body": [
                    "Rescale total parameter gradient vector norm cleanly above <code>max_norm = 1.0</code> so noisy bad batches never blow weights to NaN."
                ],
                "key": "Global grad-norm clipping acts as a cheap insurance policy on spiky text/RL batches.",
                "stats": {},
            },
            {
                "name": "Optimizer RAM",
                "tag": "PITFALL",
                "title": "Every optimizer state doubles or triples GPU memory costs!",
                "body": [
                    "For <code>P = 7B</code> parameters in FP16 weights (<code>14 GB</code>): AdamW keeps FP32 master weights + m + v = <code>12 bytes/param = 84 GB</code> solely for optimizer + master state! That explains why 8-bit Adam, Adafactor, and ZeRO sharding matter."
                ],
                "interview": "Always break down the exact 16 bytes/param memory rule (weights + grads + FP32 Adam states) when sizing training clusters!",
                "key": "Adam trades 8–12 bytes/param extra VRAM for rapid smooth convergence.",
                "stats": {"mem": "8B+ states/param"},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Standard reliable optimization recipe",
                "body": [
                    "AdamW (<code>betas=(0.9, 0.95), wd=0.1</code>) + linear warmup + cosine decay + <code>clip_grad_norm_(1.0)</code> (or SGD+Momentum for classic CNNs)."
                ],
                "key": "Pair clean optimization schedules with normalization layers (`L033`) to train very deep architectures effortlessly.",
                "stats": {},
            },
        ],
    },
    "normalization-layers": {
        "summary": "Keep signal magnitudes crisp across deep networks with BatchNorm, LayerNorm, GroupNorm, and Pre-LN RMSNorm.",
        "family": "neural",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["bn", "BatchNorm"], ["ln", "LayerNorm"], ["rms", "RMSNorm"], ["place", "Pre-Norm"]],
        "prerequisite_slugs": ["optimizers-and-lr-schedules-sgd-adam"],
        "related_slugs": ["training-mechanics-mixed-precision-checkpointing", "cnns-resnet", "the-transformer-block"],
        "practical_applications": [
            "Using RMSNorm + Pre-LN inside modern LLMs (Llama, Mistral, Gemma) for rock-solid gradient flow",
            "Swapping BatchNorm -> GroupNorm on tiny-batch object detection and segmentation jobs",
        ],
        "common_mistakes": [
            "Putting BatchNorm into variable-length Transformers or batch_size=2 detection jobs (noisy batch stats ruin val accuracy)",
            "Using Post-LN without careful warmup in very deep (>24-layer) Transformers causing gradient imbalance",
        ],
        "learn": [
            ["Explain why normalizing intermediate activations smooths optimization landscapes", 1],
            ["Compute BatchNorm across the batch axis per channel with running eval buffers", 2],
            ["Explain why LayerNorm normalizes across feature dimension per token independently", 5],
            ["Contrast GroupNorm for small-batch vision against BatchNorm/LayerNorm", 6],
            ["Compute fast RMSNorm without mean subtraction cleanly for Transformers", 7],
            ["Compare Pre-Norm vs Post-Norm placement for residual stability", 8],
        ],
        "steps": [
            {
                "name": "Stability problem",
                "tag": "PROBLEM",
                "title": "Keep activations from shrinking to zero or blowing up across depth",
                "body": [
                    "Multiplying 50 linear matrices sequentially either collapses activations exponentially toward 0 or blows them to infinity—normalizing after layers resets mean/variance cleanly."
                ],
                "key": "Smoothly conditioned activation scales let optimizers take crisp, confident larger learning steps.",
                "stats": {},
            },
            {
                "name": "Why BN helps",
                "tag": "CONCEPT",
                "title": "Why Normalization smooths loss landscapes drastically",
                "body": [
                    "Beyond fighting covariate shift, normalization bounds step curvatures cleanly (smoothing Lipschitz gradients) so higher learning rates train fast without divergence!"
                ],
                "key": "Normalization stabilizes gradient magnitudes across every depth cleanly.",
                "stats": {},
            },
            {
                "name": "BatchNorm",
                "tag": "SYSTEM",
                "title": "BatchNorm normalizes each channel across the whole batch",
                "body": [
                    "For 4D tensor <code>(B, C, H, W)</code>, BatchNorm averages over <code>(B, H, W)</code> per channel <code>c</code>—making samples in a batch gently depend on one another during training!"
                ],
                "key": "BatchNorm mixes statistics across samples in a mini-batch—great for B>=32 CNNs, problematic for tiny batches.",
                "stats": {"bn": "Norm (B,H,W)"},
            },
            {
                "name": "By hand",
                "tag": "MATH",
                "title": "Normalize four channel activations -> subtract mean, divide std, scale gamma+beta",
                "body": [
                    "Given <code>[2, 4, 4, 6]</code>: mean=4, std=sqrt(2)≈1.414 -> zero-centered <code>[-1.41, 0, 0, +1.41]</code> -> learnable affine <code>gamma * x_hat + beta</code> restores representational freedom!"
                ],
                "key": "Learnable scale gamma and shift beta allow layers to recover any beneficial scale if needed.",
                "stats": {},
            },
            {
                "name": "Train/Eval BN",
                "tag": "PITFALL",
                "title": "Why BatchNorm behaves completely differently at inference vs training",
                "body": [
                    "At inference you may predict <code>1 single photo</code> (batch=1, variance=0!). So BatchNorm maintains exponential moving averages (<code>running_mean, running_var</code>) during training and locks them frozen inside <code>model.eval()</code>."
                ],
                "key": "Forgetting model.eval() on a BatchNorm ResNet breaks single-image inference catastrophically.",
                "stats": {},
            },
            {
                "name": "LayerNorm",
                "tag": "CONCEPT",
                "title": "LayerNorm normalizes per token across d_model—zero batch coupling!",
                "body": [
                    "Transformers handle varying sequence lengths and distributed micro-batches cleanly because <code>LayerNorm</code> computes mean & variance strictly across the <code>d_model</code> feature vector of EACH single token independently!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why do Transformers and LLMs use LayerNorm / RMSNorm rather than BatchNorm?",
                    "options": [
                        "LayerNorm/RMSNorm normalize strictly across hidden features per individual token independently, handling variable sequence lengths and batch=1 inference cleanly",
                        "BatchNorm cannot compute square roots cleanly on GPUs",
                        "LayerNorm cuts parameter count by 50%",
                        "BatchNorm only supports integers"
                    ],
                    "correct_index": 0,
                    "hint": "Compare normalizing across batch axis (B, T) vs feature axis (d_model).",
                    "explanation": "Zero cross-batch dependence eliminates variable-padding noise, distributed sync overhead, and batch-size-1 mismatch."
                },
                "key": "Zero batch dependency makes LayerNorm ideal for sequences, RNNs, RL, and distributed training.",
                "stats": {"ln": "Norm (d_model)"},
            },
            {
                "name": "GroupNorm",
                "tag": "VARIANT",
                "title": "GroupNorm bridges BN and LN for tiny-batch computer vision",
                "body": [
                    "Splitting channels (e.g. 64 channels -> 8 groups of 8) normalizes spatial activations cleanly per image without cross-batch reliance—standard in medical segmentation & object detection."
                ],
                "key": "GroupNorm rescues spatial vision models whenever GPU RAM forces batch_size = 1..4.",
                "stats": {},
            },
            {
                "name": "RMSNorm",
                "tag": "CODE",
                "title": "RMSNorm drops mean subtraction cleanly for faster LLM kernels",
                "body": [
                    "<code>RMSNorm</code> skips computing & subtracting mean—dividing strictly by root-mean-square <code>x / sqrt(mean(x^2) + eps) * gamma</code>, cutting one memory reduction pass while matching LayerNorm accuracy cleanly!"
                ],
                "code": {
                    "language": "python",
                    "title": "rmsnorm_implementation.py",
                    "snippet": "import torch\n\ndef rms_norm(x: torch.Tensor, gamma: torch.Tensor, eps: float = 1e-6) -> torch.Tensor:\n    # Upcast inside FP16/BF16 kernels to prevent square sum overflow\n    x_fp32 = x.float()\n    rms = torch.rsqrt(x_fp32.pow(2).mean(dim=-1, keepdim=True) + eps)\n    return (x_fp32 * rms).to(x.dtype) * gamma"
                },
                "key": "RMSNorm powers Llama, Mistral, DeepSeek, and Qwen with cleaner fused SRAM kernels.",
                "stats": {"rms": "No mean shift"},
            },
            {
                "name": "Pre vs Post",
                "tag": "SYSTEM",
                "title": "Pre-Norm keeps a clean unblocked gradient superhighway",
                "body": [
                    "<code>Post-LN</code> (<code>Norm(x + f(x))</code>) passes gradients through Norm on the main skip spine; <code>Pre-LN</code> (<code>x + f(Norm(x))</code>) leaves an identity residual highway untouched from step 1 to layer 80—eliminating delicate warmup crashes!"
                ],
                "key": "Pre-LN trades tiny top-layer redundancy for effortless deep stability across 100+ blocks.",
                "stats": {"place": "x + f(Norm(x))"},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Choose the exact normalization layer per domain",
                "body": [
                    "Large-batch CNNs -> BatchNorm. Tiny-batch detection/diffusion VAEs -> GroupNorm. Transformers/LLMs -> Pre-LN RMSNorm."
                ],
                "key": "Normalization choice dictates batch independence, precision safety, and kernel bandwidth.",
                "stats": {},
            },
        ],
    },
    "regularization-and-losses-dropout-label-smoothing": {
        "summary": "Prevent deep memorization with weight decay, Dropout + inverted scaling, data augmentation, label smoothing, and task-matched focal/Huber losses.",
        "family": "neural",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["drop", "Inverted Drop"], ["ls", "Label Smooth"], ["loss", "Task Loss"], ["grad", "Softmax Grad"]],
        "prerequisite_slugs": ["normalization-layers", "regularization-l1-l2-ridge-lasso"],
        "related_slugs": ["training-mechanics-mixed-precision-checkpointing", "distillation-pruning-and-numerical-stability"],
        "practical_applications": [
            "Preventing Vision Transformer & MLP overfitting via decoupled weight decay + RandAugment + Mixup",
            "Taming extreme foreground-vs-background imbalance in object detectors via Focal Loss",
        ],
        "common_mistakes": [
            "Dropping neurons during training WITHOUT scaling surviving neurons by 1 / (1 - p), making eval brightness jump",
            "Forcing cross-entropy probabilities toward exact 1.0 (infinite logits!) without label smoothing",
        ],
        "learn": [
            ["Explain why overparameterized nets easily memorize random noise labels", 1],
            ["Apply inverted Dropout during training and cleanly zero dropout overhead at eval", 3],
            ["Use domain-invariant data augmentation cleanly without violating label semantics", 4],
            ["Prevent overconfident logit saturation with Label Smoothing (eps = 0.1)", 5],
            ["Pick Huber or Focal losses when outliers or 1000:1 skew break plain MSE/CE", 7],
            ["Relate Softmax + Cross-Entropy gradient cleanly to (p_hat - target)", 8],
        ],
        "steps": [
            {
                "name": "Memorization",
                "tag": "PROBLEM",
                "title": "Deep nets have enough capacity to memorize completely random labels",
                "body": [
                    "Even deep MLPs fit shuffled garbage noise to 100% training accuracy—proving generalization requires deliberate structural constraints and proper training signals."
                ],
                "key": "Capacity without regularization or data diversity memorizes training noise cleanly.",
                "stats": {},
            },
            {
                "name": "Weight decay",
                "tag": "MATH",
                "title": "Weight decay keeps parameter norms bounded",
                "body": [
                    "Multiplying parameters gently toward zero (<code>wd * w</code>) prevents weights from growing huge to memorize spiky single-example quirks."
                ],
                "key": "Decay bias and Norm scale parameters cleanly (exempt 1D norm weights from decay in AdamW!).",
                "stats": {},
            },
            {
                "name": "Dropout",
                "tag": "CONCEPT",
                "title": "Dropout prevents fragile neuron co-adaptation",
                "body": [
                    "During each training step, randomly zero out hidden activations with probability <code>p</code> (e.g. <code>0.1..0.5</code>), forcing redundant parallel pathways rather than brittle reliance on single features."
                ],
                "key": "Dropout acts roughly like averaging exponentially many thinned sub-networks efficiently.",
                "stats": {"drop": "p = 0.1..0.3"},
            },
            {
                "name": "Inverted scaling",
                "tag": "MATH",
                "title": "Why PyTorch divides surviving activations by (1 - p) during training",
                "body": [
                    "If <code>p = 0.5</code> halves active units during training, expected layer sum halves unless scaled up! Dividing surviving outputs by <code>1 / (1 - p) = 2x</code> during training lets inference run clean untouched identity cleanly!"
                ],
                "key": "Inverted dropout keeps inference completely free of extra scaling multipliers.",
                "stats": {},
            },
            {
                "name": "Augmentation",
                "tag": "SYSTEM",
                "title": "Synthesize free label-preserving diversity via augmentations",
                "body": [
                    "Flip, random-crop, color-jitter images—or Mixup/CutMix training labels safely. Caution: NEVER horizontally flip road-sign direction labels (left arrow -> right arrow breaks labels!)."
                ],
                "key": "Good augmentations respect true semantic label invariances strictly.",
                "stats": {},
            },
            {
                "name": "Label smooth",
                "tag": "MATH",
                "title": "The confident target doesn't need to be rigid 1.000",
                "body": [
                    "Hard <code>[0, 1, 0]</code> targets push logits toward infinity because softmax only hits 1.0 at +infinity! Label smoothing softens targets slightly (e.g. <code>[0.05, 0.90, 0.05]</code>), calibrating logits nicely cleanly."
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "If p_drop = 0.5, why does modern Inverted Dropout double surviving activations (multiply by 2) during training rather than halving weights at evaluation?",
                    "options": [
                        "So expected activation sum stays balanced during training AND evaluation runs completely clean without extra multiplier scaling overhead",
                        "To double effective batch size on GPUs",
                        "Because PyTorch cannot multiply floats by 0.5 during inference",
                        "To zero out negative gradients cleanly"
                    ],
                    "correct_index": 0,
                    "hint": "Inference latency matters most—keep eval path identity-clean!",
                    "explanation": "Inverted scaling adjusts expectation during training (/(1-p)) so model.eval() needs zero runtime dropout adjustments."
                },
                "key": "Label smoothing stops extreme logit inflation and improves model calibration slightly.",
                "stats": {"ls": "eps = 0.1"},
            },
            {
                "name": "Focal / Huber",
                "tag": "VARIANT",
                "title": "Not every error deserves uniform treatment: Huber & Focal losses",
                "body": [
                    "<code>Huber loss</code> behaves quadratically near zero error and linearly on far outliers; <code>Focal Loss</code> multiplies cross-entropy by <code>(1 - p_t)^gamma</code> to suppress thousands of trivial background boxes so detection focuses cleanly on hard foreground objects!"
                ],
                "code": {
                    "language": "python",
                    "title": "focal_and_smoothed_ce.py",
                    "snippet": "import torch, torch.nn.functional as F\n\n# 1. Native PyTorch label smoothing\nce_smooth = F.cross_entropy(logits, targets, label_smoothing=0.1)\n\n# 2. Binary Focal Loss suppressing confident easy negatives\nbce = F.binary_cross_entropy_with_logits(bin_logits, bin_y, reduction=\"none\")\np_t = torch.exp(-bce)\nfocal = ((1 - p_t) ** 2.0 * bce).mean()"
                },
                "key": "Adapt loss shape directly to noise tails (Huber) or severe imbalance (Focal).",
                "stats": {"loss": "Focal / Smooth CE"},
            },
            {
                "name": "Choose objective",
                "tag": "SYSTEM",
                "title": "Pair output geometry, loss, and ranking goal systematically",
                "body": [
                    "Classification -> Smooth CE. Object detection -> Focal + GIoU Box loss. Ranking -> Pairwise Margin / InfoNCE. Regression with noise spikes -> Huber."
                ],
                "key": "Choosing the right loss often beats tweaking layer widths cleanly.",
                "stats": {},
            },
            {
                "name": "Softmax grad",
                "tag": "MATH",
                "title": "Why gradient simplifies neatly to (predicted - target)",
                "body": [
                    "Just like binary logistic regression, vector gradient of Softmax + Cross-Entropy cleanly collapses to <code>dL/dz = p_softmax - y_target</code>—zero numerical division blowups!"
                ],
                "key": "Gradient magnitude directly equals residual probability mismatch.",
                "stats": {"grad": "p - y_target"},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Combine right constraints with the right training objective",
                "body": [
                    "Decoupled weight decay (skipping 1D norm/bias) + selective dropout + invariant augmentation + calibrated losses."
                ],
                "key": "Modern regularizers improve generalization AND calibration together.",
                "stats": {},
            },
        ],
    },
    "training-mechanics-mixed-precision-checkpointing": {
        "summary": "Fit giant models onto real GPUs via BF16/FP16 Automatic Mixed Precision, loss scaling, activation checkpointing, and gradient accumulation.",
        "family": "gpu",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["amp", "Precision"], ["act", "Act. Memory"], ["ckpt", "Recompute"], ["accum", "Grad Accum"]],
        "prerequisite_slugs": ["pytorch", "optimizers-and-lr-schedules-sgd-adam", "normalization-layers"],
        "related_slugs": ["distillation-pruning-and-numerical-stability", "pretraining-at-scale-scaling-laws-distributed-training", "cuda-basics"],
        "practical_applications": [
            "Training 7B+ parameters on 24GB–80GB GPUs via BF16 + gradient checkpointing + microbatching",
            "Eliminating CPU DataLoader bottlenecks starving expensive GPU Tensor Cores",
        ],
        "common_mistakes": [
            "Summing un-averaged micro-batch losses during gradient accumulation—multiplying effective learning rate by accum_steps!",
            "Running legacy FP16 without GradScaler loss scaling (causing small gradients to underflow silently to exact zero)",
        ],
        "learn": [
            ["Account for full training VRAM: weights, gradients, FP32 optimizer states, and activations", 1],
            ["Contrast FP32, legacy FP16 (narrow exponent), and BF16 (wide exponent range)", 2],
            ["Explain why GradScaler rescues underflowing FP16 gradients safely", 3],
            ["Keep master weights in FP32 while executing GEMMs fast in BF16/FP16 AMP", 4],
            ["Cut activation VRAM steeply via Activation / Gradient Checkpointing recomputation", 6],
            ["Simulate huge effective batches via normalized Gradient Accumulation steps", 7],
        ],
        "steps": [
            {
                "name": "VRAM shock",
                "tag": "PROBLEM",
                "title": "Why a 4 GB parameter model OOMs a 24 GB GPU immediately",
                "body": [
                    "A 1B FP32 model weighs <code>4 GB</code> statically—yet training needs <code>4 GB</code> grads + <code>8 GB</code> Adam states + huge intermediate forward <code>activations</code> saved across every layer for backprop!"
                ],
                "key": "Activation tensors often dominate single-GPU VRAM at long sequence lengths or large batches.",
                "stats": {},
            },
            {
                "name": "FP16 vs BF16",
                "tag": "CONCEPT",
                "title": "Fewer bits: why BF16 beats legacy FP16 cleanly on Ampere+",
                "body": [
                    "<code>FP16</code> gives 5 exponent bits (max 65,504; underflows below 6e-5!). <code>BF16</code> keeps ALL 8 exponent bits of FP32—matching FP32 overflow/underflow safety cleanly while doubling Tensor Core FLOPs and halving bandwidth!"
                ],
                "key": "Prefer BF16 natively on RTX 30xx/A100/H100+ GPUs cleanly avoiding FP16 underflow bugs.",
                "stats": {"amp": "BF16 / FP16"},
            },
            {
                "name": "Loss scaling",
                "tag": "SYSTEM",
                "title": "When using legacy FP16, GradScaler rescues tiny underflowing gradients",
                "body": [
                    "Multiply loss by a large dynamic scale (e.g. <code>65536</code>) before <code>.backward()</code> so tiny gradients shift up out of FP16 underflow -> divide by scale before updating FP32 master weights (skip step cleanly if NaN overflow occurs)."
                ],
                "key": "BF16 eliminates the need for GradScaler in most Transformer runs.",
                "stats": {},
            },
            {
                "name": "Mixed Precision",
                "tag": "SYSTEM",
                "title": "Fast BF16 Tensor Core matmuls + precise FP32 weight updates",
                "body": [
                    "PyTorch <code>torch.autocast</code> keeps delicate reductions (softmax, RMSNorm, loss) in FP32 while blasting Linear/Conv GEMMs in 16-bit Tensor Cores—maintaining an FP32 master copy so small <code>1e-4</code> updates aren't lost to rounding noise!"
                ],
                "key": "Compute forward/backward GEMMs fast in 16-bit; preserve optimizer accumulations in FP32.",
                "stats": {},
            },
            {
                "name": "Memory audit",
                "tag": "DIAGNOSIS",
                "title": "Audit every gigabyte inside your 24 GB GPU card",
                "body": [
                    "At batch 32 x seq 4096, attention matrices and MLP intermediates consume tens of gigabytes alone—often dwarfing weights completely!"
                ],
                "key": "Activation memory scales proportionally with batch x sequence x layers.",
                "stats": {"act": "O(B*T*L*d)"},
            },
            {
                "name": "Checkpointing",
                "tag": "SYSTEM",
                "title": "Activation Checkpointing trades +33% compute for ~80% VRAM savings",
                "body": [
                    "Instead of caching every internal tensor inside all 32 Transformer blocks, save ONLY block inputs! During backward pass on Block 31, quickly re-run Block 31's forward pass on-the-fly—shrinking activation RAM from <code>O(L)</code> to <code>O(sqrt(L))</code>!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "If an engineer uses gradient accumulation across 8 micro-batches via `(loss).backward()` cleanly without dividing `loss / 8`, what breaks?",
                    "options": [
                        "Effective summed gradients inflate 8x larger than intended, multiplying effective learning rate by 8 unless normalized",
                        "VRAM doubles per micro-batch",
                        "PyTorch refuses to step without zero_grad between micro-batches",
                        "Checkpointing stops freeing activation graphs"
                    ],
                    "correct_index": 0,
                    "hint": "PyTorch sums .grad across backward calls—average over N micro-batches!",
                    "explanation": "Divide each micro-batch loss by accum_steps (loss / accum_steps).backward() so accumulated gradients equal the exact full-batch mean gradient."
                },
                "key": "Activation checkpointing unlocks long contexts cleanly on modest GPUs for only ~1 extra forward cost.",
                "stats": {"ckpt": "-75% Act RAM"},
            },
            {
                "name": "Grad Accum",
                "tag": "CODE",
                "title": "Simulate huge batches in tiny micro-chunks cleanly",
                "body": [
                    "Accumulate normalized <code>(loss / accum_steps).backward()</code> over <code>K</code> micro-batches before calling <code>optimizer.step(); zero_grad()</code>—achieving mathematical equivalence cleanly on BatchNorm-free Transformers!"
                ],
                "code": {
                    "language": "python",
                    "title": "amp_ckpt_accum.py",
                    "snippet": "accum = 4\nfor step, (xb, yb) in enumerate(loader):\n    with torch.autocast(device_type=\"cuda\", dtype=torch.bfloat16):\n        loss = loss_fn(model(xb), yb) / accum\n    loss.backward()\n    if (step + 1) % accum == 0:\n        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)\n        optimizer.step()\n        optimizer.zero_grad(set_to_none=True)"
                },
                "key": "Always scale micro-losses by 1 / accum_steps cleanly before backward().",
                "stats": {"accum": "Microbatch x4"},
            },
            {
                "name": "No GPU wait",
                "tag": "SYSTEM",
                "title": "Keep GPU fed asynchronously cleanly (pin_memory + prefetch)",
                "body": [
                    "Never profile speed when CPU tokenization or disk PNG reads stall GPU to 15% utilization—use multi-worker DataLoaders, <code>pin_memory=True</code>, and memory-mapped binary token shards."
                ],
                "key": "Watch GPU utilization first—slow training is often IO starvation, not math!",
                "stats": {},
            },
            {
                "name": "Resumable save",
                "tag": "SYSTEM",
                "title": "Save model + optimizer + scheduler + RNG state cleanly",
                "body": [
                    "Mid-run preemption wipes Adam's momentum/variance state unless saved alongside <code>state_dict</code>; snapshot full state + step index cleanly."
                ],
                "key": "Missing optimizer state causes temporary accuracy spikes on spot-instance resumes.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Fit large models cleanly onto smaller GPUs",
                "body": [
                    "BF16 AMP -> Activation Checkpointing -> Normalized Grad Accum -> Fast pre-tokenized streaming."
                ],
                "key": "Memory economics + mixed precision form the foundation for scaling to Part 3 LLMs cleanly.",
                "stats": {},
            },
        ],
    },
    "distillation-pruning-and-numerical-stability": {
        "summary": "Compress large teachers into compact student models via dark-knowledge distillation, pruning, and QAT, while safeguarding log-sum-exp and gradient stability.",
        "family": "neural",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["dist", "KL + CE"], ["temp", "Temp T"], ["prune", "Sparsity"], ["lse", "Log-Sum-Exp"]],
        "prerequisite_slugs": ["training-mechanics-mixed-precision-checkpointing", "information-theory-entropy-kl-divergence"],
        "related_slugs": ["quantization", "regularization-and-losses-dropout-label-smoothing"],
        "practical_applications": [
            "Distilling 70B frontier teachers down into fast 1.5B–8B production edge/serving models",
            "Writing numerically stable attention/softmax log-sum-exp custom ops free of NaN overflows",
        ],
        "common_mistakes": [
            "Raising softmax temperature T during Knowledge Distillation WITHOUT scaling KL gradient by T^2",
            "Computing raw log(sum(exp(x))) unshifted on logits > 89 in FP32 -> instant Inf / NaN crash",
        ],
        "learn": [
            ["Explain why tiny student networks deploy on latency/battery edge constraints", 1],
            ["Train students on teacher soft probabilities carrying class similarity structure", 2],
            ["Scale distillation temperature T (and T^2 gradient factor) cleanly", 3],
            ["Contrast unstructured zero-weight pruning vs hardware-friendly N:M structured pruning", 4],
            ["Compare PTQ post-training compression against Quantization-Aware Training (QAT)", 6],
            ["Eliminate overflow/underflow via shifted Log-Sum-Exp and epsilon clamping", 7],
        ],
        "steps": [
            {
                "name": "Edge budget",
                "tag": "PROBLEM",
                "title": "Compressing a 70B / giant ensemble model onto a phone or fast endpoint",
                "body": [
                    "Large ensembles win offline accuracy cleanly yet blow latency & RAM budgets on mobile NPUs or cheap serving APIs."
                ],
                "key": "Compression transfers accuracy smoothly from expensive teachers into compact deployment architectures.",
                "stats": {},
            },
            {
                "name": "Dark knowledge",
                "tag": "CONCEPT",
                "title": "Teacher soft probabilities carry rich inter-class structure",
                "body": [
                    "True one-hot label calls a Golden Retriever <code>[1.0 cat=0, truck=0]</code>. Teacher logits say <code>Labrador 0.15, Husky 0.04, Truck 1e-6</code>—telling the student WHICH mistakes are plausible vs absurd!"
                ],
                "key": "Soft probability distributions encode dark relational similarity missing from hard 0/1 labels.",
                "stats": {"dist": "Teacher -> Student"},
            },
            {
                "name": "Temp T",
                "tag": "MATH",
                "title": "Raise temperature T > 1 to uncover suppressed dark probabilities",
                "body": [
                    "At <code>T = 1</code>, a confident teacher outputs <code>[0.999, 0.0008, ...]</code> hiding similarities cleanly. Dividing logits by <code>T = 3..4</code> flattens curves into informative targets; multiply KL loss by <code>T^2</code> to preserve gradient scale cleanly!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does Hinton-style Knowledge Distillation divide both teacher and student logits by temperature T > 1 (e.g. T = 4)?",
                    "options": [
                        "So subtle non-target probability ratios (e.g., Golden Retriever vs Labrador vs Truck) widen cleanly above numerical floor noise",
                        "To freeze all teacher weights permanently inside the GPU",
                        "To drop 50% of student weights randomly cleanly",
                        "To make student logits equal zero"
                    ],
                    "correct_index": 0,
                    "hint": "At T=1, softmax squashes wrong classes cleanly near 0.00001; T>1 softens peaks.",
                    "explanation": "Higher temperature flattens exponentiated peaks, turning invisible 1e-5 relative rankings into rich learnable signals (and scaling KL loss by T^2 compensates gradient shrinkage)."
                },
                "key": "Blend alpha * CrossEntropy(hard) + (1-alpha)*T^2*KL(soft_teacher || soft_student).",
                "stats": {"temp": "T=2..4 (x T^2)"},
            },
            {
                "name": "Pruning",
                "tag": "CONCEPT",
                "title": "Remove redundant weights via magnitude pruning—but watch hardware!",
                "body": [
                    "Zeroing tiny weights randomly (unstructured sparsity) rarely speeds up GPUs cleanly unless density drops &gt;90%! Structured channel pruning or Ampere <code>2:4</code> sparsity unlocks genuine hardware speedups."
                ],
                "key": "Real inference speed comes cleanly from structured block/channel/2:4 pruning rather than random scalar zeros.",
                "stats": {"prune": "2:4 Structured"},
            },
            {
                "name": "Quantize",
                "tag": "SYSTEM",
                "title": "Shrink 16-bit floats down cleanly into 8-bit or 4-bit integers",
                "body": [
                    "Quantizing weights cuts model footprint & bandwidth demand 2x–4x directly (detailed deeply in `L082 Quantization`)."
                ],
                "key": "Decoding LLMs is memory-bandwidth bound—fewer bits per weight directly doubles token speed.",
                "stats": {},
            },
            {
                "name": "PTQ vs QAT",
                "tag": "SYSTEM",
                "title": "Post-Training Quantization vs Quantization-Aware Training (QAT)",
                "body": [
                    "<code>PTQ</code> calibrates scales after training cheaply; whenever aggressive INT4/binary compression drops accuracy, <code>QAT</code> simulates rounding via Straight-Through Estimators (<code>STE</code>) inside training cleanly."
                ],
                "key": "Start with cheap PTQ; use QAT only if ultra-low-bit precision loses unacceptable accuracy.",
                "stats": {},
            },
            {
                "name": "Log-Sum-Exp",
                "tag": "CODE",
                "title": "The Log-Sum-Exp trick eliminates Inf/NaN exponentials forever",
                "body": [
                    "<code>exp(90)</code> overflows FP32 cleanly (<code>Inf -> NaN</code>)! Subtracting <code>m = max(z)</code> first turns <code>log(sum(exp(z))) = m + log(sum(exp(z - m)))</code>—bounded cleanly inside <code>(-inf, 0]</code> mathematically identical!"
                ],
                "code": {
                    "language": "python",
                    "title": "stable_logsumexp.py",
                    "snippet": "import numpy as np\n\ndef stable_log_softmax(logits: np.ndarray) -> np.ndarray:\n    m = np.max(logits, axis=-1, keepdims=True)\n    shifted = logits - m\n    lse = m + np.log(np.sum(np.exp(shifted), axis=-1, keepdims=True))\n    return logits - lse"
                },
                "key": "Subtract max logit cleanly before exponentiating inside any softmax or log-sum-exp kernel.",
                "stats": {"lse": "max-shifted safe"},
            },
            {
                "name": "Grad spikes",
                "tag": "PITFALL",
                "title": "Guard divisions, logs, and square roots near zero",
                "body": [
                    "Derivative of <code>sqrt(x)</code> at <code>x = 0</code> is infinity! Clamp inside <code>sqrt(x + eps)</code>, clamp probabilities cleanly above <code>1e-7</code> inside <code>log()</code>, and apply <code>clip_grad_norm_</code>."
                ],
                "key": "Adding eps BEFORE sqrt() protects backward derivatives cleanly at zero.",
                "stats": {},
            },
            {
                "name": "NaN audit",
                "tag": "DIAGNOSIS",
                "title": "Isolating numerical NaN bugs systematically",
                "body": [
                    "Log max abs activation + max grad norm per layer cleanly, or enable <code>torch.autograd.set_detect_anomaly(True)</code> briefly on single failing steps."
                ],
                "key": "Anomalies almost always start in unshifted exp/log/sqrt/division or unscaled FP16.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Shrink models cleanly while keeping floating-point math rock-solid",
                "body": [
                    "Soft-logit distillation + structured pruning/quantization + shifted log-sum-exp + safe gradients. Next in Chapter `2.3`, master CNNs, Detection, RNNs, Attention, Transformers, VAEs, and SSL!"
                ],
                "key": "Small distilled models paired with clean numerical stability ship fast everywhere.",
                "stats": {},
            },
        ],
    },
}
