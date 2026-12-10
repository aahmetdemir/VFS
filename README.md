# Assessing the Visual Realism of Deepfake Videos: an IQA-Based Approach -- Video Fidelity Score (VFS) 

[![Paper](https://img.shields.io/badge/Paper-PeerJ%20CS-1d3a8a)](https://doi.org/10.7717/peerj-cs.3893)
[![Project page](https://img.shields.io/badge/Project%20page-ahmetemirdirik.github.io%2Fvfs-9b1d4a)](https://ahmetemirdirik.github.io/vfs/)

This repository provides a **reproducible** pipeline to compute the **Video Fidelity Score (VFS)** for a **single real** and a **single fake** video.  
The method extracts facial crops, computes **NR-IQA** metrics (BRISQUE + deep IQA models), and summarizes the **distributional difference** (effect size) between real and fake to yield VFS.

> **Intuition:** Lower VFS values indicate higher **visual quality**, with VFS ≈ 0 suggesting the fake video exhibits no visible difference from the pristine video.

For more information, please consult [Our Paper](https://doi.org/10.7717/peerj-cs.3893) and the [project page](https://ahmetemirdirik.github.io/vfs/).

---


## 🗂️ Versions

| Version | Implementation | Where |
|---------|----------------|-------|
| **2.0** (this branch) | Python only | `main` branch |
| **1.0** | MATLAB + Python, the implementation used in the paper | [`v1` branch](https://github.com/aahmetdemir/VFS/tree/v1) · release [v1.0.0](https://github.com/aahmetdemir/VFS/releases/tag/v1.0.0) · [Zenodo](https://doi.org/10.5281/zenodo.17378194) |

Version 2.0 computes VFS with the same method, entirely in Python. Differences from version 1.0:
- **No MATLAB.** BRISQUE is computed with pyiqa's `brisque_matlab`, which uses the BRISQUE model of MATLAB's `brisque` function.
- **One face per frame.** Only the largest face detected in a frame is kept; version 1.0 saved every detected face as a separate crop.
- **Pooled standard deviation as in the paper.** VFS uses Eq. (2) of the paper. When both videos give the same number of face crops (usually 20 and 20), the result equals that of version 1.0.
- **Faster metric computation.** Each metric model is loaded once and used for all face crops; version 1.0 started a new Python process for every image and metric.
- **Safer file handling.** Face crops can be written to paths with non-ASCII characters (e.g. on Windows), and crops left in the output folder by an earlier run are removed first.


---


## 📌 Overview

![VFS pipeline](assets/Proposed_Diagram.png)

*Figure 1:* Illustration of the proposed method. The VFS score is calculated by measuring the distributional difference in NR-IQA scores between fake and real videos.

The pipeline follows three major steps:
1. **Pre-processing** – Sample 20 frames from each video and crop the largest face in each frame, found by a dlib frontal face detector (30-pixel padding, resized to 300×300).  
2. **Quality Assessment** – Compute NR-IQA metrics: BRISQUE and deep models (LIQE, MANIQA, MUSIQ, DBCNN, TReS).  
3. **VFS Computation** – Compute standardized effect size (|Cohen’s d|) per metric to quantify perceptual similarity.


---


## 🧩 Dataset Information

The example real and fake videos used in this repository are derived from the **FaceForensics++** dataset.

> **Citation:**  
> Rössler, A., Cozzolino, D., Verdoliva, L., Riess, C., Thies, J., & Nießner, M. (2019).  
> *FaceForensics++: Learning to detect manipulated facial images.*  
> *Proceedings of the IEEE/CVF International Conference on Computer Vision (ICCV)*, 1-11.  
> [https://github.com/ondyari/FaceForensics](https://github.com/ondyari/FaceForensics)

All visual examples and cropped faces included here are used **only for research and educational purposes** in accordance with the dataset’s original license and terms of use.

> **3rd-party dataset DOI/URL:** [https://github.com/ondyari/FaceForensics](https://github.com/ondyari/FaceForensics)


---


## ⚙️ Requirements

To install the Python dependencies:

```bash
pip install -r requirements.txt
```

> For GPU support, install the PyTorch build that matches your CUDA version (see [pytorch.org](https://pytorch.org/get-started/locally/)). pyiqa downloads the pretrained weights of the deep metrics on first use.

🛠 Computing Infrastructure

Version 2.0 was tested on:
- Ubuntu 22.04 LTS, Python 3.10, NVIDIA RTX 5090 (full pipeline)
- Windows 11, Python 3.13 (face extraction)
- **Hardware:** an NVIDIA GPU is recommended for the deep metrics; the pipeline also runs on CPU, more slowly.

**Software dependencies**

| Package | Tested version | Notes |
|---------|----------------|-------|
| `python` | 3.10 | |
| `numpy` | 2.2.6 | |
| `opencv-python` | 5.0.0 | |
| `dlib` | 20.0.1 | needs CMake and Visual Studio Build Tools on Windows |
| `pyiqa` | 0.1.16 | all NR-IQA metrics |
| `torch` / `torchvision` | 2.13.0 / 0.28.0 | CUDA 13.0 build |
| `scipy` | 1.15.3 | reads the MATLAB model files of `brisque_matlab` |
| `setuptools` | 78.1.0 | must be below 81 for LIQE |


---


## 🚀 Quick Start

All code runs from a single Python entry point (`main.py`); MATLAB is not needed.

1. **Clone** this repo and install the requirements.  
2. **Place one real** and **one fake** video (or use the example pair in `example_videos/`).  
3. **Run** `main.py`.

```bash
python main.py                                            # example pair
python main.py --real path/to/real.mp4 --fake path/to/fake.mp4 --out results/
python main.py --metrics BRISQUE MANIQA                   # selected metrics only
```

### Example Usage (Python)

```python
import sys
sys.path.insert(0, 'python')
from pair_run import pair_run

real_video = 'example_videos/real/125.mp4'
fake_video = 'example_videos/fake/125_038.mp4'
out_dir    = 'results/'
metrics    = ['BRISQUE', 'LIQE', 'MANIQA', 'MUSIQ', 'DBCNN', 'TRES']

pair_run(real_video, fake_video, out_dir, metrics)
```
> The output folder will contain `real_crops/`, `fake_crops/`, `real_iqm.csv`, `fake_iqm.csv`, and `vfs_summary.csv`.

> A single metric can also be computed for one image, e.g. `python python/metrics/maniqa_score.py image.png`.

> The provided demo pair (real and fake videos) is a subset of FaceForensics++ dataset.

⚠️ Note: The example data in `example_videos/` originates from FaceForensics++ and is subject to its dataset license.

### Repository Structure

```
main.py                              entry point (runs the example pair by default)
requirements.txt                     Python dependencies
python/
├── pair_run.py                      pipeline for one real/fake pair
├── pair_extract_faces.py            frame sampling and face crops (dlib)
├── compute_metrics_for_folder.py    per-frame NR-IQA scores -> CSV
├── compute_vfs_between_csvs.py      VFS (Cohen's d) per metric -> CSV
└── metrics/                         one <metric>_score.py file per NR-IQA metric
assets/                              figures used in this README
example_videos/                      example real/fake pair (FaceForensics++)
```



---



## 🧑🏼‍🦲 Supplementary Figures and Experimental Materials

The following figure illustrates facial regions extracted from video ID 125 and its manipulated versions. It shows the VFS values computed specifically using the MANIQA metric for different manipulation methods.

![VFS MANIQA of Video125](assets/video_125_maniqa_VFS.png)

*Figure 2:* Facial regions from a sample frame of a pristine video125 and its manipulated versions, with VFS values computed via MANIQA.

---



The following figure demonstrates facial regions extracted from sample frames of videos randomly selected from the *best* and *worst* groups for each deepfake dataset, determined using the DBCNN-based approach, along with their corresponding VFS values.  As shown in the figure, the proposed approach can clearly distinguish between high- and low-realism videos in each dataset,  with VFS values consistently aligning with human-perceived visual realism.

![Figure S2](assets/DBCNN_VFS_frames.png)
*Figure 3:* Facial regions from sample video frames in the \textit{best} (HQ) and \textit{worst} (LQ) visual realism groups for each dataset/subset, determined using the DBCNN-based approach, along with their VFS values.


--------------------------------------------------

To further investigate whether the proposed **Video Fidelity Score (VFS)** aligns with human visual perception, we conducted a human evaluation study using videos from the FaceForensics++ dataset.

In this experiment, videos were manually inspected across the four manipulation methods in FaceForensics++ (DeepFakes, FaceSwap, NeuralTextures, and Face2Face). Based on visual inspection, two balanced sets were curated:  
• **50 videos with high visual realism** 
• **50 videos with low visual realism** 

The frames shown below corresponding **video IDs** and **manipulation methods**  from these selected videos. Reporting these identifiers provides transparency regarding the selected samples and confirms that the selection is distributed across all four manipulation methods rather than being concentrated within a single subset.



![Bad Set Frames](assets/50_worst_frames.png)
*Figure 4:* Representative frames from a video set labeled as having bad visual realism. (DF, FS, NTX, and F2F refer to DeepFakes, FaceSwap, NeuralTextures, and Face2Face, respectively.)



![Good Set Frames](assets/50_best_frames.png)
*Figure 5:* Representative frames from a video set labeled as having good visual realism. (DF, FS, NTX, and F2F refer to DeepFakes, FaceSwap, NeuralTextures, and Face2Face, respectively.)

## 📚 License & Citation

If you use this repository, code, or the Video Fidelity Score (VFS) method in your research, please cite our paper:

> Demir A, Dirik AE, Vatansever S. 2026. Assessing the visual realism of deepfake videos: an IQA-based approach. PeerJ Computer Science 12:e3893 https://doi.org/10.7717/peerj-cs.3893

### BibTeX

```bibtex
@article{demir2026vfs,
  title={Assessing the visual realism of deepfake videos: an IQA-based approach},
  author={Demir, Ahmet and Dirik, Ahmet Emir and Vatansever, Saffet},
  journal={PeerJ Computer Science},
  volume={12},
  pages={e3893},
  year={2026},
  doi={10.7717/peerj-cs.3893}
}
```


**Code License:** MIT License  
**Dataset License:** [FaceForensics Terms of Use](https://kaldir.vc.in.tum.de/faceforensics_tos.pdf) of the FaceForensics++ dataset (see the [License section](https://github.com/ondyari/FaceForensics#license) of its repository)


