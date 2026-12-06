# LLM-Source-Detection-Framework
LLM-based multi-agent simulation framework for information propagation and source detection in social networks – Bachelor's thesis in Computer Science, University of Bari Aldo Moro.
# LLM-Based Multi-Agent Simulation Framework

Bachelor's Thesis in Computer Science – Cybersecurity

**University:** University of Bari Aldo Moro  
**Author:** Abderrahmane Cherchari  
**Supervisor:** Prof. Vita Santa Barletta  

## Project Overview

This project implements a multi-agent simulation framework for studying information propagation and source detection in social networks through partial observations.

The framework compares two propagation mechanisms:

- Probabilistic baseline.
- LLM-based propagation using Qwen3 4B Instruct through Ollama.

## Framework Architecture

The experimental network consists of:

- 10 agents.
- 14 undirected edges.
- 5 behavioral profiles.
- Two propagation mechanisms.
- Three source detection methods: topological, temporal and simulation-based.

The framework separates cascade generation, partial observation, source detection and performance evaluation.

## Project Structure

| File | Description |
|---|---|
| simulation.py | Network and probabilistic propagation |
| llm_agent.py | LLM agent, behavioral profile and memory |
| llm_simulation.py | LLM-based propagation |
| observation.py | Partial observation sampling |
| source_detection.py | Source detection algorithms |
| main.py | End-to-end framework execution |
| experiments.py | Probabilistic experiments |
| observation_rate_experiments.py | Observation rate experiments |
| paired_analysis.py | Paired experimental analysis |
| llm_experiments.py | LLM experimental campaign |
| validate_llm_behavior.py | Qualitative agent evaluation |

Additional test scripts are included.

## Experimental Datasets

All experimental datasets were generated synthetically by the framework. No external real-world social network dataset was directly used in the experiments.

The repository includes 13 original CSV files containing simulation logs, individual experimental results and aggregated metrics.

The main datasets are:

- experiments_results.csv
- observer_experiments_results.csv
- observation_rate_results.csv
- paired_observation_results.csv
- llm_behavior_validation.csv
- llm_experiments_results.csv
- llm_cascade_summary.csv

## Technologies

- Python
- NetworkX
- Pandas
- Matplotlib
- Ollama
- Qwen3 4B Instruct

## Installation

Install the required Python packages:

```bash
pip install networkx pandas matplotlib ollama
```

Install Ollama and make the model configured in the source code available locally.

## Running the Experiments

Probabilistic simulation:

```bash
python main.py
```

Probabilistic experimental campaign:

```bash
python experiments.py
```

Observation rate analysis:

```bash
python observation_rate_experiments.py
```

Paired analysis:

```bash
python paired_analysis.py
```

LLM experimental campaign:

```bash
python llm_experiments.py
```

## Reproducibility and Limitations

The probabilistic experiments use explicit random seeds.

The original experimental CSV files are preserved for reference. Running the experimental scripts may overwrite existing output files; use a separate working copy.

Historical results and current replications may differ due to changes in the observation sampling procedure. Full replication of the original LLM inference campaign has not been verified.

The framework represents a proof of concept in a controlled synthetic environment, rather than an empirical validation of human behavior.

## Keywords

Large Language Models, Multi-Agent Systems, Information Propagation, Source Detection, Social Networks, Partial Observation.
