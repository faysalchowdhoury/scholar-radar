# Scholar Radar Daily Brief: 2026-11-27

> 449 new works screened (openalex: 108, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 12). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **foundation model × V2X / cyber-physical security** (gap score 6.9).

## 1. Working Title & Target Venues

**AEGIS-ST: Attack-Aware Foundation-Model Forecasting with Language-Model Context for V2X Safety Messages under Network Intrusions**

Target venues: IEEE S&P, ACM CCS, NDSS, IEEE T-ITS, IEEE Transactions on Smart Grid

## 2. Structured Abstract Draft

- **Background.** Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application.
- **Gap.** Recent foundation model work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "How to Optimize NVFP4 Attention on NVIDIA RTX Blackwell Through Register Recycling" (NVIDIA), which shows the foundation model family moving fast. Of the 449 new papers we screened, none pairs foundation models with V2X security.
- **Method.** We propose AEGIS-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and data poisoning / backdoor perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against Chronos, TimesFM and Moirai (uni2ts), and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts.
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application. Recent foundation model work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "How to Optimize NVFP4 Attention on NVIDIA RTX Blackwell Through Register Recycling" (NVIDIA), which shows the foundation model family moving fast. Of the 449 new papers we screened, none pairs foundation models with V2X security. We propose AEGIS-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and data poisoning / backdoor perturbations drawn from an explicit threat model. The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against Chronos, TimesFM and Moirai (uni2ts), and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts. If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* foundation model, large language model, V2X security, intrusion, robust forecasting, anomaly detection

## 3. Problem Statement & Notation

Given a dynamic graph $G_t$ and a possibly manipulated history $\tilde{X}$, learn $f_\theta$ that forecasts basic safety message stream over horizon $H$ while producing per-node trust scores $s_\omega$, such that worst-case error under the threat set $\Delta$ stays within a factor $(1+\kappa)$ of clean error and detection latency stays below a safety budget $\tau$.

```latex
G_t = (\mathcal{V}, \mathcal{E}_t, \mathbf{A}_t)\ \text{dynamic graph of } N=|\mathcal{V}| \text{ nodes (stations / vehicles / sensors)}
\mathbf{X}_{t-L+1:t} \in \mathbb{R}^{N \times L \times F}\ \text{observed history},\ \mathbf{Y}_{t+1:t+H} \in \mathbb{R}^{N \times H}\ \text{targets}
\tilde{\mathbf{X}} = \mathbf{X} + \boldsymbol{\delta},\ \|\boldsymbol{\delta}\|_{p} \le \epsilon,\ \boldsymbol{\delta} \in \Delta_{\text{threat}}\ \text{(adversarial manipulation)}
f_\theta = h_\phi \circ g_\psi\ \text{with temporal encoder } g_\psi \text{ and graph mixer } h_\phi;\ s_\omega(\tilde{\mathbf{X}}) \in [0,1]^N\ \text{trust scores}
\min_\theta \ \mathbb{E}_{(\mathbf{X},\mathbf{Y})}\Big[\max_{\boldsymbol{\delta}\in\Delta}\ \ell\big(f_\theta(\tilde{\mathbf{X}} \odot s_\omega),\mathbf{Y}\big)\Big] + \lambda\, \mathcal{L}_{\text{detect}}(s_\omega)
```

## 4. Proposed System Architecture / Algorithm Pipeline

1. Ingest: windowed telemetry (basic safety message stream) + road/feeder graph snapshot $G_t$.
2. Temporal encoder: pretrained time-series foundation model with lightweight adapters per node (reuses a model pretrained on billions of time points and adapts it with a few thousand parameters).
3. Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
4. Trust head: residual-consistency scorer $s_\omega$ comparing each node with its graph neighbours and its own forecast residual.
5. Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
6. Adversarial curriculum: inner maximisation over intrusion, data poisoning / backdoor with budget $\epsilon$ ramp.
7. Operator report: forecast, flagged nodes, and an attribution trace per alert.

```text
telemetry + G_t ──► temporal encoder ──► spatial mixer ──► trust head ──► gated quantile forecast
                          ▲                                   │
                          └──── adversarial curriculum ◄──────┘ (inner max over threat set Δ)
```

## 5. Novelty Differentiation Table

Reverse-literature check (live, query: `foundation model large language model V2X security intrusion robust forecasting anomaly detection`, 15 candidates). Minimum novelty distance: **0.968** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [An Inline Control Architecture for Language Models in Intelligent Transportation Systems](https://arxiv.org/abs/2608.04065) (2026) | Vehicle-to-everything (V2X) systems increasingly incorporate large language models (LLMs) for semantic tasks such as message summarization, operator assistance, and decision support at roadside units and edge nodes | No stated limitation; method uses large language model | adds foundation model, data poisoning / backdoor; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.968 |
| 2 | [A Scalable Hierarchical Intrusion Detection System for Internet of Vehicles](https://doi.org/10.1109/jiot.2025.3590966) (2025) | Due to its nature of dynamic, mobility, and wireless data transfer, the Internet of Vehicles (IoV) is susceptible to a wide range of cyber threats, including spoofing, Distributed Denial of Service (DDoS) attacks, and m… | Considering the resource limitations of Edge nodes, we employ the Boruta feature selection method to reduce data dimensionality and enhance processing efficiency. | adds foundation model, large language model, data poisoning / backdoor; targets V2X / cyber-physical security; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.972 |
| 3 | [Ensemble Learning Framework for Anomaly Detection in Autonomous Driving Systems](https://doi.org/10.3390/s25165105) (2025) | The inherent limitations of individual AI models underscore the need for robust anomaly detection techniques for securing autonomous driving systems | The inherent limitations of individual AI models underscore the need for robust anomaly detection techniques for securing autonomous driving systems. | adds foundation model, large language model, data poisoning / backdoor; targets V2X / cyber-physical security; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.975 |

## 6. Datasets, Baselines, Metrics & Ablation Matrix

**Open datasets / simulators**

- [VeReMi / VeReMi Extension](https://veremi-dataset.github.io/): V2X misbehavior (position/speed falsification, Sybil, DoS)
- [Car-Hacking Dataset (HCRL)](https://ocslab.hksecurity.net/Datasets/car-hacking-dataset): in-vehicle CAN intrusion
- [F2MD framework](https://github.com/josephkamel/F2MD): misbehavior-detection simulation on Veins/SUMO
- [Eclipse SUMO](https://github.com/eclipse-sumo/sumo): traffic generation for new attack scenarios
- [ACN-Data (Caltech Adaptive Charging Network)](https://ev.caltech.edu/dataset): session-level charging records

**Open-source baselines**

- [Chronos](https://github.com/amazon-science/chronos-forecasting)
- [TimesFM](https://github.com/google-research/timesfm)
- [Moirai (uni2ts)](https://github.com/SalesforceAIResearch/uni2ts)
- [Time-Series-Library](https://github.com/thuml/Time-Series-Library)

**Metrics:** F1 / AUROC per attack class; detection latency (ms); false-alarm rate per 1k messages; robust accuracy under adaptive attacker; CRPS for probabilistic forecasts

| Variant | Temporal encoder | Spatial mixer | Trust head | Adversarial curriculum |
|---|---|---|---|---|
| Full model | ✓ | ✓ | ✓ | ✓ |
| - trust head | ✓ | ✓ | ✗ | ✓ |
| - adversarial curriculum | ✓ | ✓ | ✓ | ✗ |
| - LLM spatial mixer | ✓ | ✗ | ✓ | ✓ |
| TSFM → Transformer encoder | ✗ | ✓ | ✓ | ✓ |

## 7. Today's Top Crawled Papers & Lab Releases

| # | Title | Authors & Lab/University | DOI / arXiv / Blog URL | Code | Why It Matters |
|---|---|---|---|---|---|
| 1 | Optimizing electric vehicle charging station placement using graph neural networks for grid load balancing | Min Zhao, Guohui Li | [doi:10.1016/j.epsr.2026.114074](https://doi.org/10.1016/j.epsr.2026.114074) | – | Uses graph neural network; touches ev charging-load forecasting & grid resilience (score 0.63). |
| 2 | A Lightweight Deep Learning Framework for Real-Time Cyberattack Detection in Internet of Things Networks | Marco Túlio Ribeiro, Marco Tulio Ribeiro (Microsoft Research) | [doi:10.71465/csb226](https://doi.org/10.71465/csb226) | – | From microsoft research; touches v2x / cyber-physical security; threat model: intrusion (score 0.60). |
| 3 | Serial multi-graph spatial-temporal transformer framework for urban subregion EV charging load forecasting | Minan Tang, Yuzhang Li, Changyou Wang et al. | [doi:10.1016/j.epsr.2026.114486](https://doi.org/10.1016/j.epsr.2026.114486) | – | Uses transformer; touches ev charging-load forecasting & grid resilience (score 0.58). |
| 4 | Added mass offset half of the efficiency gains in Europe’s electric vehicles | Christopher R. Knittel (MIT) | [doi:10.21203/rs.3.rs-11627958/v1](https://doi.org/10.21203/rs.3.rs-11627958/v1) | – | From mit; touches predictive energy & emissions modeling (score 0.57). |
| 5 | Online Plastic World Models: Zero-Shot Test-Time Simulation Scaling, Triple-Axis Portable Plasticity, and an Equal-Compu | Antigravity, Xinxin Niu, Claude et al. (Google DeepMind) | [doi:10.5281/zenodo.24538001](https://doi.org/10.5281/zenodo.24538001) | [GitHub](https://github.com/cusclo/ft-v3-plastic-world-models) | From google deepmind; uses transformer; touches ev charging-load forecasting & grid resilience; code released (score 0.57). |
| 6 | Design and typhoon HIL validation of a renewable energy-integrated electric vehicle charging infrastructure for enhanced | S. Padhmanabha Iyappan, R. Arivalahan, S. Ramajeyam | [doi:10.1016/j.epsr.2026.114538](https://doi.org/10.1016/j.epsr.2026.114538) | – | Touches ev charging-load forecasting & grid resilience (score 0.55). |
| 7 | fork() for Agents: Agent Kernel for Non-blocking LLM Orchestration | Ankit Chadha, Pratyay Banerjee (Amazon Science) | [doi:10.48550/arxiv.2611.31727](https://arxiv.org/abs/2611.31727) | – | From amazon science; uses large language model; touches smart & sustainable transportation (score 0.55). |
| 8 | Forecasting time-of-use load of electric vehicle charging stations via dynamic graph neural networks | Zhi-De Zhou, Hao-Yang Che, Hao Ding et al. | [doi:10.1016/j.eswa.2026.134458](https://www.semanticscholar.org/paper/4f5bfa2beb04331c62b4ff4f45ed618094d2fdb5) | – | Uses temporal graph network, graph neural network; touches ev charging-load forecasting & grid resilience (score 0.54). |
| 9 | Secure and trust-aware pricing mechanisms for flexible energy markets in electric vehicle charging station integrated mi | A. R. Ramul, Atefeh Salimi Shahraki, Nasseer K. Bachache et al. | [doi:10.1016/j.est.2026.125199](https://www.semanticscholar.org/paper/5084f2f7f3ce02148c363f1243355ed9c23033a5) | – | Uses llm agent, reinforcement learning; touches ev charging-load forecasting & grid resilience (score 0.53). |
| 10 | The contribution of graph neural network architecture and grid topology to false data injection detection in distributio | Shahid Tufail | [doi:10.1016/j.epsr.2026.114493](https://doi.org/10.1016/j.epsr.2026.114493) | – | Uses graph neural network; touches ev charging-load forecasting & grid resilience; threat model: false data injection (score 0.52). |
| 11 | Large-scale station-level electric vehicle charging load forecasting via complexity-adaptive ensemble learning | Tasarruf Bashir, Hui-Fang Wang, Mustafa Tahir et al. | [doi:10.1016/j.apenergy.2026.129185](https://www.semanticscholar.org/paper/30411479f287706a4fa9a4715243bde4b3199cce) | – | Touches ev charging-load forecasting & grid resilience (score 0.52). |
| 12 | ID-free STFormer: An identity-free spatio-temporal transformer for day-ahead EV charging demand forecasting | Xueyan Wu, Yusen Huang, Dongfang Zhao | [doi:10.1016/j.epsr.2026.114022](https://doi.org/10.1016/j.epsr.2026.114022) | – | Uses transformer; touches ev charging-load forecasting & grid resilience (score 0.51). |

## 8. Trend Radar

- **Emerging keyphrases:** electric vehicle charging, learning, intrusion detection, network, data, language, foundation, training, control, graph, systems, neural
- **Architectures today:** large language model (94), foundation model (34), reinforcement learning (33), multimodal transformer (31), transformer (27), llm agent (26), temporal graph network (11), state space model (10)
- **Threat models today:** intrusion (40), data poisoning / backdoor (4), prompt injection / jailbreak (3), false data injection (2), spoofing / sybil (2), adversarial examples (2)
- **Datasets mentioned:** BrightVQ (1), Review Full (1), ADL (1), R-ADL (1), NB15 (1), MALTLS-22 (1)
- **Cluster** (421 papers): electric vehicle charging, learning, intrusion detection, network, data, language
- **Stated limitations / future-work hooks:**
  - *Cybersecurity of Industrial Cyber-Physical Systems: Threat Analysis, Vulnerabili*: "Important implementation challenges, including data privacy, interoperability, real-time operational requirements, scalability, and regulatory compliance, are also highlighted."
  - *FedCGVR: Communication-Efficient Federated Causal Gating and Visual Retrieval fo*: "Future work will validate the framework with open multimodal backbones and privacy-preserving aggregation under realistic retrieval corpora."
  - *Uncertainty-Aware Intrusion Detection and Prevention for DDS-Based SCADA Systems*: "Supervisory control and data acquisition (SCADA) deployments increasingly adopt publish–subscribe middleware to improve scalability, latency, and interoperability across heterogeneous field sites."
  - *VoxelSlicer: Adaptive Voxel-wise Slicer for Deformable Image Registration*: "However, existing methods struggle with highly deformed structures (e.g., inter-subject abdominal or intra-subject cardiac scans) and fail to handle complex motions like sliding or respiratory dynamics."
- **Ranked cross-domain gaps:**
  - foundation model × V2X / cyber-physical security: score 6.9 (34 arch papers, 64 domain papers, 0 at the intersection)
  - temporal graph network × V2X / cyber-physical security: score 6.9 (11 arch papers, 64 domain papers, 0 at the intersection)
  - mixture of experts × EV charging-load forecasting & grid resilience: score 6.0 (4 arch papers, 81 domain papers, 0 at the intersection)
  - diffusion model × EV charging-load forecasting & grid resilience: score 6.0 (6 arch papers, 81 domain papers, 0 at the intersection)
  - multimodal transformer × Predictive energy & emissions modeling: score 5.907 (31 arch papers, 22 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{AEGIS-ST: Attack-Aware Foundation-Model Forecasting with Language-Model Context for V2X Safety Messages under Network Intrusions}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application. Recent foundation model work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "How to Optimize NVFP4 Attention on NVIDIA RTX Blackwell Through Register Recycling" (NVIDIA), which shows the foundation model family moving fast. Of the 449 new papers we screened, none pairs foundation models with V2X security. We propose AEGIS-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and data poisoning / backdoor perturbations drawn from an explicit threat model. The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against Chronos, TimesFM and Moirai (uni2ts), and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts. If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
foundation model, large language model, V2X security, intrusion, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: V2X / cyber-physical security; gap: foundation model x V2X / cyber-physical security under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{zhao2027optimizing,ribeiro2026lightweight,tang2027serial,knittel2026added,antigravity2026online} ...

\section{Related Work}
\subsection{Foundation Model for Forecasting}
\subsection{Attacks and Defenses in EV charging-load forecasting \& grid resilience}

\section{Problem Formulation}
\begin{align}
  G_t = (\mathcal{V}, \mathcal{E}_t, \mathbf{A}_t)\ \text{dynamic graph of } N=|\mathcal{V}| \text{ nodes (stations / vehicles / sensors)} \\
  \mathbf{X}_{t-L+1:t} \in \mathbb{R}^{N \times L \times F}\ \text{observed history},\ \mathbf{Y}_{t+1:t+H} \in \mathbb{R}^{N \times H}\ \text{targets} \\
  \tilde{\mathbf{X}} = \mathbf{X} + \boldsymbol{\delta},\ \|\boldsymbol{\delta}\|_{p} \le \epsilon,\ \boldsymbol{\delta} \in \Delta_{\text{threat}}\ \text{(adversarial manipulation)} \\
  f_\theta = h_\phi \circ g_\psi\ \text{with temporal encoder } g_\psi \text{ and graph mixer } h_\phi;\ s_\omega(\tilde{\mathbf{X}}) \in [0,1]^N\ \text{trust scores} \\
  \min_\theta \ \mathbb{E}_{(\mathbf{X},\mathbf{Y})}\Big[\max_{\boldsymbol{\delta}\in\Delta}\ \ell\big(f_\theta(\tilde{\mathbf{X}} \odot s_\omega),\mathbf{Y}\big)\Big] + \lambda\, \mathcal{L}_{\text{detect}}(s_\omega) \\
\end{align}

\section{Method: AEGIS-ST}
\begin{algorithm}[t]
\caption{AEGIS-ST training loop}
\begin{algorithmic}[1]
  \State Ingest: windowed telemetry (basic safety message stream) + road/feeder graph snapshot G\_t.
  \State Temporal encoder: pretrained time-series foundation model with lightweight adapters per node (reuses a model pretrained on billions of time points and adapts it with a few thousand parameters).
  \State Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over intrusion, data poisoning / backdoor with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: VeReMi / VeReMi Extension; Car-Hacking Dataset (HCRL); F2MD framework; Eclipse SUMO; ACN-Data (Caltech Adaptive Charging Network)
% Baselines: Chronos; TimesFM; Moirai (uni2ts); Time-Series-Library
% Metrics: F1 / AUROC per attack class; detection latency (ms); false-alarm rate per 1k messages; robust accuracy under adaptive attacker; CRPS for probabilistic forecasts

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ AEGIS-ST}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    An Inline Control Architecture for Language Models in Intell (2026) & Vehicle-to-everything (V2X) systems increasingly incorporate large language models (LLMs)  & adds foundation model, data poisoning / backdoor; joint TSFM+LLM forecasting with an onlin \\
    A Scalable Hierarchical Intrusion Detection System for Inter (2025) & Due to its nature of dynamic, mobility, and wireless data transfer, the Internet of Vehicl & adds foundation model, large language model, data poisoning / backdoor; targets V2X / cybe \\
    Ensemble Learning Framework for Anomaly Detection in Autonom (2025) & The inherent limitations of individual AI models underscore the need for robust anomaly de & adds foundation model, large language model, data poisoning / backdoor; targets V2X / cybe \\
\bottomrule
\end{tabular}
\end{table}

\section{Results}
\subsection{Clean Accuracy}
\subsection{Robustness Under Attack}
\subsection{Ablations}

\section{Discussion and Limitations}
\section{Conclusion}
\bibliographystyle{IEEEtran}
\bibliography{refs}
\end{document}
```

## 10. BibTeX

```bibtex
@article{zhao2027optimizing,
  title = {{Optimizing electric vehicle charging station placement using graph neural networks for grid load balancing}},
  author = {Min Zhao and Guohui Li},
  year = {2027},
  journal = {Electric Power Systems Research},
  doi = {10.1016/j.epsr.2026.114074},
  url = {https://doi.org/10.1016/j.epsr.2026.114074}
}

@article{ribeiro2026lightweight,
  title = {{A Lightweight Deep Learning Framework for Real-Time Cyberattack Detection in Internet of Things Networks}},
  author = {Marco Túlio Ribeiro and Marco Tulio Ribeiro},
  year = {2026},
  journal = {Computer Science Bulletin},
  doi = {10.71465/csb226},
  url = {https://doi.org/10.71465/csb226}
}

@article{tang2027serial,
  title = {{Serial multi-graph spatial-temporal transformer framework for urban subregion EV charging load forecasting}},
  author = {Minan Tang and Yuzhang Li and Changyou Wang and Yuao Wu and Xuemei Liang},
  year = {2027},
  journal = {Electric Power Systems Research},
  doi = {10.1016/j.epsr.2026.114486},
  url = {https://doi.org/10.1016/j.epsr.2026.114486}
}

@article{knittel2026added,
  title = {{Added mass offset half of the efficiency gains in Europe’s electric vehicles}},
  author = {Christopher R. Knittel},
  year = {2026},
  journal = {Research Square},
  doi = {10.21203/rs.3.rs-11627958/v1},
  url = {https://doi.org/10.21203/rs.3.rs-11627958/v1}
}

@article{antigravity2026online,
  title = {{Online Plastic World Models: Zero-Shot Test-Time Simulation Scaling, Triple-Axis Portable Plasticity, and an Equal-Compute Audit of Recursive Self-Improvement}},
  author = {Antigravity and Xinxin Niu and Claude and DeepSeek and GPT},
  year = {2026},
  journal = {Zenodo (CERN European Organization for Nuclear Research)},
  doi = {10.5281/zenodo.24538001},
  url = {https://doi.org/10.5281/zenodo.24538001}
}

@article{iyappan2027design,
  title = {{Design and typhoon HIL validation of a renewable energy-integrated electric vehicle charging infrastructure for enhanced grid resilience}},
  author = {S. Padhmanabha Iyappan and R. Arivalahan and S. Ramajeyam},
  year = {2027},
  journal = {Electric Power Systems Research},
  doi = {10.1016/j.epsr.2026.114538},
  url = {https://doi.org/10.1016/j.epsr.2026.114538}
}

@misc{chadha2026fork,
  title = {{fork() for Agents: Agent Kernel for Non-blocking LLM Orchestration}},
  author = {Ankit Chadha and Pratyay Banerjee},
  year = {2026},
  eprint = {2611.31727},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2611.31727},
  url = {https://arxiv.org/abs/2611.31727}
}

@article{zhou2027forecasting,
  title = {{Forecasting time-of-use load of electric vehicle charging stations via dynamic graph neural networks}},
  author = {Zhi-De Zhou and Hao-Yang Che and Hao Ding and Shao-Lin Wang and Jun-Yan Qian and He Jiang},
  year = {2027},
  journal = {Expert systems with applications},
  doi = {10.1016/j.eswa.2026.134458},
  url = {https://www.semanticscholar.org/paper/4f5bfa2beb04331c62b4ff4f45ed618094d2fdb5}
}

@article{ramul2027secure,
  title = {{Secure and trust-aware pricing mechanisms for flexible energy markets in electric vehicle charging station integrated microgrids: A multi-agent reinforcement learning approach}},
  author = {A. R. Ramul and Atefeh Salimi Shahraki and Nasseer K. Bachache and Ramtin Sadeghi},
  year = {2027},
  journal = {Journal of Energy Storage},
  doi = {10.1016/j.est.2026.125199},
  url = {https://www.semanticscholar.org/paper/5084f2f7f3ce02148c363f1243355ed9c23033a5}
}

@article{tufail2027contribution,
  title = {{The contribution of graph neural network architecture and grid topology to false data injection detection in distribution systems}},
  author = {Shahid Tufail},
  year = {2027},
  journal = {Electric Power Systems Research},
  doi = {10.1016/j.epsr.2026.114493},
  url = {https://doi.org/10.1016/j.epsr.2026.114493}
}

@article{bashir2027large,
  title = {{Large-scale station-level electric vehicle charging load forecasting via complexity-adaptive ensemble learning}},
  author = {Tasarruf Bashir and Hui-Fang Wang and Mustafa Tahir and Muhammad Shahid Mastoi and Yong-Ji Ma},
  year = {2027},
  journal = {Applied Energy},
  doi = {10.1016/j.apenergy.2026.129185},
  url = {https://www.semanticscholar.org/paper/30411479f287706a4fa9a4715243bde4b3199cce}
}

@article{wu2027free,
  title = {{ID-free STFormer: An identity-free spatio-temporal transformer for day-ahead EV charging demand forecasting}},
  author = {Xueyan Wu and Yusen Huang and Dongfang Zhao},
  year = {2027},
  journal = {Electric Power Systems Research},
  doi = {10.1016/j.epsr.2026.114022},
  url = {https://doi.org/10.1016/j.epsr.2026.114022}
}

@misc{dewangan2026inline,
  title = {{An Inline Control Architecture for Language Models in Intelligent Transportation Systems}},
  author = {Narendra Kumar Dewangan and Mounira Msahli},
  year = {2026},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2608.04065},
  url = {https://arxiv.org/abs/2608.04065}
}

@article{uddin2025scalable,
  title = {{A Scalable Hierarchical Intrusion Detection System for Internet of Vehicles}},
  author = {Md. Ashraf Uddin and Nam H. Chu and Reza Rafeh and Mutaz Barika},
  year = {2025},
  journal = {IEEE Internet of Things Journal},
  doi = {10.1109/jiot.2025.3590966},
  url = {https://doi.org/10.1109/jiot.2025.3590966}
}

@article{nazat2025ensemble,
  title = {{Ensemble Learning Framework for Anomaly Detection in Autonomous Driving Systems}},
  author = {Sazid Nazat and Walaa M. Alayed and Lingxi Li and Mustafa Abdallah},
  year = {2025},
  journal = {Sensors},
  doi = {10.3390/s25165105},
  url = {https://doi.org/10.3390/s25165105}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
