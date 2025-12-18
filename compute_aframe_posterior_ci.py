import pathlib

import h5py
import numpy as np
import matplotlib.pyplot as plt


samples_dir = "/home/joseph/LocalProjects/inclination_angle/aframe_posterior_samples2"

# plots_dir = "/home/joseph/LocalProjects/inclination_angle/aframe_posterior_samples_plots"
plots_dir = "/home/joseph/LocalProjects/inclination_angle/viewing_angle_plots"

samples = dict()

for file in pathlib.Path(samples_dir).iterdir():
    data = h5py.File(file)
    gid = file.stem[:8]
    try:
        samples[gid] = np.rad2deg(data['posterior_samples']['inclination'])
        # test converting to viewing angle
        samples[gid] = np.min(np.stack((samples[gid], 180 - samples[gid]), axis=-1), axis=-1)
    except ValueError:
        pass
    data.close()

bound1 = 7
bound2 = 30

for gid, param in samples.items():
    prob_within_bound1 = np.sum(param < bound1) / len(param)
    prob_within_bound2 = np.sum(param < bound2) / len(param)

    
    plt.clf()
    n, _, _ = plt.hist(param, bins=50, density=True, color="black")
    plt.vlines([bound1], 0., np.max(n), colors="red", linestyles="dashed", label=f"Prob( < {bound1}) = {prob_within_bound1:.3f}")
    plt.vlines([bound2], 0., np.max(n), colors="blue", linestyles="dashed", label=f"Prob( < {bound2}) = {prob_within_bound2:.3f}")

    plt.xlim(0., 90)
    plt.legend()
    plt.xlabel(r"viewing angle")
    plt.title(gid)
    plt.savefig(f'{plots_dir}/{gid}_samples.png')

