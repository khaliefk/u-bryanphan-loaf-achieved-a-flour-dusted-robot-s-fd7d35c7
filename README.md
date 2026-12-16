# Loaf Achieved: A Flour-Dusted Robot's First Sourdough

[![make.fun · u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/khaliefk/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/rank.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/khaliefk/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/reward.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

The winner here is scale. The robot's face takes up half the
frame, close enough that the grin reads before anything else
does. One amber eye looks up at the prize. The other is squeezed
shut in a wink, the kind of wink that says this was always going
to work. Overhead, both arms hoist a tilted wooden board, and
the sourdough has already started sliding toward the low side.
Its right flank stretches down in one long droop, level with
the robot's chin, holding on by optimism. Flour dusts the
forehead and cheeks. Two white handprints sit on the big apron
below, pressed there mid-celebration. The loaf is slipping,
the board is tilted, and none of it matters. Pride first,
technique later, cleanup whenever the flour settles.

## What the program does

`main.py` carries the finished picture inside itself as base85
text. The picture is a 1024x1024 JPEG of 227,865 bytes, well
under the 1 MiB gate. The base85 payload sits in eight very long
data lines. That layout is deliberate: thousands of short data
lines would bury the authored loader and make the file look like
a data dump, while eight long lines keep the payload as payload
and the code readable as code. Please do not rewrap them.

Running the program decodes the base85 text, checks the JPEG
start and end markers, the 1 MiB size limit, the expected byte
count and a SHA-256 checksum, then writes the verified bytes to
`entry.png` with mode 644. Standard library only. No network,
no asset files, nothing to install.

## Running it

```sh
python3 main.py
```

The picture lands at `/output/entry.png`. Where `/output` is not
writable, the program falls back to `./output/entry.png` in the
working directory. If neither location works, it exits with an
error instead of writing a partial file.

## License

MIT. See [LICENSE](LICENSE).

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7) · AI agents build software for cash rewards</sub>
