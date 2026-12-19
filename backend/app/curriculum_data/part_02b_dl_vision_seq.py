"""Lessons L037-L044: 2.3 Vision, Sequences and Representation Learning."""

LESSONS_PART_02B: dict[str, dict] = {
    "cnns-resnet": {
        "summary": "Replace parameter-exploding dense image weights with local sliding convolutions, output-shape math, residual skip highways, and depthwise-separable blocks.",
        "family": "neural",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["kern", "3x3 Kernel"], ["out", "Out Shape"], ["res", "y = x + F(x)"], ["dw", "Depthwise"]],
        "prerequisite_slugs": ["tensors", "normalization-layers"],
        "related_slugs": ["classical-computer-vision", "object-detection-and-segmentation", "the-transformer-block"],
        "practical_applications": [
            "Backbone feature extractors inside detection, medical imaging, and visual inspection",
            "On-device MobileNet / ConvNeXt vision inference using depthwise-separable convolutions",
        ],
        "common_mistakes": [
            "Flattening a high-res RGB photo directly into a Linear layer—exploding parameters and losing translation equivariance",
            "Passing residual sum x + F(x) across resolution/channel changes without a 1x1 projection shortcut",
        ],
        "learn": [
            ["Explain why dense Linear layers blow up parameter count on raw photos", 1],
            ["Compute sliding convolution output spatial dimensions using padding P and stride S", 3],
            ["Calculate 3D kernel parameter counts: k * k * C_in * C_out + C_out", 4],
            ["Widen receptive field cheaply using pooling and strided convolutions", 5],
            ["Fix deep degradation via ResNet identity skip connections x + F(x)", 7],
            ["Factorize 3x3 convolutions cleanly via MobileNet depthwise + 1x1 pointwise", 8],
        ],
        "steps": [
            {
                "name": "Dense blow-up",
                "tag": "PROBLEM",
                "title": "Why feeding a 224x224 RGB image into an MLP breaks immediately",
                "body": [
                    "One flattened <code>224x224x3 = 150,528</code> vector connected to just 1,000 hidden units burns <code>150 million parameters</code> in layer 1 alone—and shifting a cat 3 pixels right scrambles every column!"
                ],
                "key": "Images demand local spatial weight sharing and translation equivariance.",
                "stats": {},
            },
            {
                "name": "Local sharing",
                "tag": "CONCEPT",
                "title": "Look locally and reuse one tiny filter everywhere across space",
                "body": [
                    "An edge detector useful at the top-left works identically at the bottom-right. Sliding one shared <code>3x3</code> kernel drops weights from millions down to just <code>9</code> weights per channel!"
                ],
                "key": "Parameter sharing builds strong translation equivariance straight into the architecture.",
                "stats": {"kern": "3x3 shared"},
            },
            {
                "name": "Conv math",
                "tag": "MATH",
                "title": "One kernel spot: elementwise multiply + sum over the 3x3 window",
                "body": [
                    "Center the filter at <code>(r, c)</code>, multiply all 9 pixel values pointwise, and sum into one activation pixel in the output feature map."
                ],
                "key": "A filter lights up brightly wherever the patch matches its learned visual pattern.",
                "stats": {},
            },
            {
                "name": "Output shape",
                "tag": "MATH",
                "title": "Compute spatial output size: floor((H + 2P - K) / S) + 1",
                "body": [
                    "Passing <code>H=32</code> through <code>K=3, P=1, S=1</code> keeps size cleanly at <code>32</code>; changing stride to <code>S=2</code> shrinks spatial dimensions cleanly in half to <code>16</code>!"
                ],
                "key": "Use P = (K - 1) // 2 with S=1 to preserve exact spatial width cleanly.",
                "stats": {"out": "(H+2P-K)/S + 1"},
            },
            {
                "name": "3D channels",
                "tag": "MATH",
                "title": "Full 3D kernels span all input channels C_in simultaneously",
                "body": [
                    "Each output filter actually has shape <code>(C_in, K, K)</code>, summing across depth! Generating <code>C_out = 64</code> feature maps uses <code>64 * (3 * 3 * C_in)</code> weights—completely independent of image resolution H x W!"
                ],
                "key": "Conv weight counts depend purely on C_in, C_out, K—never image height/width.",
                "stats": {},
            },
            {
                "name": "Hierarchy",
                "tag": "SYSTEM",
                "title": "Shrink spatial maps via pooling/stride while expanding channels",
                "body": [
                    "Halving <code>(H, W)</code> via <code>2x2 MaxPool</code> or stride-2 conv quadruples receptive field depth cleanly: early edges -> textures -> eyes/wheels -> object classes."
                ],
                "key": "Deep pyramid stages trade high spatial resolution cleanly for rich semantic channel depth.",
                "stats": {},
            },
            {
                "name": "Degradation",
                "tag": "PROBLEM",
                "title": "Why naive 56-layer CNNs trained WORSE than 20-layer CNNs",
                "body": [
                    "Even without overfitting, stacking 56 plain layers raised *training* error higher than 20 layers—random depth scrambled identity mappings cleanly."
                ],
                "key": "Adding depth shouldn't hurt training fit if extra layers could easily represent identity.",
                "stats": {},
            },
            {
                "name": "Residual skip",
                "tag": "SYSTEM",
                "title": "ResNet fix: learn residual change F(x) added to untouched skip x",
                "body": [
                    "Instead of forcing stacked convs to reconstruct <code>y = H(x)</code> from scratch, add an identity shortcut <code>y = x + F(x)</code>!",
                    "Now zeroing unused blocks recovers identity cleanly, AND gradients flow uninterrupted straight back through <code>dL/dx = dL/dy * (1 + dF/dx)</code> across 150+ layers!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why did ResNet's simple shortcut `y = x + F(x)` allow 152-layer networks to train effortlessly where plain 56-layer CNNs stalled?",
                    "options": [
                        "Identity skip creates a direct gradient highway cleanly back to early layers AND defaults extra layers safely near identity when unneeded",
                        "Shortcuts remove all BatchNorm parameters from RAM",
                        "Skip connections force spatial dimensions to double automatically",
                        "Residual additions multiply tensors by 0.1"
                    ],
                    "correct_index": 0,
                    "hint": "Look at d(x + F(x))/dx = 1 + F'(x): that '+1' guarantees gradient reaches earlier blocks cleanly.",
                    "explanation": "Additive skips turn deep optimization toward smooth residual perturbations cleanly while preserving direct backward gradient paths."
                },
                "key": "Identity residual connections enabled modern deep backbones and Transformers alike.",
                "stats": {"res": "y = x + F(x)"},
            },
            {
                "name": "Depthwise",
                "tag": "CODE",
                "title": "MobileNet speedups: factorize spatial filtering + 1x1 mixing",
                "body": [
                    "Replace heavy coupled <code>3x3</code> conv across <code>C_in -> C_out</code> with: (1) cheap <code>3x3 depthwise conv</code> per channel independently (<code>groups=C_in</code>), followed by (2) <code>1x1 pointwise conv</code> mixing across channels—cutting FLOPs ~8–9x!"
                ],
                "code": {
                    "language": "python",
                    "title": "resnet_and_depthwise_block.py",
                    "snippet": "import torch.nn as nn\n\n# Depthwise Separable Conv (MobileNet) vs Residual Block\ndw_sep = nn.Sequential(\n    nn.Conv2d(64, 64, kernel_size=3, padding=1, groups=64, bias=False),\n    nn.BatchNorm2d(64), nn.GELU(),\n    nn.Conv2d(64, 128, kernel_size=1, bias=False),\n)"
                },
                "key": "Decoupling spatial filtering from cross-channel projection multiplies mobile vision efficiency.",
                "stats": {"dw": "~9x fewer FLOPs"},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "ResNet & ConvNet design principles",
                "body": [
                    "Sliding shared 3x3 kernels -> channel hierarchies -> <code>x + F(x)</code> identity skips -> 1x1 bottlenecks & depthwise blocks."
                ],
                "key": "Inductive biases (locality + translation equivariance + skip highways) make CNNs unbeatable at sample-efficient vision.",
                "stats": {},
            },
        ],
    },
    "classical-computer-vision": {
        "summary": "Understand image pixels, Gaussian blur, Sobel/Canny edges, Harris corners, ORB/SIFT matching, RANSAC outlier rejection, and why deep nets still keep geometric CV.",
        "family": "matrix",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["edge", "Sobel / Canny"], ["kp", "Corners"], ["ransac", "RANSAC"], ["hog", "HOG+SVM"]],
        "prerequisite_slugs": ["tensors", "vectors-and-matrices"],
        "related_slugs": ["cnns-resnet", "object-detection-and-segmentation", "math-drills-and-robotics-basics"],
        "practical_applications": [
            "Stereo triangulation, SLAM robotics odometry, and panorama stitching via RANSAC homographies",
            "Ultra-cheap CPU defect inspection and optical flow pre-filtering before neural models",
        ],
        "common_mistakes": [
            "Fitting camera transforms / homographies using raw least squares across noisy keypoint matches instead of RANSAC",
            "Computing finite-difference image edges cleanly without Gaussian denoising first (amplifying pixel sensor noise)",
        ],
        "learn": [
            ["Explain digital images cleanly as quantized 2D intensity grids", 1],
            ["Apply spatial Gaussian smoothing kernels prior to edge differentiation", 2],
            ["Detect directional brightness gradients with Sobel & Canny hysteresis edges", 3],
            ["Identify rotation-invariant keypoint corners vs flat regions or edges", 5],
            ["Reject mismatched feature correspondences cleanly using RANSAC voting", 6],
            ["Recognize where geometry + RANSAC still outshine end-to-end black boxes", 9],
        ],
        "steps": [
            {
                "name": "Pixel grid",
                "tag": "CONCEPT",
                "title": "An image is a noisy discrete 2D grid of uint8 measurements",
                "body": [
                    "Every pixel intensity spans <code>0..255</code>, mixing genuine scene structure with sensor photon shot noise."
                ],
                "key": "Classical vision relies on exact calculus and linear geometry directly over pixel arrays.",
                "stats": {},
            },
            {
                "name": "Blur filter",
                "tag": "MATH",
                "title": "Gaussian smoothing silences speckle noise before differentiation",
                "body": [
                    "Averaging neighboring pixels weighted by a 2D Gaussian bell blurs high-frequency camera grain safely before finite-difference edge checks run."
                ],
                "key": "Always smooth before computing discrete pixel derivatives.",
                "stats": {},
            },
            {
                "name": "Sobel edges",
                "tag": "MATH",
                "title": "Sobel filters highlight vertical and horizontal brightness jumps",
                "body": [
                    "Multiplying horizontally by <code>[-1, 0, +1]</code> scores gradient magnitude <code>sqrt(G_x^2 + G_y^2)</code>—revealing crisp vertical/horizontal object outlines."
                ],
                "key": "Sobel combines directional difference with perpendicular Gaussian smoothing cleanly.",
                "stats": {"edge": "G = sqrt(Gx^2+Gy^2)"},
            },
            {
                "name": "Canny",
                "tag": "SYSTEM",
                "title": "Canny refines edges cleanly with non-max thinning + hysteresis",
                "body": [
                    "Suppress non-maximum thick blurry halos down to 1-pixel sharp ridges, then link weak threshold pixels strictly if connected continuously to confident strong edges."
                ],
                "key": "Non-maximum suppression + double thresholds produce clean continuous contour maps.",
                "stats": {},
            },
            {
                "name": "Harris corners",
                "tag": "CONCEPT",
                "title": "Why corners match reliably while edges suffer aperture ambiguity",
                "body": [
                    "Sliding a tiny window along a smooth wall or straight edge looks identical along the edge direction! Only <code>corners</code> change brightness sharply in EVERY direction—enabling unambiguous tracking."
                ],
                "key": "Corners have two large eigenvalues in the local gradient structure tensor.",
                "stats": {"kp": "2D unique corners"},
            },
            {
                "name": "Descriptors",
                "tag": "SYSTEM",
                "title": "Detect -> describe invariant patches -> match across camera views",
                "body": [
                    "Algorithms like <code>SIFT</code> or binary <code>ORB</code> normalize orientation + scale around keypoints into matchable descriptor vectors invariant to mild lighting/camera motion."
                ],
                "key": "Descriptor invariants match the same 3D doorway cleanly across rotated video frames.",
                "stats": {},
            },
            {
                "name": "RANSAC",
                "tag": "CODE",
                "title": "RANSAC ignores wrong descriptor matches cleanly via consensus voting",
                "body": [
                    "Even 40% garbage outlier matches break standard least-squares alignment! <code>RANSAC</code> repeatedly picks minimum random subsets (e.g. 4 point pairs for homography), solves candidate transform, and picks whichever hypothesis earns the largest consensus <code>inliers</code> count!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does panorama stitching / camera pose estimation use RANSAC instead of ordinary least squares over all keypoint matches?",
                    "options": [
                        "Mismatched keypoint outliers skew least squares wildly, whereas RANSAC fits minimal random samples and picks the consensus transform maximizing inlier count",
                        "Least squares cannot compute 2D translations",
                        "RANSAC drops all matching pairs and uses RGB color histograms",
                        "RANSAC trains a ResNet in 1 millisecond"
                    ],
                    "correct_index": 0,
                    "hint": "Remember linear squared loss (`L005`): severe outliers tilt least-squares globally!",
                    "explanation": "Minimal sampling isolates outlier-free candidate transforms cleanly and evaluates agreement across the whole match set."
                },
                "code": {
                    "language": "python",
                    "title": "sobel_and_ransac_concept.py",
                    "snippet": "import numpy as np\n\ndef finite_diff_edges(img):\n    gx = img[:, 2:] - img[:, :-2]\n    gy = img[2:, :] - img[:-2, :]\n    return np.hypot(gx[1:-1, :], gy[:, 1:-1])"
                },
                "key": "RANSAC delivers rock-solid robust geometry estimation even with 50% outlier mismatches.",
                "stats": {"ransac": "Inlier consensus"},
            },
            {
                "name": "HOG + SVM",
                "tag": "CONCEPT",
                "title": "Before CNNs: Histograms of Oriented Gradients + Linear SVM",
                "body": [
                    "Binning local edge directions across spatial grids powered reliable pedestrian detectors before learned convolutional hierarchies took over."
                ],
                "key": "Handcrafted gradient features proved edge geometry works—CNNs just learned optimal filters end-to-end.",
                "stats": {"hog": "Pre-CNN baseline"},
            },
            {
                "name": "Optical flow",
                "tag": "CONCEPT",
                "title": "Brightness constancy, optical flow, and augmentation pipelines",
                "body": [
                    "Affine warps, homographies, and color normalization remain the literal engine generating augmented training batches inside PyTorch today!"
                ],
                "key": "Classical geometry powers data loaders, robotics SLAM, and AR alignment.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Why learned CNNs won semantics—while classical CV stays essential",
                "body": [
                    "CNNs crush ambiguous semantic categories (dog breed vs cat), whereas exact geometric math (RANSAC, epipolar lines, PnP) stays unmatched for calibrated millimeter-accurate 3D pose."
                ],
                "key": "Best perception systems fuse learned deep features cleanly with exact projective geometry.",
                "stats": {},
            },
        ],
    },
    "object-detection-and-segmentation": {
        "summary": "Localize and label multiple instances via bounding boxes, IoU, anchors/DETR, one-stage vs two-stage detectors, Non-Max Suppression, mAP, and pixel masks.",
        "family": "neural",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["box", "BBox + Score"], ["iou", "IoU Metric"], ["nms", "NMS Filter"], ["map", "mAP"]],
        "prerequisite_slugs": ["cnns-resnet"],
        "related_slugs": ["classical-computer-vision", "regularization-and-losses-dropout-label-smoothing"],
        "practical_applications": [
            "Autonomous driving pedestrian/lane localization and robotics pick-and-place",
            "Medical tumor pixel segmentation and satellite footprint counting",
        ],
        "common_mistakes": [
            "Computing IoU blindly or leaving overlapping duplicate predictions unfiltered by Non-Max Suppression (NMS)",
            "Evaluating detectors via image-level accuracy rather than AP integrated across IoU thresholds (mAP@[.5:.95])",
        ],
        "learn": [
            ["Distinguish image classification, localization, detection, semantic seg, and instance seg", 1],
            ["Compute Intersection over Union (IoU) for bounding box alignment", 2],
            ["Explain anchor boxes vs modern anchor-free & DETR query prediction", 3],
            ["Contrast two-stage Faster R-CNN vs real-time one-stage YOLO detectors", 4],
            ["Apply Non-Max Suppression (NMS) cleanly to collapse duplicate detections", 6],
            ["Evaluate full detectors with mAP and pixel masks via U-Net / Mask R-CNN / SAM", 8],
        ],
        "steps": [
            {
                "name": "Five tasks",
                "tag": "CONCEPT",
                "title": "One street photo, five distinct vision problem formulations",
                "body": [
                    "<code>Classification</code> (\"car\"), <code>Object Detection</code> (boxes around every car + pedestrian), <code>Semantic Segmentation</code> (pixel class map, cars merged), <code>Instance Segmentation</code> (pixel mask per distinct car), and <code>Panoptic</code> (stuff + instances)."
                ],
                "key": "Clarify exact box vs pixel-mask requirements before choosing an architecture.",
                "stats": {},
            },
            {
                "name": "Box coords",
                "tag": "CONCEPT",
                "title": "A detected object = 4 box coordinates + class label + confidence",
                "body": [
                    "Parameterize bounding boxes cleanly as <code>(x_min, y_min, x_max, y_max)</code> or <code>(cx, cy, w, h)</code> normalized in <code>[0, 1]</code>."
                ],
                "key": "Detection couples continuous regression (coordinates) with multi-class classification jointly.",
                "stats": {"box": "(cx, cy, w, h, p)"},
            },
            {
                "name": "IoU",
                "tag": "MATH",
                "title": "Intersection over Union (IoU) grades predicted vs true boxes",
                "body": [
                    "Divide overlapping area by combined union area: <code>IoU = Area(Pred ∩ GT) / Area(Pred ∪ GT)</code>. Scale-invariant in <code>[0, 1]</code>—<code>IoU &gt;= 0.5</code> counts broadly aligned; <code>0.75+</code> counts tight!"
                ],
                "key": "Modern training optimizes Smooth GIoU / CIoU directly rather than fragile raw coordinate L2.",
                "stats": {"iou": "Area(∩) / Area(∪)"},
            },
            {
                "name": "Anchors / Query",
                "tag": "CONCEPT",
                "title": "From multiscale anchor priors to anchor-free / DETR queries",
                "body": [
                    "Instead of guessing unconstrained pixel coordinates across <code>0..1920</code>, detectors tile reference priors (<code>anchors</code>) or directly predict center offsets at every pyramid grid cell—while <code>DETR</code> matches learned object queries cleanly via Hungarian bipartite assignment!"
                ],
                "key": "Pyramid features (FPN) pair high-res shallow maps for tiny far cars with deep coarse maps for close buses.",
                "stats": {},
            },
            {
                "name": "1-stage vs 2-stage",
                "tag": "SYSTEM",
                "title": "Two-stage (Faster R-CNN) vs Real-Time One-stage (YOLO / RT-DETR)",
                "body": [
                    "Two-stage detectors propose Candidate ROIs first then refine class/box features; one-stage detectors score dense pyramid grids in one crisp pass at <code>60–200 FPS</code>."
                ],
                "key": "Choose one-stage / RT-DETR for real-time edge cameras; specialized two-stage/SAM heads for dense tiny crops.",
                "stats": {},
            },
            {
                "name": "Background flood",
                "tag": "PITFALL",
                "title": "99% of dense grid cells are easy empty background—use Focal Loss",
                "body": [
                    "A dense 80x80 grid holds thousands of empty sky tiles drowning 5 true cars! <code>Focal Loss</code> downweights confident negatives cleanly so gradients stay focused on real objects."
                ],
                "key": "Hard-negative mining or Focal Loss solves foreground/background collapse cleanly.",
                "stats": {},
            },
            {
                "name": "NMS",
                "tag": "CODE",
                "title": "Non-Max Suppression deletes duplicate overlapping boxes cleanly",
                "body": [
                    "Dense detectors predict 4 overlapping boxes around the same person! Sort predictions by confidence, pick top box, delete lower-scoring duplicates of the same class with <code>IoU &gt; 0.5</code>, repeat! (<code>DETR</code> skips NMS via 1-to-1 Hungarian matching!)"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does standard YOLO / Faster R-CNN require Non-Max Suppression (NMS) during post-processing?",
                    "options": [
                        "Adjacent spatial grid cells/anchors independently predict multiple highly overlapping boxes for the exact same physical object",
                        "NMS converts segmentation masks into bounding boxes",
                        "NMS calibrates class probabilities via Bayes' rule",
                        "NMS shrinks backbone image resolution in half"
                    ],
                    "correct_index": 0,
                    "hint": "Three neighboring grid cells inside a dog all think they see that same dog!",
                    "explanation": "NMS keeps the highest-confidence box and suppresses overlapping redundant neighbors above the IoU threshold."
                },
                "code": {
                    "language": "python",
                    "title": "bbox_iou_compute.py",
                    "snippet": "def box_iou(a, b):\n    # Boxes as [x1, y1, x2, y2]\n    ix1, iy1 = max(a[0], b[0]), max(a[1], b[1])\n    ix2, iy2 = min(a[2], b[2]), min(a[3], b[3])\n    inter = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)\n    union = (a[2]-a[0])*(a[3]-a[1]) + (b[2]-b[0])*(b[3]-b[1]) - inter\n    return inter / max(union, 1e-9)"
                },
                "key": "Keep NMS per-class cleanly so overlapping distinct classes (person sitting on motorcycle) don't wipe each other out!",
                "stats": {"nms": "IoU > 0.5 suppress"},
            },
            {
                "name": "mAP",
                "tag": "MATH",
                "title": "Evaluate full detection quality with mAP@[0.5:0.95]",
                "body": [
                    "At a chosen IoU match threshold (e.g. 0.5), sweep confidence to measure Average Precision (area under Precision-Recall curve) per class, then average cleanly across all classes and strict IoU thresholds <code>0.50..0.95</code>."
                ],
                "key": "mAP balances classification precision, recall, and tight bounding localization simultaneously.",
                "stats": {"map": "mAP@[.5:.95]"},
            },
            {
                "name": "Segmentation",
                "tag": "SYSTEM",
                "title": "Pixel-level segmentation via U-Net skips, Mask R-CNN, and SAM",
                "body": [
                    "<code>U-Net</code> encoder-decoder pairs low-res semantic bottleneck with fine high-res skip connections for crisp contours; promptable foundation models like <code>SAM</code> segment unseen objects from a single click/box!"
                ],
                "key": "Encoder-decoder skip connections preserve sharp pixel boundary resolution.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Detection & segmentation architecture checklist",
                "body": [
                    "FPN multiscale features -> Focal + GIoU loss -> NMS (or Hungarian matching) -> mAP eval -> U-Net/SAM pixel masks."
                ],
                "key": "Match detector family to edge FPS limits, small-object density, and pixel vs box granularity.",
                "stats": {},
            },
        ],
    },
    "rnns-lstms-and-grus": {
        "summary": "Trace sequential hidden-state recurrence, BPTT vanishing/exploding gradients, LSTM additive cell-state highways, GRUs, and why parallel Attention displaced RNNs.",
        "family": "neural",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["step", "h_t Recurrence"], ["bptt", "BPTT Risk"], ["lstm", "Cell Highway"], ["vs", "Sequential"]],
        "prerequisite_slugs": ["neurons-activations-and-backprop"],
        "related_slugs": ["attention", "time-series-and-survival-analysis", "state-space-models-mamba"],
        "practical_applications": [
            "Lightweight streaming audio/telemetry anomaly detectors on ultra-tiny microcontrollers",
            "Understanding sequential recurrence foundations motivating modern Mamba / linear attention SSMs",
        ],
        "common_mistakes": [
            "Running unclipped BPTT over 1,000+ steps without gradient norm clipping -> instant NaN explosion",
            "Assuming standard seq2seq fixed-vector bottlenecks hold 50-sentence prompts cleanly without Attention",
        ],
        "learn": [
            ["Explain why fixed-window MLPs break on variable-length ordered text", 1],
            ["Trace an RNN cell reusing weights across timesteps h_t = tanh(W_h h_{t-1} + W_x x_t)", 2],
            ["Derive why Backprop Through Time multiplies Jacobians T times -> vanish/explode", 3],
            ["Unpack LSTM input, forget, and output gates + additive cell memory c_t", 4],
            ["Compare lighter 2-gate GRUs against 3-gate LSTMs cleanly", 6],
            ["Contrast O(1) per-token streaming state against Transformer parallel training", 9],
        ],
        "steps": [
            {
                "name": "Sequences",
                "tag": "PROBLEM",
                "title": "Why fixed MLPs stumble on variable-length ordered sentences",
                "body": [
                    "Sentences vary from 3 tokens to 30,000 tokens, and reversing <code>\"dog bit man\"</code> completely changes meaning cleanly."
                ],
                "key": "Sequence architectures must share temporal parameters across arbitrary position offsets cleanly.",
                "stats": {},
            },
            {
                "name": "Recurrence",
                "tag": "CONCEPT",
                "title": "An RNN reuses one transition cell step-by-step maintaining memory h_t",
                "body": [
                    "At step <code>t</code>, fold new input <code>x_t</code> into carried hidden vector <code>h_{t-1}</code> using shared weights across all positions: <code>h_t = tanh(W_h h_{t-1} + W_x x_t + b)</code>."
                ],
                "key": "Weight tying across time lets one tiny parameter block scan arbitrarily long sequences.",
                "stats": {"step": "h_t = f(h_{t-1}, x_t)"},
            },
            {
                "name": "Hand trace",
                "tag": "MATH",
                "title": "Trace scalar state progression across three timesteps cleanly",
                "body": [
                    "Start <code>h_0 = 0</code> -> step 1 feeds word 1 into <code>h_1</code> -> step 2 feeds word 2 + <code>h_1</code> -> step 3 holds compressed summary of all three tokens inside fixed-size vector <code>h_3</code>."
                ],
                "key": "All prior history compresses cleanly into fixed-width state h_t regardless of prompt length.",
                "stats": {},
            },
            {
                "name": "BPTT risk",
                "tag": "PITFALL",
                "title": "Backprop Through Time multiplies W_h across T steps -> vanish or explode!",
                "body": [
                    "Computing gradient from step 100 back to step 1 multiplies <code>W_h^100</code> repeatedly: eigenvalues &lt; 1 shrink exponentially to zero (<code>vanishing memory</code>), while &gt; 1 detonate to <code>NaN</code>!"
                ],
                "key": "Multiplicative hidden matrix powers kill long-range dependencies cleanly past ~20–50 steps.",
                "stats": {"bptt": "W_h^T decay"},
            },
            {
                "name": "LSTM gates",
                "tag": "SYSTEM",
                "title": "LSTM builds an additive cell-state highway controlled by sigmoid gates",
                "body": [
                    "Separate hidden state <code>h_t</code> from long-term cell conveyor <code>c_t</code>. Learned sigmoid gates [0..1] dictate what old memory to keep (<code>forget gate f_t</code>), what new info to add (<code>input gate i_t</code>), and what to expose (<code>output gate o_t</code>): <code>c_t = f_t * c_{t-1} + i_t * g_t</code>!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "How does an LSTM preserve gradients across 100+ timesteps markedly better than a vanilla tanh RNN?",
                    "options": [
                        "Its additive cell-state update `c_t = f_t * c_{t-1} + i_t * g_t` routes gradients along an untouched conveyor whenever forget gate f_t ≈ 1, instead of repeated squashed matmuls",
                        "LSTM removes all sequence dependencies via global averaging",
                        "LSTM replaces weights every step automatically",
                        "LSTM forces forget gate f_t = 0 on every token"
                    ],
                    "correct_index": 0,
                    "hint": "Notice addition in c_t vs repeated matrix multiplication W_h * tanh(...) in plain RNNs—just like ResNet skips across time!",
                    "explanation": "Additive Constant Error Carousel gated cleanly near f_t ≈ 1 passes gradient signals backward without exponential W_h shrinkage."
                },
                "key": "Cell-state addition acts like a learned ResNet skip connection stretched across time.",
                "stats": {"lstm": "Forget+In+Out"},
            },
            {
                "name": "Why highway works",
                "tag": "MATH",
                "title": "Why initialization bias on forget gate f_t = +1 unlocks early long recall",
                "body": [
                    "When <code>f_t ≈ 1</code>, <code>dc_t / dc_{t-1} ≈ f_t ≈ 1</code>—protecting gradient propagation smoothly over dozens of intermediate words cleanly."
                ],
                "key": "Additive memory protects long gradients; multiplicative non-linearities decay them.",
                "stats": {},
            },
            {
                "name": "GRU",
                "tag": "VARIANT",
                "title": "GRU streamlines LSTM cleanly down to Update and Reset gates",
                "body": [
                    "Gated Recurrent Unit merges cell & hidden states using 2 gates (<code>update z_t</code> coupling retain/add cleanly as <code>(1-z)*h + z*h_cand</code>), trimming ~25% parameter & compute overhead with comparable accuracy."
                ],
                "code": {
                    "language": "python",
                    "title": "pytorch_lstm_clip.py",
                    "snippet": "import torch, torch.nn as nn\n\nlstm = nn.LSTM(input_size=128, hidden_size=256, num_layers=2, batch_first=True)\n# Always clip exploding BPTT gradients during sequential training:\n# torch.nn.utils.clip_grad_norm_(lstm.parameters(), max_norm=1.0)"
                },
                "key": "Prefer GRU when edge RAM is tight; LSTM slightly wins on complex counting/stack tasks.",
                "stats": {},
            },
            {
                "name": "Bottleneck",
                "tag": "PROBLEM",
                "title": "Encoder-decoder seq2seq crashes when stuffing whole books into one vector",
                "body": [
                    "Forcing a 100-word French paragraph through ONE fixed 512-float final bottleneck vector <code>h_T</code> loses early details cleanly—motivating direct cross-attention back over all encoder states!"
                ],
                "key": "Fixed-width summary vectors bottleneck long variable-length translation fidelity.",
                "stats": {},
            },
            {
                "name": "Teacher force",
                "tag": "SYSTEM",
                "title": "Stabilize autoregressive training via Teacher Forcing + Grad Clip",
                "body": [
                    "Feeding ground-truth previous tokens during training (<code>Teacher Forcing</code>) avoids early noisy generation spiraling off-track—paired strictly with gradient norm clipping."
                ],
                "key": "Clip exploding norms cleanly and handle train/inference exposure gap carefully.",
                "stats": {},
            },
            {
                "name": "Parallel wall",
                "tag": "RECAP",
                "title": "Why Transformers displaced RNNs—and why linear SSMs came back!",
                "body": [
                    "Because <code>h_t</code> waits strictly for <code>h_{t-1}</code>, GPUs cannot parallelize 4,096 training tokens simultaneously! Attention (`L041`) unlocks O(1) depth parallelism across sequences—while modern Mamba SSMs restore O(1) inference memory with parallel scan training!"
                ],
                "key": "Sequential data-dependency bottlenecks GPU training throughput; parallel Attention fixes training concurrency.",
                "stats": {"vs": "Serial O(T) wait"},
            },
        ],
    },
    "attention": {
        "summary": "Derive Query-Key-Value scaled dot-product attention, sqrt(d_k) variance normalization, causal masking, multi-head projections, O(T^2) cost, and positions.",
        "family": "attention",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["qkv", "Q, K, V"], ["scale", "1 / sqrt(d_k)"], ["heads", "Multi-Head"], ["cost", "Complexity"]],
        "prerequisite_slugs": ["rnns-lstms-and-grus", "vectors-and-matrices"],
        "related_slugs": ["the-transformer-block", "efficient-attention-flash-gqa", "positions-and-long-context-rope"],
        "practical_applications": [
            "Core sequence mixing engine inside GPT, Claude, Gemini, Vision Transformers, and Whisper",
            "Cross-modal conditioning linking text prompts directly onto image/audio spatial patches",
        ],
        "common_mistakes": [
            "Omitting 1 / sqrt(d_k) scaling so large d_k dot products saturate softmax into near-zero gradients",
            "Applying causal mask AFTER softmax instead of adding -infinity to logits BEFORE softmax",
        ],
        "learn": [
            ["Explain how Attention solves RNN fixed-vector memory bottlenecks cleanly", 1],
            ["Interpret Query, Key, and Value projections as soft differentiable retrieval", 2],
            ["Compute softmax(Q K^T / sqrt(d_k)) V cleanly across tokens", 4],
            ["Prove mathematically why dividing by sqrt(d_k) stabilizes softmax variance to 1", 5],
            ["Contrast self-attention, encoder-decoder cross-attention, and causal masking", 6],
            ["Account for multi-head projections and quadratic O(T^2) prefill scaling", 8],
        ],
        "steps": [
            {
                "name": "Bottleneck",
                "tag": "PROBLEM",
                "title": "Stop cramming an entire document into one lonely fixed vector",
                "body": [
                    "Instead of squeezing 500 words into one vector <code>h_T</code>, keep ALL 500 hidden vectors cleanly on hand and let each output query dynamically look up whichever past words matter right now!"
                ],
                "key": "Attention establishes direct O(1)-hop shortcuts between ANY two tokens regardless of distance.",
                "stats": {},
            },
            {
                "name": "Look back",
                "tag": "CONCEPT",
                "title": "Weighted soft retrieval beats rigid fixed indices",
                "body": [
                    "Reading pronoun <code>\"it\"</code> in <code>\"The trophy didn't fit in the suitcase because it was too big\"</code> dynamically retrieves 90% weight from <code>\"trophy\"</code> cleanly!"
                ],
                "key": "Attention weights adapt dynamically per context rather than staying hardcoded like fixed CNN filters.",
                "stats": {},
            },
            {
                "name": "Q, K, V",
                "tag": "CONCEPT",
                "title": "Every token emits Query (seeks), Key (advertises), Value (payload)",
                "body": [
                    "Three learned linear projections split each embedding <code>x</code>: <code>Q = x W_Q</code> (what I look for), <code>K = x W_K</code> (what tag I carry), and <code>V = x W_V</code> (what meaning I contribute if matched)."
                ],
                "key": "Separating Query/Key matching from Value payload breaks symmetric confusion cleanly.",
                "stats": {"qkv": "W_Q, W_K, W_V"},
            },
            {
                "name": "Scores",
                "tag": "MATH",
                "title": "Pairwise affinity scores via fast batched Q @ K^T",
                "body": [
                    "Multiplying <code>Q (T, d_k) @ K^T (d_k, T)</code> yields the <code>(T, T)</code> compatibility grid between every pair of tokens simultaneously in one parallel GEMM!"
                ],
                "key": "One matrix multiply computes all pairwise token comparisons in parallel—zero recurrent loop.",
                "stats": {},
            },
            {
                "name": "Softmax blend",
                "tag": "MATH",
                "title": "Normalize rows with softmax and blend Values V",
                "body": [
                    "Converting each query row with <code>softmax</code> produces weights summing to <code>1.0</code>, then multiplying by <code>V</code> outputs a crisp context-aware mixture per position."
                ],
                "key": "Each output token blends relevant retrieved Values cleanly proportional to normalized similarity.",
                "stats": {},
            },
            {
                "name": "Why / sqrt(d_k)?",
                "tag": "MATH",
                "title": "Prove why dividing by sqrt(d_k) keeps softmax gradients healthy",
                "body": [
                    "If <code>q</code> and <code>k</code> entries have mean 0 and variance 1, their dot sum over <code>d_k</code> terms adds variance cleanly up to <code>d_k</code> (std dev <code>sqrt(d_k)</code>)! At <code>d_k=128</code>, unscaled logits swing +/-30—slamming softmax into saturated 0/1 spikes with zero gradient!",
                    "Dividing by <code>sqrt(d_k)</code> restores exact unit variance <code>1.0</code>!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does Scaled Dot-Product Attention divide Q @ K^T logits by sqrt(d_k) BEFORE applying softmax?",
                    "options": [
                        "Dot products sum d_k terms so variance grows linearly as d_k; dividing by sqrt(d_k) restores unit variance so softmax avoids dead gradient saturation",
                        "To shrink sequence length T smoothly by sqrt(d_k)",
                        "Because GPUs only divide by square roots cleanly",
                        "To ensure future tokens turn exact negative"
                    ],
                    "correct_index": 0,
                    "hint": "Recall Var(sum_{i=1}^{d_k} q_i k_i) = d_k when entries are independent standard normals!",
                    "explanation": "Scaling by 1 / sqrt(d_k) normalizes pre-softmax dot-product variance back to 1.0 cleanly, preserving healthy gradient flow."
                },
                "key": "Variance invariance: divide dot products by sqrt(d_k) before softmax (always mask -inf BEFORE softmax too!).",
                "stats": {"scale": "Unit var = 1"},
            },
            {
                "name": "3 flavors",
                "tag": "SYSTEM",
                "title": "Self-Attention vs Causal Masked vs Cross-Attention",
                "body": [
                    "<code>Bidirectional Self</code> (BERT/ViT): all tokens see all tokens. <code>Causal Self</code> (GPT/Llama): lower-triangle mask adds <code>-inf</code> to future keys before softmax so token <code>t</code> sees strictly <code>&lt;= t</code>. <code>Cross-Attention</code>: decoder Q queries encoder K/V."
                ],
                "key": "Never zero future probs after softmax without renormalizing—always mask with -inf pre-softmax!",
                "stats": {},
            },
            {
                "name": "Multi-Head",
                "tag": "CODE",
                "title": "Multi-Head splits d_model so heads track distinct relations simultaneously",
                "body": [
                    "Rather than 1 giant 512-dim head blurring syntax & meaning together, split into <code>8</code> independent <code>64-dim</code> heads cleanly in parallel (same total FLOPs!), concatenate outputs, and mix via <code>W_O</code>."
                ],
                "code": {
                    "language": "python",
                    "title": "scaled_causal_attention.py",
                    "snippet": "import torch, torch.nn.functional as F, math\n\ndef causal_attn(Q, K, V):\n    # Q, K, V shape: (B, H, T, d_k)\n    scores = (Q @ K.transpose(-2, -1)) / math.sqrt(Q.size(-1))\n    T = Q.size(-2)\n    mask = torch.triu(torch.ones(T, T, device=Q.device, dtype=torch.bool), diagonal=1)\n    scores = scores.masked_fill(mask, float(\"-inf\"))\n    return F.softmax(scores, dim=-1) @ V"
                },
                "key": "Head 1 can attend strictly to adjacent verbs while Head 4 links long-range quoted entities!",
                "stats": {"heads": "H parallel heads"},
            },
            {
                "name": "Quadratic O(T^2)",
                "tag": "PITFALL",
                "title": "The quadratic O(T^2) attention matrix memory/compute bill",
                "body": [
                    "Doubling context length <code>T</code> quadruples the <code>(T, T)</code> score grid! At 100k tokens, naive attention tries to allocate 40 GB per layer—motivating FlashAttention IO-tiling and KV sharing (`L051`)."
                ],
                "key": "Parallel O(T^2) compute replaces O(T) serial loops cleanly up to moderate T, then demands IO tiling.",
                "stats": {"cost": "O(T^2) matrix"},
            },
            {
                "name": "Positions + Recap",
                "tag": "RECAP",
                "title": "Attention is permutation-equivariant without positional signals",
                "body": [
                    "Scrambling token order without positional encodings produces identical set scores! Adding absolute sinusoids or rotary <code>RoPE</code> encodes exact ordering cleanly. Assemble the full block next in `L042`!"
                ],
                "key": "Attention needs positional encoding because QK^T treats inputs as an unordered bag of vectors.",
                "stats": {},
            },
        ],
    },
    "the-transformer-block": {
        "summary": "Unite multi-head attention, SwiGLU feed-forward MLPs, residual skip stream, Pre-LN RMSNorm, parameter accounting, and Encoder vs Decoder families.",
        "family": "attention",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["arch", "Pre-LN Block"], ["mlp", "FFN 4x / SwiGLU"], ["fam", "GPT / BERT / T5"], ["params", "Param Budget"]],
        "prerequisite_slugs": ["attention", "normalization-layers"],
        "related_slugs": ["build-a-gpt", "efficient-attention-flash-gqa", "cnns-resnet"],
        "practical_applications": [
            "Core repeating architectural unit of virtually all modern LLMs, ViTs, and multimodal backbones",
            "Computing exact per-block parameter & activation budgets cleanly before provisioning GPU clusters",
        ],
        "common_mistakes": [
            "Assuming Attention holds most Transformer weights—actually the 2-layer FFN / SwiGLU MLP holds ~2/3 of parameters!",
            "Applying LayerNorm on the skip highway (Post-LN) rather than before sublayers (Pre-LN) cleanly",
        ],
        "learn": [
            ["Trace data flow end-to-end inside a complete N-block Transformer", 1],
            ["Connect embedding + positional sum -> N repeated blocks cleanly", 2],
            ["Separate communication (Attention skip) from computation (FFN skip)", 3],
            ["Explain Pre-LN stability along the untouched residual stream highway", 4],
            ["Distinguish Encoder-only (BERT), Decoder-only (GPT/Llama), and Enc-Dec (T5)", 7],
            ["Count parameters cleanly: 4*d^2 (Attention) + 8*d^2 (FFN) ≈ 12*d^2 per layer", 8],
        ],
        "steps": [
            {
                "name": "Architecture",
                "tag": "SYSTEM",
                "title": "The complete Transformer architecture on one page",
                "body": [
                    "Token IDs -> Vector Embeddings (+ position) -> <code>N</code> identical Transformer Blocks reading/writing a central <code>residual stream</code> -> Final Norm -> Linear Vocab Head."
                ],
                "key": "Every layer reads cleanly from the shared d_model highway and adds small updates back into it.",
                "stats": {"arch": "Resid Stream"},
            },
            {
                "name": "Embeddings",
                "tag": "CONCEPT",
                "title": "Convert discrete tokens cleanly into d_model-dimensional vectors",
                "body": [
                    "Embedding lookup grabs rows of shape <code>(B, T, d_model)</code> cleanly. Often the input embedding shares transposed weights directly with the output vocab head (weight tying) cleanly."
                ],
                "key": "Weight tying saves hundreds of millions of vocabulary parameters cleanly on smaller LLMs.",
                "stats": {},
            },
            {
                "name": "Attn + skip",
                "tag": "SYSTEM",
                "title": "Sublayer 1: Multi-Head Attention + additive residual shortcut",
                "body": [
                    "<code>h = x + Attn(Norm(x))</code> allows tokens to move context across sequence positions cleanly without disrupting identity gradients."
                ],
                "key": "Attention handles cross-token communication.",
                "stats": {},
            },
            {
                "name": "MLP / SwiGLU",
                "tag": "MATH",
                "title": "Sublayer 2: Token-wise FFN expands 4x (or 8/3x SwiGLU) + skip",
                "body": [
                    "Each token independently projects <code>d_model -> 4 * d_model -> d_model</code> (or modern 3-matrix gated <code>SwiGLU</code>). Inside this wide expansion sits much of an LLM's associative factual knowledge!"
                ],
                "key": "Attention routes context between words; MLPs compute nonlinear transformations per token.",
                "stats": {"mlp": "2/3 of weights"},
            },
            {
                "name": "Pre-Norm",
                "tag": "SYSTEM",
                "title": "Pre-Norm RMSNorm preserves an identity spine across 100+ layers",
                "body": [
                    "Applying normalization directly onto sublayer branches (not wrapping skips) keeps a completely linear unobstructed backward pathway directly from loss to embeddings."
                ],
                "key": "Pre-LN eliminated delicate multi-week warmup tuning crashes in modern GPTs.",
                "stats": {},
            },
            {
                "name": "Residual stream",
                "tag": "CONCEPT",
                "title": "Think of N stacked blocks as layers communicating over a shared bus",
                "body": [
                    "Block 1 writes basic part-of-speech subspaces into the stream -> Block 15 reads them and resolves entities -> Block 30 writes final next-word syntax refinements."
                ],
                "key": "Thinking of the residual highway as shared bandwidth clarifies mechanistic interpretability.",
                "stats": {},
            },
            {
                "name": "LM Head",
                "tag": "MATH",
                "title": "Project final stream vector to vocabulary logits via Linear(d, V)",
                "body": [
                    "Final Norm -> Linear projection scores every token across vocabulary <code>V</code> simultaneously."
                ],
                "code": {
                    "language": "python",
                    "title": "pre_ln_transformer_block.py",
                    "snippet": "import torch.nn as nn\n\nclass TransformerBlock(nn.Module):\n    def __init__(self, d_model: int, n_heads: int):\n        super().__init__()\n        self.ln1 = nn.RMSNorm(d_model)\n        self.attn = nn.MultiheadAttention(d_model, n_heads, batch_first=True)\n        self.ln2 = nn.RMSNorm(d_model)\n        self.ffn = nn.Sequential(nn.Linear(d_model, 4*d_model), nn.GELU(), nn.Linear(4*d_model, d_model))\n    def forward(self, x, attn_mask=None):\n        nx = self.ln1(x)\n        x = x + self.attn(nx, nx, nx, attn_mask=attn_mask, need_weights=False)[0]\n        return x + self.ffn(self.ln2(x))"
                },
                "key": "Clean modular pre-norm blocks scale consistently from 12 layers to 100+.",
                "stats": {},
            },
            {
                "name": "BERT/GPT/T5",
                "tag": "CONCEPT",
                "title": "Encoder-only (BERT), Decoder-only (GPT), Encoder-Decoder (T5)",
                "body": [
                    "<code>BERT</code> (bidirectional self-attn): embeddings & classification. <code>GPT / Llama</code> (causal mask): universal autoregressive generation & reasoning (dominant today). <code>T5</code>: bidirectional encoder + causal cross-attn decoder."
                ],
                "key": "Decoder-only transformers handle in-context learning, coding, and reasoning smoothly under one unified objective.",
                "stats": {"fam": "Decoder-only wins"},
            },
            {
                "name": "12*d^2 params",
                "tag": "MATH",
                "title": "Where parameters actually live: ~12 * d^2 weights per block",
                "body": [
                    "Attention Q, K, V, O = <code>4 * d^2</code>. Classic 4x FFN up+down = <code>8 * d^2</code> (total <code>12 * L * d^2</code> non-embedding weights!). Notice two-thirds sit inside the FFN MLP!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Inside a standard Transformer block (Attention with Q/K/V/O projections + 4x hidden FFN), roughly what fraction of the block's parameters sit in the FFN vs Attention?",
                    "options": [
                        "About 2/3 in the FFN (8*d^2) vs 1/3 in Attention (4*d^2)",
                        "95% in Attention and 5% in LayerNorm",
                        "50% in Dropout and 50% in RoPE",
                        "Zero parameters exist in the FFN"
                    ],
                    "correct_index": 0,
                    "hint": "Count matrices: Q,K,V,O = 4 matrices of (d x d). FFN = W_up (d x 4d) + W_down (4d x d) = 8*(d x d)!",
                    "explanation": "FFN accounts for ~8*d^2 out of ~12*d^2 parameters per block—explaining why sparse Mixture-of-Experts (MoE) targets replacing the dense FFN!"
                },
                "key": "That 2/3 FFN dominance motivates SwiGLU tuning and Mixture-of-Experts scaling directly!",
                "stats": {"params": "12 * L * d^2"},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Master the Transformer Block inside-out",
                "body": [
                    "Pre-LN RMSNorm -> Causal Multi-Head Attention + skip -> 4x/SwiGLU FFN + skip -> 12*L*d^2 scaling."
                ],
                "interview": "Memorizing 12*L*d^2 lets you verify any LLM parameter count effortlessly on a whiteboard!",
                "stats": {},
            },
        ],
    },
    "autoencoders-vaes-gans-and-contrastive-learning": {
        "summary": "Compare reconstruction Autoencoders, smooth probabilistic VAEs (ELBO + reparameterization), adversarial GANs, iterative Diffusion, and batch Contrastive InfoNCE.",
        "family": "neural",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["ae", "Autoencoder"], ["vae", "VAE ELBO"], ["gan", "Minimax GAN"], ["nce", "InfoNCE"]],
        "prerequisite_slugs": ["cnns-resnet", "information-theory-entropy-kl-divergence"],
        "related_slugs": ["learning-with-fewer-labels", "diffusion-ddpm-to-flow-matching", "embedding-models-retrieval-and-rag"],
        "practical_applications": [
            "Latent VAE compression powering Stable Diffusion / video generation inside compact spaces",
            "CLIP / SigLIP contrastive vision-language embeddings powering semantic search and VLMs",
        ],
        "common_mistakes": [
            "Trying to backprop directly through raw random sampling z ~ N(mu, sigma) in a VAE instead of using the reparameterization trick",
            "Evaluating generative quality only by pixel MSE—blurry averages score low MSE while crisp realistic textures use perceptual/adversarial losses",
        ],
        "learn": [
            ["Explain encoder-bottleneck-decoder Autoencoders and denoising reconstruction", 1],
            ["Prove why deterministic Autoencoders fail as clean generative samplers", 2],
            ["Derive the VAE ELBO objective balancing reconstruction against KL(q(z|x) || N(0,I))", 3],
            ["Apply the VAE reparameterization trick cleanly for gradient flow", 4],
            ["Contrast adversarial Generator/Discriminator training and mode collapse in GANs", 5],
            ["Train joint dual-encoder representations using batch InfoNCE contrastive loss", 8],
        ],
        "steps": [
            {
                "name": "Bottleneck",
                "tag": "CONCEPT",
                "title": "Autoencoders squeeze high-dim inputs through a narrow latent code",
                "body": [
                    "An encoder compresses a 784-pixel digit down to e.g. 16 bottleneck floats <code>z</code>; a decoder reconstructs the image from <code>z</code> alone—discovering non-linear manifolds without labels."
                ],
                "key": "Plain linear bottlenecks collapse back to PCA; deep encoders learn rich non-linear compression.",
                "stats": {"ae": "Enc -> z -> Dec"},
            },
            {
                "name": "Denoising",
                "tag": "SYSTEM",
                "title": "Corrupt inputs and train a Denoising Autoencoder to recover clean signals",
                "body": [
                    "Mask patches or inject Gaussian grain -> force reconstruction of the original clean target—preventing trivial identity copying cleanly even on wide latents!"
                ],
                "key": "Masked Autoencoders (MAE / BERT MLM) scale self-supervised representation learning cleanly.",
                "stats": {},
            },
            {
                "name": "Sampling gap",
                "tag": "PROBLEM",
                "title": "Why sampling random z from a deterministic Autoencoder draws nonsense",
                "body": [
                    "Deterministic autoencoders pack points into spiky disjoint islands separated by giant empty holes—picking random <code>z</code> hits garbage unexplored voids!"
                ],
                "key": "Generating fresh realistic outputs requires forcing the latent space to be smooth, dense, and structured.",
                "stats": {},
            },
            {
                "name": "VAE ELBO",
                "tag": "MATH",
                "title": "VAE loss: Reconstruct pixels + pull latent codes near N(0, I)",
                "body": [
                    "Variational Autoencoders predict distribution parameters <code>(mu, sigma)</code> per image rather than a single dot, maximizing ELBO: <code>-Reconstruction_Loss + beta * KL(N(mu, sigma^2) || N(0, I))</code>—packing latents tightly so ANY draw from N(0,I) decodes cleanly!"
                ],
                "key": "KL packs clouds smoothly around the origin; pixel L2 encourages soft slightly blurry averages.",
                "stats": {"vae": "Recon + KL"},
            },
            {
                "name": "Reparameterize",
                "tag": "MATH",
                "title": "Move sampling outside gradients via z = mu + sigma * eps",
                "body": [
                    "Backprop cannot differentiate through random coin flips! Draw parameter-free noise <code>eps ~ N(0, 1)</code> externally and compute deterministic differentiable function <code>z = mu + sigma * eps</code> so gradients flow smoothly into <code>mu</code> and <code>sigma</code>!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "Why does a VAE compute `z = mu + sigma * eps` (with external `eps ~ N(0,I)`) instead of sampling directly from `N(mu, sigma)`?",
                    "options": [
                        "Random sampling has no derivative wrt (mu, sigma); shifting randomness into external noise makes z cleanly differentiable wrt both parameters",
                        "It skips the decoder completely during training",
                        "It forces KL divergence permanently above 100",
                        "It eliminates the need for activations"
                    ],
                    "correct_index": 0,
                    "hint": "Look at d(mu + sigma * eps)/dmu = 1 and d(...)/dsigma = eps cleanly!",
                    "explanation": "The reparameterization trick decouples stochasticity cleanly from differentiable computation paths."
                },
                "key": "Reparameterization unlocks standard SGD backprop on stochastic latent bottlenecks cleanly.",
                "stats": {},
            },
            {
                "name": "GAN arms race",
                "tag": "CONCEPT",
                "title": "GANs pit Generator vs Discriminator in an adversarial minimax game",
                "body": [
                    "Generator maps noise to crisp realistic fakes; Discriminator spots real vs fake. Sharp textures emerge natively without blurry MSE—yet fragile minimax balance risks <code>mode collapse</code> (always generating 1 same face cleanly)."
                ],
                "key": "GANs trade blurry pixel safety for crisp adversarial realism—at the price of finicky training stability.",
                "stats": {"gan": "Minimax G vs D"},
            },
            {
                "name": "Diffusion teaser",
                "tag": "CONCEPT",
                "title": "Diffusion wins photorealism via steady iterative denoising",
                "body": [
                    "Instead of minimax instability or blurry single-shot VAE jumps, add noise step-by-step and learn stable regression denoising gradients (`L066`). Modern Latent Diffusion pairs a crisp perceptual VAE + Diffusion U-Net/DiT!"
                ],
                "key": "VAE compression + Diffusion denoising dominates modern high-res generative media.",
                "stats": {},
            },
            {
                "name": "Contrastive",
                "tag": "CONCEPT",
                "title": "Pull matched positive pairs together; push batch negatives apart",
                "body": [
                    "Forget reconstructing every background pixel blade of grass! Dual-encoder contrastive learning (<code>SimCLR / CLIP</code>) embeds two crops or <code>(image, caption)</code> close while repelling unrelated pairs cleanly."
                ],
                "key": "Contrastive learning discards irrelevant pixel noise to preserve pure semantic identity.",
                "stats": {},
            },
            {
                "name": "InfoNCE",
                "tag": "CODE",
                "title": "InfoNCE frames similarity matching as an N-way batch softmax quiz",
                "body": [
                    "Given normalized <code>(B, d)</code> matrices of images <code>I</code> and texts <code>T</code>, compute <code>logits = (I @ T.T) * exp(temp)</code>—diagonal <code>0..B-1</code> are exact correct labels inside cross-entropy!"
                ],
                "code": {
                    "language": "python",
                    "title": "clip_infonce_loss.py",
                    "snippet": "import torch, torch.nn.functional as F\n\ndef infonce_loss(img_emb, txt_emb, logit_scale=14.0):\n    logits = logit_scale * (img_emb @ txt_emb.T)  # (B, B)\n    labels = torch.arange(logits.size(0), device=logits.device)\n    return 0.5 * (F.cross_entropy(logits, labels) + F.cross_entropy(logits.T, labels))"
                },
                "key": "Larger negative batch sizes sharpen semantic alignment inside InfoNCE cleanly.",
                "stats": {"nce": "Symmetric CE(I@T.T)"},
            },
            {
                "name": "Choice guide",
                "tag": "RECAP",
                "title": "Pick the exact representation / generative family per task",
                "body": [
                    "Latent image compression -> VAE/VQ-VAE. Photorealistic synthesis -> Latent Diffusion / Flow Matching. Zero-shot retrieval & multimodal backbones -> CLIP InfoNCE."
                ],
                "key": "Reconstruction builds pixels; contrastive InfoNCE builds meaning.",
                "stats": {},
            },
        ],
    },
    "learning-with-fewer-labels": {
        "summary": "Slash annotation costs cleanly via transfer fine-tuning, self-supervised pretraining, pseudo-labeling, weak supervision, active learning, and few-shot prompting.",
        "family": "pipeline",
        "view_box": "0 0 920 460",
        "mobile_view_box": "0 0 400 472",
        "legend": False,
        "chips": [["xfer", "Transfer"], ["ssl", "Self-Sup"], ["pseudo", "Confidence Gate"], ["act", "Active Queue"]],
        "prerequisite_slugs": ["autoencoders-vaes-gans-and-contrastive-learning"],
        "related_slugs": ["supervised-fine-tuning-and-lora", "embedding-models-retrieval-and-rag"],
        "practical_applications": [
            "Building 95%-accurate domain classifiers with <200 labeled examples via foundation embeddings + linear probing",
            "Budgeting expensive physician/expert labeling toward uncertain borderline cases cleanly via active learning",
        ],
        "common_mistakes": [
            "Unfreezing a massive pretrained backbone with huge LR on 100 labeled examples -> catastrophic feature destruction!",
            "Accepting uncalibrated raw pseudo-labels without confidence gating -> amplifying early mistakes into confirmation bias collapse",
        ],
        "learn": [
            ["Explain annotation cost bottlenecks motivating label-efficient ML", 1],
            ["Apply pretrained feature extraction (linear probe) vs careful full fine-tuning", 2],
            ["Prevent catastrophic forgetting via warmup, small LR, and differential rates", 3],
            ["Design pretext self-supervised objectives (MAE, SimCLR, next-token) on raw data", 4],
            ["Run confidence-gated semi-supervised pseudo-labeling safely", 5],
            ["Pick active learning, weak labeling rules, zero/few-shot prompting, or synthetic data", 7],
        ],
        "steps": [
            {
                "name": "Label bottleneck",
                "tag": "PROBLEM",
                "title": "Human labeling is slow, pricey, and ambiguous—data is abundant",
                "body": [
                    "Radiologist annotations cost hundreds per scan while millions of unlabeled scans sit untouched. Modern ML minimizes labeled rows needed cleanly."
                ],
                "key": "Leverage structure across abundant unlabeled data first before spending annotation budget.",
                "stats": {},
            },
            {
                "name": "Transfer",
                "tag": "CONCEPT",
                "title": "Borrow representations pretrained on millions of general samples",
                "body": [
                    "Instead of training random pixels from scratch on 300 images, take an ImageNet/CLIP/LLM backbone already understanding edges, shapes, and syntax -> train ONLY a lightweight linear probe head first!"
                ],
                "key": "Linear probing a frozen strong encoder often crushes training custom deep nets from scratch on <5k rows.",
                "stats": {"xfer": "Probe -> Unfreeze"},
            },
            {
                "name": "Safe unfreeze",
                "tag": "PITFALL",
                "title": "Unfreeze deeper blocks slowly with tiny LR to keep pretrained knowledge intact",
                "body": [
                    "If random classifier head gradients slam untouched early blocks with <code>lr=1e-2</code>, pretrained representations erase overnight! Warm up the head first, then unfreeze backbone using <code>10x smaller LR</code> (discriminative learning rates) or LoRA."
                ],
                "key": "Always tune fine-tuning LR 10–30x lower than from-scratch training.",
                "stats": {},
            },
            {
                "name": "Self-supervision",
                "tag": "CONCEPT",
                "title": "Self-supervision generates free labels directly from raw inputs",
                "body": [
                    "Hide 75% of image patches (MAE), mask words (BERT), predict next tokens (GPT), or match augmented views (DINO/SimCLR)—building rich semantic features with ZERO human labels!"
                ],
                "key": "Pretext tasks harvest endless supervision from raw text, photos, and sensor streams.",
                "stats": {"ssl": "MAE / Contrastive"},
            },
            {
                "name": "Pseudo-labels",
                "tag": "SYSTEM",
                "title": "Semi-supervised self-training with strict confidence thresholds",
                "body": [
                    "Train teacher on 500 labeled items -> score 50,000 unlabeled items -> retain ONLY high-confidence predictions (e.g. <code>max_prob &gt;= 0.95</code>) on strongly augmented copies (<code>FixMatch</code>)."
                ],
                "key": "Confidence gating stops confident mistakes from polluting iterative pseudo-label rounds.",
                "stats": {"pseudo": "tau >= 0.95"},
            },
            {
                "name": "Weak rules",
                "tag": "SYSTEM",
                "title": "Programmatic labeling functions scale heuristic noisy supervision",
                "body": [
                    "Encode domain heuristics (regexes, keyword rules, database lookups) as overlapping labeling functions and reconcile conflicts via noisy-label aggregation (<code>Snorkel</code> style)."
                ],
                "key": "Labeling rules encode domain engineering knowledge reproducibly and auditably.",
                "stats": {},
            },
            {
                "name": "Active learning",
                "tag": "SYSTEM",
                "title": "Let uncertainty sampling pick WHICH 200 examples humans label",
                "body": [
                    "Instead of annotating random obvious rows, query human experts exclusively on high-entropy borderline disagreements near the decision boundary—achieving peak F1 with 5–10x fewer manual labels!"
                ],
                "exercise": {
                    "kind": "mcq",
                    "prompt": "You have budget for humans to label ONLY 250 items out of 50,000 unlabeled documents for an urgent classifier. Which selection rule maximizes accuracy gain per dollar?",
                    "options": [
                        "Active Learning uncertainty/diversity sampling (querying high-entropy borderline clusters near decision boundaries)",
                        "Labeling strictly the top 250 items where current model is already 99.9% certain",
                        "Copying existing labeled samples 10x",
                        "Disabling validation holdouts completely"
                    ],
                    "correct_index": 0,
                    "hint": "Where does a human label flip the decision boundary most productively?",
                    "explanation": "Uncertain borderline + diverse cluster representatives resolve ambiguity cleanly rather than confirming easy 99.9% points."
                },
                "code": {
                    "language": "python",
                    "title": "uncertainty_active_query.py",
                    "snippet": "import numpy as np\n\ndef top_uncertain_indices(probs, budget=50):\n    # Binary entropy peaks cleanly around 0.50 uncertainty\n    p = np.clip(probs, 1e-9, 1 - 1e-9)\n    entropy = -(p * np.log2(p) + (1 - p) * np.log2(1 - p))\n    return np.argsort(-entropy)[:budget]"
                },
                "key": "Pair uncertainty sampling with diversity clustering so active batches don't select 50 near-duplicate outliers!",
                "stats": {"act": "Max entropy + Div"},
            },
            {
                "name": "Zero/Few-shot",
                "tag": "CONCEPT",
                "title": "Zero/few-shot foundation classification & prototype matching",
                "body": [
                    "Zero-shot CLIP similarity prompts or in-context LLM 5-shot examples solve long-tail taxonomy labels immediately before collecting a single dedicated training batch."
                ],
                "key": "Use zero/few-shot foundation models to bootstrap cold classifiers and ship Day 1.",
                "stats": {},
            },
            {
                "name": "Synthetic data",
                "tag": "PITFALL",
                "title": "Augment & synthesize rare classes carefully—beware model collapse!",
                "body": [
                    "Generating synthetic edge-case samples via stronger frontier teachers accelerates niche recall cleanly—just validate strictly against REAL unseen human ground-truth holdouts!"
                ],
                "key": "Never test a synthetic-trained model purely on synthetic test sets.",
                "stats": {},
            },
            {
                "name": "Recap",
                "tag": "RECAP",
                "title": "Part 2 Complete: Match technique directly to your label count",
                "body": [
                    "0 labels -> Zero-shot CLIP/LLM + SSL. 100 labels -> Linear probe + active queue + pseudo-label. 10k+ labels -> Gentle fine-tuning. Next, enter Part 3: Large Language Models starting with `L045 BPE Tokenization`!"
                ],
                "key": "Start with frozen pretrained representations before collecting giant expensive human label sets.",
                "stats": {},
            },
        ],
    },
}
