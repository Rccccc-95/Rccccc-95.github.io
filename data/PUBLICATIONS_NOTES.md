# Publication data provenance

Reviewed 9 December 2026.

`publications.json` contains 83 deduplicated entries: the original homepage's published/accepted list, papers whose former submission records could be matched to published versions, and newly verified public work. This is a maintained bibliography, not a live Google Scholar feed or a claim that all 83 entries were independently reverified. Google Scholar's profile was inaccessible during the update; the homepage should retain a prominent link to the supplied Scholar profile for the latest complete record.

## Display conventions

- Use `yearBasis: "acceptance"` to label an entry as **Accepted YEAR**, rather than implying that year is the final journal issue year. Fourteen older entries retain the original homepage's explicitly stated acceptance year.
- Render `urlLabel` as the link label. `Scholar search` denotes a title search, not a direct publisher paper link.
- Ten `selected: true` entries, ordered by `selectedOrder`, form the author-curated homepage selection: nine papers with Chao Ren as the first-named author, plus the Nature Reviews Electrical Engineering review with Chao Ren as a verified co-first author. `firstAuthor` denotes first-named authorship; `coFirstAuthor` and `equalContributionAuthors` preserve the Nature article’s equal-contribution statement.
- Preprints remain explicitly labelled as preprints, separate from published or accepted journal articles. When a published record already exists, its arXiv manuscript is an additional `arxivUrl`/`pdfUrl`, not a duplicate publication. The secure-aggregation journal entry links to its arXiv version because its final DOI was not verified against a primary source.
- Research topics are nonexclusive: `aerospace` (aerospace and remote sensing), `quantum`, `federated`, `foundation`, `energy`, `trustworthy`, and `communications`. Power-system dynamic security assessment is classified under energy; the trustworthy topic is reserved for explicit privacy, robustness, interpretability, credibility, or adversarial-security contributions. Every entry has at least one topic.
- Corresponding authorship is tracked separately from author strings. The author line omits asterisks and author ordering is retained or corrected against the sources below. Older entries retain author initials where the original homepage was the available source.
- `unverified-submissions.json` is an internal migration inventory. **Do not publish or render it as a publication list.** It contains original submission claims with no independently verified outcome.

## Corrections and additions

- **Advances and Open Challenges in Federated Foundation Models**: corrected complete author list. Online publication 18 March 2025; final volume 28 has a 2026 issue year. DOI: https://doi.org/10.1109/COMST.2025.3552524. Author list: https://arxiv.org/abs/2404.15381.
- **QFEVAL**: replaced the draft title ending "Efficient Dynamic Security Assessment in Smart Grids" and draft author order with the published title ending "Dynamic Security Assessment in Cyber-Physical Systems" and published order. https://doi.org/10.1109/JSAC.2025.3574588.
- **Toward Quantum Federated Learning**: final title uses "Toward"; corrected author order. https://ieeexplore.ieee.org/document/10988887.
- **Efficient Heterogeneity-Aware Federated Active Data Selection**: restored Xiaoli Tang and correct complete ordering. https://proceedings.mlr.press/v267/tang25i.html.
- **Federated Model Heterogeneous Matryoshka Representation Learning**: restored Xiaoguang Liu and Xiaoxiao Li. https://proceedings.neurips.cc/paper_files/paper/2024/hash/7a9ee756fb71d401bcb5230db02c11db-Abstract-Conference.html.
- **Dual Calibration-based Personalised Federated Learning**: restored Run Tang and correct ordering. https://ijcai.org/proceedings/2024/551.
- **pFedES**: appears under the original 2024 heading but is an AAAI 2025 paper; restored complete author list. https://github.com/LipingYi/pFedES.
- **Enhancing Dynamic Security Assessment in Smart Grids Through Quantum Federated Learning**: original accepted 2024; final TASE volume 23, 3255–3267 is 2026. https://doi.org/10.1109/TASE.2024.3486070.
- **ESQFL**: restored "Voltage" to the final title and corrected author order. https://ieeexplore.ieee.org/document/10734228.
- **Achieving 500X Acceleration**: original accepted 2023; final publication is 2024. https://www.ieee-jas.com/article/doi/10.1109/JAS.2023.124053.
- **SecFedSA** and **QFDSA**: original accepted 2023; final issue year is 2024. https://doi.org/10.1109/JIOT.2023.3308170; https://doi.org/10.1109/JIOT.2023.3321793.
- **On Credibility of Adversarial Examples**: corrected original typo "Cbluwibility" and used 2024 issue year. Bibliography: https://dblp.org/pid/02/4647-6.html.
- **ADMM-Based Adversarial False Data Injection Attacks**: corrected full authors; final issue year 2026, online 2025. https://ieeexplore.ieee.org/abstract/document/11147124.
- **GBS-Assisted Quantum Unsupervised Machine Learning**: original submitted to Science Advances; published in **Research** 8:1006, 2025. Do not label as Science Advances. https://spj.science.org/doi/10.34133/research.1006; https://research.polyu.edu.hk/en/publications/gbs-assisted-quantum-unsupervised-machine-learning-on-a-universal/.
- **Towards Explainable Quantum AI**: original VIS submission; published in IEEE TVCG 32(6), 4840–4850, 2026, with corrected author list. https://doi.org/10.1109/TVCG.2026.3694424; https://arxiv.org/abs/2512.14181.
- **Coding-Enforced Robust Secure Aggregation**: matches original Secure Cooperative Gradient Coding draft by the same five authors; final title/JSAC 2026 publication verified on https://www.kth.se/profile/mingx/publications/?l=en. Public manuscript: https://arxiv.org/abs/2507.07565.
- **FedCLD**: original TSG submission; published in **IEEE Internet of Things Journal**, 13(4), 6601–6612 (2026). https://cs.gzu.edu.cn/_t2870/2026/0331/c16257a266803/page.htm; https://doi.org/10.1109/JIOT.2025.3636270.
- **Fluid Antenna Systems**: original JSAC submission; published in **IEEE Transactions on Communications**, 74, 9970–9984 (2026), with corrected author order. https://cordis.europa.eu/project/id/101072375/results; https://doi.org/10.1109/TCOMM.2026.3698822.
- **Learning Redundancy-Aware Representations**: revised title replaces original "Redundancy-free" draft and fixes Zhonghao Lyu's name. WCNC 2026. https://scholars.hsu.edu.hk/en/publications/learning-redundancy-aware-representations-for-robust-multi-modal-/.
- **SAR foundation models: a comprehensive review of data, models, and applications**: new 2026 publication. https://link.springer.com/article/10.1007/s11432-026-5040-3.
- **RingMoClaw**: September 2026 public preprint, now matched to the published IEEE TGRS version; the arXiv version remains linked. https://arxiv.org/abs/2609.00814; https://doi.org/10.1109/TGRS.2026.3734082.

## Selected papers and verified figures


**Understanding Discrepancy** was corrected from accepted 2023 to final issue 2024: CSEE Journal of Power and Energy Systems 10(1), 427–431. Full authors: Chao Ren, Han Yu, Yan Xu and Zhao Yang Dong. Primary source: https://www.sciopen.com/article/10.17775/CSEEJPES.2023.00230; original PDF: https://www.sciopen.com/local/article_pdf/10.17775/CSEEJPES.2023.00230.pdf.

## December 2026 additions

- **Quantum computing for smart grid**: Nature Reviews Electrical Engineering 3(7), 406–420 (2026), online 21 May 2026. The publisher explicitly states that Fanfan Lin, Zeheng Wang, Chao Ren and Xinze Li contributed equally. DOI/title/authors/issue checked against the publisher HTML and Monash institutional record: https://www.nature.com/articles/s44287-026-00295-6; https://research.monash.edu/en/publications/quantum-computing-for-smart-grid/.
- **Conflict-averse federated multi-task learning for power system stability assessment**: Applied Energy 423, 128363 (15 November 2026). https://www.sciencedirect.com/science/article/pii/S0306261926010172.
- **Enhancing credibility of transient stability assessment under stochastic operation modes in power systems: An incremental dataset recognition approach**: Electric Power Systems Research 253, 112435 (2026). https://www.sciencedirect.com/science/article/pii/S0378779625010223.
- **An Efficient GPU-Based Halpern Accelerating Algorithm for Large-Scale DC Optimal Power Flow**: IEEE Transactions on Power Systems 41(3), 2187–2204 (May 2026), author list and final citation verified in the institutional manuscript record: https://ira.lib.polyu.edu.hk/handle/10397/117738.
- **A Generic Scene-Dependent Credibility Evaluation Framework**: updated the prior 2025 listing to final IEEE Transactions on Power Systems 41(1), 773–776 (2026), restored full authors and DOI 10.1109/TPWRS.2025.3633106. KTH institutional author record: https://kth.diva-portal.org/smash/person.jsf?pid=authority-person%3A114525.

Ten additional arXiv records were verified against primary arXiv records or the primary arXiv search index. Dates below use initial preprint publication, not the last revision date.

| Paper | arXiv | First posted |
| --- | --- | --- |
| Generative AI-enabled Quantum Computing Networks and Intelligent Resource Allocation | https://arxiv.org/abs/2401.07120 | 13 January 2024 |
| pFedMoE: Data-Level Personalization with Mixture of Experts for Model-Heterogeneous Personalized Federated Learning | https://arxiv.org/abs/2402.01350 | 2 February 2024 |
| pFedAFM: Adaptive Feature Mixture for Batch-Level Personalization in Heterogeneous Federated Learning | https://arxiv.org/abs/2404.17847 | 27 April 2024 |
| Federated Graph Learning with Adaptive Importance-based Sampling | https://arxiv.org/abs/2409.14655 | 23 September 2024 |
| Heterogeneity-Aware Client Sampling for Optimal and Efficient Federated Learning | https://arxiv.org/abs/2505.11304 | 16 May 2025 |
| Orbit-Planner: Towards Latent World Models for On-Orbit Obstacle Avoidance of Satellite Agents | https://arxiv.org/abs/2608.16651 | 17 August 2026 |
| PDA++: Field-Aligned Planning and Scene-Adaptive Insertion in Remote Sensing | https://arxiv.org/abs/2609.18329 | 16 September 2026 |
| RSure-Agent: Reliable Use of Tool Observations for Remote Sensing Agents | https://arxiv.org/abs/2610.04836 | 4 October 2026 |
| DisasterAgent: An Evidence-Driven Agent for Verifiable Disaster Report Generation From Remote Sensing Imagery | https://arxiv.org/abs/2611.13776 | 10 November 2026 |
| Dual-Space Discrepancy Sampling for Explainable Federated Active Learning | https://arxiv.org/abs/2612.09536 | 6 December 2026 |

The last record’s arXiv comments state “Accepted by AAAI-27”. It is retained under its 2026 preprint date with the acceptance noted, not represented as a completed 2027 proceedings publication. pFedMoE is explicitly the arXiv version whose author list contains Chao Ren; do not substitute a later journal version with a different author list. PDA++ is described as an extended journal manuscript, not a verified accepted journal publication.

Added arXiv links to ten existing records: Cooperative Gradient Coding (2507.05230), Coding-Enforced Robust Secure Aggregation (2507.07565), Computation-Resource-Efficient Task-Oriented Communications (2507.07422), Ten Challenging Problems in Federated Foundation Models (2502.12176), Fairness-Aware Multi-Server Federated Learning (2403.09153), Advances and Open Challenges (2404.15381), Matryoshka Representation Learning (2406.00488), Toward Quantum Federated Learning (2306.09912), Towards Explainable Quantum AI (2512.14181), and RingMoClaw (2609.00814).

Three additional aerospace journal records were checked against IEEE-deposited Crossref metadata, including Chao Ren’s exact ORCID 0000-0001-9096-8792 and Chinese Academy of Sciences affiliation:

- **UniEarth: A Unified Foundation Model for Remote Sensing Image Generation and Understanding**, IEEE TGRS 64, article 4707619 (2026): https://doi.org/10.1109/TGRS.2026.3725838; publisher https://ieeexplore.ieee.org/document/11661769/.
- **PhysOS-Bench: A Physics-Aware Benchmark for Optical–SAR Translation With Foundation Models**, IEEE JSTARS 19, 37213–37234 (2026): https://doi.org/10.1109/JSTARS.2026.3746285; publisher https://ieeexplore.ieee.org/document/11746002/.
- **RingMoClaw: An Experience-Inspired Multiagent Framework for Self-Evolving Research in Remote Sensing**, IEEE TGRS 64, article 5646019 (2026): https://doi.org/10.1109/TGRS.2026.3734082; publisher https://ieeexplore.ieee.org/document/11693062/. Updated the existing preprint record instead of adding a duplicate.

The uploaded CV supplies draft titles and historical submission statuses. Submitted manuscripts without a publicly verifiable author/title match were not promoted into published records. In particular, pFedLoRA’s public author list omits Chao Ren; GenMQD and the quantum encoding/SPSA draft titles were not independently attributed to public publications. RSure-Agent’s latest arXiv v2 HTML (23 October 2026) was retrieved directly and confirms Chao Ren as a coauthor; the latest verified author list is used.

Identity disambiguation: Chao Ren, ORCID 0000-0001-9096-8792, DBLP Chao Ren 0006. Do not mix in Sichuan University image-restoration author Chao Ren or University of Science and Technology Beijing author Chao Ren.


## Author-curated representative publications

The homepage follows the author’s updated ten-paper selection: COMST; QFEVAL (JSAC); Quantum computing for smart grid (Nature Reviews Electrical Engineering); interpretable deep learning via tree regularization (TPWRS); GAN-based assessment with missing data (TPWRS); Toward Quantum Federated Learning (TNNLS); transfer learning for unlearned faults (TPWRS); adversarial vulnerability and robustness (TSG); quantum federated dynamic security assessment (TASE); and temporal-adaptive hybrid randomized learning (TII). The tree-regularized interpretable deep-learning paper replaces ESQFL at the author’s request. The original GAN paper remains in its existing position. ESQFL remains in the complete bibliography of 83 unique records. QFEVAL now uses a figure from the supplied article PDF; all ten homepage papers have sourced thumbnails. The tree-regularization paper now uses Fig. 2 from page 4 of the author-supplied manuscript.

Final titles, complete author names and ordering, DOI, volumes, issues and pages for eight IEEE selections were rechecked against IEEE-deposited Crossref records. All selected papers link directly to publisher/DOI pages rather than title searches. The Nature co-first authorship statement remains unchanged. The following four older records were upgraded from abbreviated original-homepage entries:

- **A Fully Data-Driven Method Based on Generative Adversarial Networks for Power System Dynamic Security Assessment With Missing Data**: Chao Ren and Yan Xu, IEEE Transactions on Power Systems 34(6), 5044–5052 (November 2019). DOI https://doi.org/10.1109/TPWRS.2019.2922671; publisher https://ieeexplore.ieee.org/document/8736295/; metadata https://api.crossref.org/works/10.1109/TPWRS.2019.2922671.
- **Transfer Learning-Based Power System Online Dynamic Security Assessment: Using One Model to Assess Many Unlearned Faults**: Chao Ren and Yan Xu, IEEE Transactions on Power Systems 35(1), 821–824 (January 2020), following online publication in 2019. DOI https://doi.org/10.1109/TPWRS.2019.2947781. Final issue confirmed by the official NTU Centre for System Intelligence and Efficiency bibliography: https://www.ntu.edu.sg/csie/research-capabilities/publications.
- **Vulnerability Analysis, Robustness Verification, and Mitigation Strategy for Machine Learning-Based Power System Stability Assessment Model Under Adversarial Examples**: corrected final title and six full author names. IEEE Transactions on Smart Grid 13(2), 1622–1632 (March 2022), following online publication in 2021; removed the former acceptance-only status. DOI https://doi.org/10.1109/TSG.2021.3133604. Primary institutional record: https://research.monash.edu/en/publications/vulnerability-analysis-robustness-verification-and-mitigation-str/; metadata https://api.crossref.org/works/10.1109/TSG.2021.3133604.
- **A Hybrid Randomized Learning System for Temporal-Adaptive Voltage Stability Assessment of Power Systems**: Chao Ren, Yan Xu, Yuchen Zhang and Rui Zhang, IEEE Transactions on Industrial Informatics 16(6), 3672–3684 (June 2020), following online publication in 2019. DOI https://doi.org/10.1109/TII.2019.2940098; metadata https://api.crossref.org/works/10.1109/TII.2019.2940098; coauthor institutional record https://research.unsw.edu.au/people/dr-ruirachel-zhang/publications.

The final issue years for COMST (2026) and TASE (2026) remain in use alongside bilingual online-publication-year notes. Time-sensitive impact factors and citation totals supplied in historical source material are not presented as current metrics.


**Tree-regularized interpretable deep learning**: Chao Ren, Yan Xu and Rui Zhang, IEEE Transactions on Power Systems 37(5), 3359–3369 (September 2022), following online publication on 10 December 2021. Removed the former acceptance-only year and restored full author names. DOI https://doi.org/10.1109/TPWRS.2021.3133611; publisher https://ieeexplore.ieee.org/document/9645069/; metadata https://api.crossref.org/works/10.1109/TPWRS.2021.3133611.


## Journal metrics update, 9 December 2026

All 35 journal venues have 2025 Journal Impact Factors in `journal-metrics.json`, with 2026 JCR release dates and source links. 24 IEEE venues were checked against the official December 2026 IEEE title list, including its data-year footnote and the JIF column (not five-year JIF or CiteScore). Other sources are publisher metric pages and explicitly identified institutional JCR records. 32 venues have verified category-level or source-reported JCR quartiles; three remain unverified, as detailed in README. No quartile is assumed to cover every subject category when the source gives only a summary. The values describe journals and are not included in individual-paper BibTeX citations.


## Authorship filters, 18 December 2026

The archive counts first and co-first authors together. Confirmed corresponding author records can overlap this group. All remaining records are grouped under Other author. A missing role flag does not rule out an unrecorded contribution.

- Orbit-Planner lists Chao Ren as corresponding author in the [manuscript](https://arxiv.org/abs/2608.16651) and marks his name on the [project page](https://zhijianli2003.github.io/Orbit_Planner/).
- The original bibliography explicitly identified corresponding authors for the 2024 ICC paper on quantum federated learning, the 2022 ISGT Asia paper on the Gramian angular field transform, and the 2022 PESGM paper on AdaBoost.
- The author confirmed the corresponding author designation for the 2019 PESGM paper on incomplete PMU measurements.
- The [publisher's correspondence section](https://link.springer.com/article/10.1186/s41601-018-0091-3) confirms Chao Ren as corresponding author on the 2018 paper on the accuracy–speed tradeoff.
