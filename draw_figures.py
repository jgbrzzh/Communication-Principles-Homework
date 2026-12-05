"""Generate the small set of referenced problem figures."""
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "docs" / "assets"
SOURCE = ROOT.parent
BLUE = "#175b73"
ORANGE = "#a34722"

plt.rcParams.update({
    "font.sans-serif": ["Microsoft YaHei", "DejaVu Sans"],
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.unicode_minus": False,
    "font.size": 12,
})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(ASSETS / (name + ".png"), dpi=145, bbox_inches="tight")
    plt.close(fig)


def crop_source_figures():
    pages = {
        ("第三章作业.pdf", 2): {
            "p3-1": (0.130, 0.184, 0.554, 0.338),
            "p3-2": (0.595, 0.192, 0.860, 0.338),
            "p3-4": (0.460, 0.652, 0.884, 0.785),
        },
        ("作业6-7.pdf", 3): {
            "p6-5": (0.250, 0.385, 0.778, 0.602),
            "p6-6": (0.285, 0.649, 0.648, 0.785),
        },
    }
    with TemporaryDirectory() as scratch:
        for (filename, page), figures in pages.items():
            prefix = Path(scratch) / "source"
            run(["pdftoppm", "-f", str(page), "-l", str(page), "-r", "215",
                 "-png", "-singlefile", str(SOURCE / filename), str(prefix)], check=True)
            with Image.open(prefix.with_suffix(".png")) as scan:
                for name, (left, top, right, bottom) in figures.items():
                    coords = (int(left * scan.width), int(top * scan.height),
                              int(right * scan.width), int(bottom * scan.height))
                    scan.crop(coords).save(ASSETS / (name + ".png"), optimize=True)


def correlation_and_fdm():
    fig, ax = plt.subplots(figsize=(7, 2.0))
    t = np.linspace(-1.24, 1.24, 1000)
    envelope = np.maximum(0, 1 - abs(t)) / 2
    ax.plot(t, envelope * np.cos(6 * np.pi * t), color=BLUE, lw=2)
    ax.plot(t, envelope, "--", t, -envelope, "--", color=ORANGE, lw=1)
    ax.axhline(0, color="#a2a9ae", lw=0.7)
    ax.set(xlabel="时延 τ (s)", ylabel="自相关", xticks=[-1, 0, 1],
           yticks=[-0.5, 0, 0.5])
    save(fig, "3-6")

    fig, axs = plt.subplots(2, figsize=(8, 2.6))
    groups = [
        (60, 4, 12, "一级 · 基群", [60, 72, 84, 96, 108]),
        (312, 48, 5, "二级 · 超群", list(range(312, 553, 48))),
    ]
    for ax, (start, width, count, label, ticks) in zip(axs, groups):
        for i in range(count):
            ax.barh(0, width, left=start + width * i, height=0.55,
                    color=[BLUE, "#448ca1"][i % 2], edgecolor="white")
        ax.set(xlim=(start - width / 6, start + count * width + width / 6),
               xticks=ticks, yticks=[], title=label)
        ax.spines["left"].set_visible(False)
    axs[-1].set_xlabel("频率 (kHz)")
    save(fig, "5-17")


def timeline(bits, labels, height):
    fig, axs = plt.subplots(len(labels), 1, figsize=(8.7, height), sharex=True)
    for ax, label in zip(axs, labels):
        for edge in range(len(bits) + 1):
            ax.axvline(edge, lw=0.7, ls=":", color="#9aa8af")
        ax.axhline(0, color="#adb7bc", lw=0.55)
        ax.set(ylabel=label, yticks=[], xlim=(0, len(bits)))
    axs[-1].set(xticks=range(len(bits) + 1), xlabel="时间 / 码元间隔")
    for i, bit in enumerate(bits):
        axs[0].text(i + 0.5, 1.02, bit, transform=axs[0].get_xaxis_transform(),
                    ha="center", va="bottom")
    return fig, axs


def step(ax, values):
    ax.stairs(values, range(len(values) + 1), baseline=None, color=BLUE, lw=1.8)
    ax.set_ylim(-1.25, 1.25)


def carrier(ax, cycles, phases, amplitudes=None, mix=False):
    if amplitudes is None:
        amplitudes = np.ones(len(cycles))
    local = np.linspace(0, 1, 201)
    for i, (cycle, phase, amplitude) in enumerate(zip(cycles, phases, amplitudes)):
        reference = 2 * np.pi * cycle * local
        wave = amplitude * np.cos(reference + np.deg2rad(phase))
        if mix:
            wave *= 2 * np.cos(reference)
        ax.plot(i + local, wave, color=BLUE, lw=1.4)


def line_codes():
    bits = "1011000000000101"
    fig, axs = timeline(bits, ["AMI", r"HDB$_3$"], 2.9)
    step(axs[0], [1, 0, -1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, 0, 1])
    step(axs[1], [1, 0, -1, 1, 0, 0, 0, 1, -1, 0, 0, -1, 0, 1, 0, -1])
    for slot, level, label in [(8, 0.63, "+V"), (9, -0.65, "−B"), (12, -0.65, "−V")]:
        axs[1].text(slot - 0.5, level, label, ha="center", va="center", color=ORANGE)
    save(fig, "6-7")


def fsk():
    bits = "1011001"
    fig, axs = timeline(bits, ["选频 (kHz)", "2FSK"], 2.6)
    axs[0].stairs([6 if b == "1" else 4 for b in bits], range(8), color=ORANGE, baseline=None)
    axs[0].set(ylim=(3, 7), yticks=[4, 6])
    carrier(axs[1], [3 if b == "1" else 2 for b in bits], [0] * len(bits))
    save(fig, "7-2-wave")

    fig, ax = plt.subplots(figsize=(7.4, 2.5))
    f = np.linspace(0, 10, 1201)
    p4 = np.sinc((f - 4) / 2)**2
    p6 = np.sinc((f - 6) / 2)**2
    ax.plot(f, p4, "--", f, p6, "--", lw=1, color="#84989f")
    ax.plot(f, p4 + p6, color=BLUE, lw=1.7)
    for fc in (4, 6):
        ax.annotate("", xy=(fc, 1.55), xytext=(fc, 0),
                    arrowprops={"arrowstyle": "->", "color": ORANGE, "lw": 1.7})
    ax.set(xlabel="正频率 (kHz)", ylabel="PSD 示意", xlim=(0, 10),
           ylim=(0, 1.65), xticks=(0, 2, 4, 6, 8, 10), yticks=[])
    save(fig, "7-2-spectrum")


def psk():
    bits = "0100110"
    levels = [2 * int(b) - 1 for b in bits]
    cycles = [2] * len(bits)
    phases = [0] * len(bits)
    fig, axs = timeline(bits, ["双极性 NRZ", "载波", "2PSK / 带通后",
                               "混频输出", "基带与抽样", "判决输出"], 5.9)
    step(axs[0], levels)
    carrier(axs[1], cycles, phases)
    carrier(axs[2], cycles, phases, levels)
    carrier(axs[3], cycles, phases, levels, mix=True)
    step(axs[4], levels)
    axs[4].scatter(np.arange(len(bits)) + 0.5, levels, color=ORANGE, s=20, zorder=5)
    step(axs[5], [int(bit) for bit in bits])
    axs[5].set_ylim(-0.25, 1.25)
    save(fig, "7-4")

    fig, ax = plt.subplots(figsize=(8, 1.5))
    ax.axis("off")
    diagrams = [
        ["比特", "双极性 NRZ", "乘载波", "2PSK"],
        ["2PSK", "带通", "同步相乘", "积分、抽样", "零门限判决"],
    ]
    for row, names in enumerate(diagrams):
        centers = np.linspace(0.10, 0.90, len(names))
        for i, (name, x) in enumerate(zip(names, centers)):
            y = 0.73 - row * 0.46
            ax.text(x, y, name, ha="center", va="center", color=BLUE,
                    bbox={"boxstyle": "round,pad=0.32", "fc": "#f2f8fa", "ec": BLUE})
            if i:
                previous = centers[i - 1]
                ax.annotate("", xy=(x - 0.075, y), xytext=(previous + 0.075, y),
                            arrowprops={"arrowstyle": "->", "color": BLUE})
    save(fig, "7-4-block")

    bits = "011010"
    fig, axs = timeline(bits, ["规则 (1)", "规则 (2)"], 2.8)
    for ax, rule, reference in zip(axs, [(0, 180), (270, 90)], [0, 90]):
        phases = []
        for bit in bits:
            start = (reference + rule[int(bit)]) % 360
            phases.append(start)
            reference = (start + 540) % 360
        carrier(ax, [1.5] * len(bits), phases)
        ax.set_ylim(-1.3, 1.3)
    save(fig, "7-5")


if __name__ == "__main__":
    ASSETS.mkdir(parents=True, exist_ok=True)
    crop_source_figures()
    correlation_and_fdm()
    line_codes()
    fsk()
    psk()
