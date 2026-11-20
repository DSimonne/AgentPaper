---
name: bcdi-alien-clustering
description: Remove a neighbouring Bragg peak or aliens from BCDI data before phasing with DBSCAN (E. Bellec's alienclustering). Use when frames hold a second peak, the peak is off-centre, or phasing fails with a large peak-centre offset.
---

# Alien clustering (E. Bellec, github.com/ewbellec/alienclustering)

**Detect**: projections of the PyNX input; peak maximum vs centre of mass tens of voxels apart, or two spots, means a second peak (the COM then centres neither).

**Steps**
1. Cluster the raw frames: hot pixels out, values < 1 to 0, log scale to 0-1, threshold 0.3, DBSCAN `eps=sqrt(2)`, `min_samples=8`.
2. Which peak is the particle: ask the user or decide from the series, never assume; print the clusters and the choice.
3. Centre the rocking window on the kept cluster's COM (not on the whole-frame rocking curve).
4. Clusters of the preprocessed array nearer the other peak go to the alien mask, dilated by 3 voxels, merged with the PyNX mask; zero overlap with the kept cluster. Never mask the kept peak's own fringes.
5. Look at the figure before phasing; put the overrides in the scan list.

Run on CPU jobs, never the login node. Centring alone may not make a scan solvable: a support from another scan of the same particle (with its detector geometry) may be needed.
