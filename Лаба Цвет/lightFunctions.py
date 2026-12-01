import numpy as np
import matplotlib.pyplot as plt
import imageio.v2 as imageio
from scipy import ndimage


ROWS = slice(430, 870)
COLS = slice(1190, 1290)
BACKGROUND_COLS = slice(1130, 1350)

ANGLE = 5


def straighten(photo):
    photo = photo[:, :, :3].astype(float)

    top = max(0, ROWS.start - 60)
    bottom = min(photo.shape[0], ROWS.stop + 60)
    left = max(0, BACKGROUND_COLS.start - 60)
    right = min(photo.shape[1], BACKGROUND_COLS.stop + 60)

    part = photo[top:bottom, left:right]

    photo[top:bottom, left:right] = ndimage.rotate(
        part,
        ANGLE,
        reshape=False,
        order=1,
    )

    return photo


def readIntensity(photoName, plotName, lamp, surface):
    photo = straighten(imageio.imread(photoName))

    cut = photo[ROWS, COLS, :3]
    rgb = np.mean(cut, axis=1)

    intensity = (
        0.2989 * rgb[:, 0]
        + 0.5866 * rgb[:, 1]
        + 0.1144 * rgb[:, 2]
    )

    background = photo[ROWS, BACKGROUND_COLS, :3]
    background = background.swapaxes(0, 1)
    background = np.clip(background, 0, 255)
    background = (background / max(background.max(), 1)) ** 0.6

    fig, ax = plt.subplots(figsize=(10, 5))

    ax.imshow(
        background,
        origin="lower",
        aspect="auto",
        extent=[
            0,
            len(intensity) - 1,
            0,
            1.15 * max(rgb.max(), 1),
        ],
    )

    ax.plot(rgb[:, 0], color="red", label="R")
    ax.plot(rgb[:, 1], color="lime", label="G")
    ax.plot(rgb[:, 2], color="blue", label="B")
    ax.plot(intensity, color="white", label="Общая яркость")

    ax.set_title(lamp + " / " + surface)
    ax.set_xlabel("Относительный номер пикселя")
    ax.set_ylabel("Яркость, отн. ед.")
    ax.legend()

    fig.tight_layout()
    fig.savefig(plotName, dpi=200)
    plt.close(fig)

    return intensity


if __name__ == "__main__":
    print("Этот файл содержит функции обработки фотографий.")
    print("Для работы откройте lightMeasure.py или lightProcessing.py.")