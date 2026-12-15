# Beamer Skill Examples

All slide decks in this directory were created and validated with the **Beamer Skill** (`beamer/scripts/validate.py --compile`).

To keep the repository lightweight and respect publisher copyrights, original paper PDFs are **not** redistributed here. Use the references below to obtain each source paper.

## Included Decks

| Deck | Topic | Source Paper |
|------|-------|--------------|
| `zkagent_slides.tex` / `.pdf` | Verifiable agent execution via one-shot complete LLM inference proof | L. Wang, H. Lou, Y. Yu, Y. Hu, *"zkAgent: Verifiable Agent Execution via One-Shot Complete LLM Inference Proof"*, Shanghai Jiao Tong University (2025). |
| `linear_time_permutation_check_group_meeting.tex` / `.pdf` | Linear-time & near-linear permutation checks (BiPerm, MulPerm) | B. Bünz, J. Chen, Z. DeStefano, *"Linear\*-Time Permutation Check"*, New York University (2025). |
| `slides.tex` / `.pdf` | TWIST1⁺ FAP⁺ fibroblasts in Crohn's disease intestinal fibrosis | Y. Zhang, J. Wang, H. Sun, et al., *"TWIST1⁺FAP⁺ fibroblasts in the pathogenesis of intestinal fibrosis in Crohn's disease"*, *Journal of Clinical Investigation*, 2024;134(18):e179472. DOI: [10.1172/JCI179472](https://doi.org/10.1172/JCI179472) |
| `slides_EP.tex` / `.pdf` | Clinical outcomes of endoscopic papillectomy | E. Iwasaki, H. Kawashima, Y. Takada, et al., *"Clinical outcomes of endoscopic papillectomy for ampullary adenoma and adenocarcinoma: a multicenter retrospective study in Japan"*, *Gastrointestinal Endoscopy*, 2025. |

## Figure Attribution (`figures/`)

The images `figures/fig1-img0.png` through `figures/fig7-img0.png` used by `slides.tex` are extracted from Zhang et al., *Journal of Clinical Investigation* (2024;134(18):e179472, [DOI: 10.1172/JCI179472](https://doi.org/10.1172/JCI179472)), published as an Open Access article under the Creative Commons Attribution 4.0 International License (CC BY 4.0).

## Recompiling & Validating

From the repository root:

```bash
python3 beamer/scripts/validate.py example/zkagent_slides.tex --compile
python3 beamer/scripts/validate.py example/linear_time_permutation_check_group_meeting.tex --compile
python3 beamer/scripts/validate.py example/slides.tex --compile
python3 beamer/scripts/validate.py example/slides_EP.tex --compile
```
