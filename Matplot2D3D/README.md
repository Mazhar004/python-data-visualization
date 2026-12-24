# Mathematical art with Python

These five notebooks use NumPy to generate coordinates, Plotly to explore a surface in 3D and Matplotlib to draw curves and scatter plots.

## 3D rose

[Try the rose in the gallery](https://mazhar004.github.io/python-data-visualization/#playground) · [Open the notebook](Rose%20in%203D.ipynb) · [Original static preview](images/rose.png)

[![The gallery shows a crimson 3D rose at 1.0× bloom, with controls for color, zoom and camera angle.](images/rose-interactive.png)](https://mazhar004.github.io/python-data-visualization/#playground)

A single sheet winds around the center. A repeating curve shapes its edge into petals. The **Bloom** control changes the tilt along the spiral, opening or closing the flower without changing the number of turns.

1. Start at **0.5×**, select **Top view**, then move the slider toward **1.1×**. At **1.0×** the surface uses the original rose parameters.
2. Choose **Crimson**, **Blush** or **Gold**. Drag the flower to see where the petals overlap.
3. In the notebook, scroll to zoom and use the camera icon to download a PNG. **Reset view** restores the viewing angle without changing the palette or bloom.
4. To experiment with the geometry, change `petals_per_turn` in `rose_surface` and rerun the remaining cells.

The gallery also supports arrow keys for rotation, plus and minus buttons for zoom, and **Reset** to restore all settings. Its canvas renderer works without a running Python server once the page has loaded.

## Run the notebooks

From the repository root, follow the [Python setup](../README.md#python-setup) to install the full environment. Start Jupyter with the environment activated.

```sh
jupyter notebook --KernelManager.transport_encryption=required "Matplot2D3D/Rose in 3D.ipynb"
```

Run the cells in order. The interactive Plotly surface appears below the final cell. GitHub's notebook preview shows the source. Use the [local gallery](../README.md#preview-the-gallery) for a browser-only version.

## More examples

| Notebook | What to look for | Preview |
| --- | --- | --- |
| [Heart](Heart.ipynb) | Alternating red and indigo layers trace a parametric heart. | ![Heart curve](images/Heart.png) |
| [Normal distribution](Normal%20distribution%20in%203d.ipynb) | A 3D scatter plot shows the density of a bivariate normal distribution. | ![Scatter plot](images/Normal%20Distribution.png) |
| [Prime shape](Prime%20Shape.ipynb) | Compare the polar patterns of all integers and primes. | ![Prime pattern](images/Prime%20Number%20Pattern.png) |
| [Random sine curves](Random%20Sine%20Curve.ipynb) | Random amplitudes and cycling colors create overlapping waves. | ![Sine waves](images/Random%20Sine.png) |
