# Loaf Achieved: A Flour-Dusted Robot's First Sourdough

![python](https://img.shields.io/badge/python-3.13-blue)
![output](https://img.shields.io/badge/output-1024x1024%20PNG-orange)
![repo](https://img.shields.io/badge/repo-u--bryanphan--loaf--achieved--a--flour--dusted--robot--s--fd7d35c7-green)

A tiny kitchen robot lost its fight with a flour bag and won the only thing that matters: one hilariously lopsided sourdough, hoisted overhead on a tilted board, sagging over the edge. One amber eye stares up at it. The other squints with pride. Flour covers the apron, the face, the hands, and most of the counter.

## How it is made

`main.py` draws the whole scene procedurally with the Python standard library alone. No image assets, no Pillow, no network. Shapes are scanline-filled ellipses, polygons, capsules, and arcs on a 2048x2048 canvas, box-downsampled to 1024x1024 for clean edges, then encoded as PNG with `zlib` and `struct`.

Composition choices, in order of importance:

- The face and the loaf own the frame. Both read at thumbnail size.
- Warm kitchen, kept quiet: an arched window glow, one lamp, two jars, a tipped flour sack, a mixing bowl. Nothing competes with the joke.
- Flour everywhere it tells the story: forehead smear, cheek dust, a handprint on the apron, spill on the counter, flour still raining off the board.

## Run

```bash
python3 main.py
```

Writes `/output/entry.png` (1024x1024, under 1 MiB). When `/output` is not writable it falls back to `./output/entry.png` for local runs.

## License

MIT. See [LICENSE](LICENSE).
