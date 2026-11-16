---
name: bcdi-alien-clustering
description: Remove a neighbouring particle's Bragg peak or other aliens from BCDI data before phasing, using DBSCAN clustering (E. Bellec's alienclustering). Use when a scan's frames contain a second peak, when the Bragg peak is off-centre after preprocessing, or when phase retrieval fails with a large offset between the peak maximum and the array centre.
---

# BCDI alien clustering

Source method: E. Bellec, `alienclustering` (github.com/ewbellec/alienclustering), Bellec et al., J. Synchrotron Rad. 33, 448 (2026). The original notebook selects clusters by hand with a widget; the agent's `preprocess_clustered.py` does the same steps without a widget.

## When
Check first: plot the projections of the PyNX input and compare the peak maximum with the centre of mass (`max_offset` in the chemistry notebooks). Tens of voxels between them, or two bright spots, means a second peak. The centre-of-mass reference voxel then falls between the two peaks, so neither is centred.

## Steps
1. Cluster the **raw** frames: remove hot pixels, set values below 1 to 0, log rescale to 0–1, threshold (0.3), DBSCAN with `eps=sqrt(2)`, `min_samples=8`.
2. Decide which peak is the particle **per scan set, from the user or the series**: it must not be assumed. Print the clusters and state the choice.
3. Use the kept cluster's centre of mass as the reference voxel and centre the rocking window on it. Do not use the rocking curve summed over the whole frame, since it includes the other peak.
4. Cluster the preprocessed array, assign clusters nearer the other peak than the kept one to the alien mask, dilate by 3 voxels and merge with the PyNX mask. Check the mask has zero overlap with the kept cluster.
5. Look at the saved figure before phasing.

## Run
`python preprocess_clustered.py <folder> <scan> <particle> --keep low_x --threshold 0.3` through `cpu_python.slurm`, never on the login node. It writes the input, the merged mask, `alien_cluster_mask.npz`, `preprocess_overrides.json` and a figure in `PROCESSED_DATA/Claude/alien_clustering/`. Put the same overrides in the scan list so the campaign does not preprocess again.

## Limits
Centring does not make a scan solvable by itself: the first scans of a twinned particle still failed from a free support (mode weight 0.62–0.81) and needed a support from a later scan of the same particle (`make_geom_support.py`, which accounts for a different detector distance).
Clusters of the kept peak's own fringes must stay in the data. Mask only what belongs to the other peak.
