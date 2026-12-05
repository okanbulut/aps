"""Weighted survey estimates for PIAAC Cycle 2 (Fay BRR, 80 replicates, k = 0.3)."""
import numpy as np
import pandas as pd

FAY_K = 0.3
WEIGHT = "SPFWT0"
REPS = [f"SPFWT{i}" for i in range(1, 81)]
PROBS = [f"APS_K4_CPROB{i}" for i in range(1, 5)]


def _weights(df: pd.DataFrame) -> np.ndarray:
    """n x 81 matrix: full-sample weight then the 80 replicate weights."""
    return df[[WEIGHT] + REPS].to_numpy(dtype=float)


def fay_variance(full: np.ndarray, reps: np.ndarray, k: float = FAY_K) -> np.ndarray:
    """Sampling variance from replicate estimates (reps: R x ...)."""
    r = reps.shape[0]
    return ((reps - full) ** 2).sum(axis=0) / (r * (1 - k) ** 2)


def weighted_share(df: pd.DataFrame, prob_cols=PROBS, k: float = FAY_K):
    """Posterior-weighted profile shares and their standard errors.

    Returns (share, se) arrays of length len(prob_cols)."""
    w = _weights(df)                              # n x 81
    p = df[prob_cols].to_numpy(dtype=float)       # n x K
    est = (w.T @ p) / w.sum(axis=0)[:, None]      # 81 x K
    return est[0], np.sqrt(fay_variance(est[0], est[1:], k))


def pv_mean(df: pd.DataFrame, pv_cols, weight_by=None, k: float = FAY_K):
    """Mean of plausible values with Rubin's rules.

    weight_by: optional n-vector multiplying the survey weights (e.g. a posterior probability)."""
    w = _weights(df)
    if weight_by is not None:
        w = w * np.asarray(weight_by, dtype=float)[:, None]
    x = df[pv_cols].to_numpy(dtype=float)         # n x M
    est = (w.T @ x) / w.sum(axis=0)[:, None]      # 81 x M
    full = est[0]
    samp = fay_variance(full, est[1:], k).mean()
    m = len(pv_cols)
    between = full.var(ddof=1)
    return float(full.mean()), float(np.sqrt(samp + (1 + 1 / m) * between))
