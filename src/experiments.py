"""Two-sided tests and planning for independent user-level binary outcomes."""
from math import ceil, hypot, sqrt
from statistics import NormalDist

from scipy.stats import binomtest, fisher_exact

NORMAL = NormalDist()


def users_per_arm(control, treatment, power=.8):
    if not (0 < control < 1 and 0 < treatment < 1 and control != treatment and .5 < power < 1):
        raise ValueError("Choose distinct rates inside (0, 1) and power above 0.5")
    pooled = (control + treatment) / 2
    noise = NORMAL.inv_cdf(.975) * sqrt(2 * pooled * (1 - pooled))
    alternative = NORMAL.inv_cdf(power) * sqrt(control*(1-control) + treatment*(1-treatment))
    return ceil(((noise + alternative) / (treatment - control)) ** 2)


def wilson(successes, total):
    p = successes / total
    z = NORMAL.inv_cdf(.975)
    scale = 1 + z*z/total
    center = (p + z*z/(2*total)) / scale
    half = z * sqrt(p*(1-p)/total + z*z/(4*total*total)) / scale
    return center - half, center + half


def compare(n_a, a, n_b, b):
    if any(type(x) is not int for x in (n_a, a, n_b, b)) or not (n_a > 0 and n_b > 0 and 0 <= a <= n_a and 0 <= b <= n_b):
        raise ValueError("Enter integer successes within each arm's assigned user count")
    pa, pb = a/n_a, b/n_b
    diff = pb - pa
    la, ua = wilson(a, n_a)
    lb, ub = wilson(b, n_b)
    return dict(difference=diff, lift=diff/pa if pa else None,
                lower=diff-hypot(pb-lb, ua-pa), upper=diff+hypot(ub-pb, pa-la),
                p=float(fisher_exact([[b,n_b-b],[a,n_a-a]]).pvalue),
                srm_p=float(binomtest(n_a,n_a+n_b,.5).pvalue))
