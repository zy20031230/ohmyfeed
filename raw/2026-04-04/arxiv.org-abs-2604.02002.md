---
title: "How and why does deep ensemble coupled with transfer learning increase performance in bipolar disorder and schizophrenia classification?"
url: https://arxiv.org/abs/2604.02002
source_url: https://papers.cool/arxiv/cs.AI
source_type: arxiv
fetched_at: 2026-04-04T09:09:41.227539+00:00
note: "每天从 cs.AI 最新论文中挑选 10 篇最符合用户兴趣的内容（AI/LLM/Agent/Safety/RLHF）"
---

# How and why does deep ensemble coupled with transfer learning increase performance in bipolar disorder and schizophrenia classification?

**Authors**: Sara Petiton, Antoine Grigis, Benoit Dufumier, Edouard Duchesnay
**Categories**: cs.AI

## Abstract

Transfer learning (TL) and deep ensemble learning (DE) have recently been shown to outperform simple machine learning in classifying psychiatric disorders. However, there is still a lack of understanding as to why that is. This paper aims to understand how and why DE and TL reduce the variability of single-subject classification models in bipolar disorder (BD) and schizophrenia (SCZ). To this end, we investigated the training stability of TL and DE models. For the two classification tasks under consideration, we compared the results of multiple trainings with the same backbone but with different initializations. In this way, we take into account the epistemic uncertainty associated with the uncertainty in the estimation of the model parameters. It has been shown that the performance of classifiers can be significantly improved by using TL with DE. Based on these results, we investigate i) how many models are needed to benefit from the performance improvement of DE when classifying BD and SCZ from healthy controls, and ii) how TL induces better generalization, with and without DE. In the first case, we show that DE reaches a plateau when 10 models are included in the ensemble. In the second case, we find that using a pre-trained model constrains TL models with the same pre-training to stay in the same basin of the loss function. This is not the case for DL models with randomly initialized weights.

**PDF**: https://arxiv.org/pdf/2604.02002v1

## Outlinks

- https://arxiv.org/pdf/2604.02002v1
