#!/usr/bin/env python3
"""
Quick utility to inspect initial camera RGB and projected hand trajectory.

Usage:
    python manipulation/visualize_hand_traj.py \
        --log_dir output/<gapart_id>
"""

import argparse
import json
import os

import imageio
import matplotlib.pyplot as plt
import numpy as np


def load_assets(log_dir):
    img_path = os.path.join(log_dir, "initial_rgb.png")
    traj_path = os.path.join(log_dir, "hand_traj_cam.npy")
    meta_path = os.path.join(log_dir, "camera_meta.json")
    if not os.path.exists(img_path):
        raise FileNotFoundError(f"initial_rgb.png not found in {log_dir}")
    if not os.path.exists(traj_path):
        raise FileNotFoundError(f"hand_traj_cam.npy not found in {log_dir}")
    if not os.path.exists(meta_path):
        raise FileNotFoundError(f"camera_meta.json not found in {log_dir}")
    image = imageio.imread(img_path)
    traj = np.load(traj_path)
    if traj.ndim == 1:
        traj = traj.reshape(-1, 3)
    with open(meta_path, "r") as f:
        meta = json.load(f)
    return image, traj, meta


def project_points(points, meta):
    width = meta["width"]
    height = meta["height"]
    fx = meta["fx"]
    fy = meta["fy"]
    cx = meta["cx"]
    cy = meta["cy"]

    pixels = []
    for px, py, pz in points:
        if pz <= 1e-6:
            continue
        u = fx * (px / pz) + cx
        v = fy * (-py / pz) + cy
        pixels.append([u, v])
    return np.array(pixels), width, height


def main(args):
    image, traj, meta = load_assets(args.log_dir)
    pixels, width, height = project_points(traj, meta)

    fig = plt.figure(figsize=(10, 5))
    ax_img = fig.add_subplot(1, 2, 1)
    ax_img.imshow(image)
    if pixels.size > 0:
        ax_img.scatter(pixels[:, 0], pixels[:, 1], c="r", s=10)
    ax_img.set_title("Initial RGB with projected trajectory")
    ax_img.set_xlim(0, width)
    ax_img.set_ylim(height, 0)

    ax_3d = fig.add_subplot(1, 2, 2, projection="3d")
    ax_3d.plot(traj[:, 0], traj[:, 1], traj[:, 2], marker="o")
    ax_3d.set_xlabel("X_cam")
    ax_3d.set_ylabel("Y_cam")
    ax_3d.set_zlabel("Z_cam")
    ax_3d.set_title("Hand trajectory in camera frame")

    plt.tight_layout()
    if args.output:
        plt.savefig(args.output, dpi=200)
        print(f"Saved visualization to {args.output}")
    else:
        plt.show()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Visualize initial RGB and camera-frame hand trajectory.")
    parser.add_argument("--log_dir", required=True, help="Directory containing initial_rgb.png, hand_traj_cam.npy, and camera_meta.json")
    parser.add_argument("--output", help="Optional path to save the rendered figure instead of showing it")
    args = parser.parse_args()
    main(args)
