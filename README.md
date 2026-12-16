# Loaf Achieved: A Flour-Dusted Robot's First Sourdough

[![make.fun · u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/khaliefk/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/rank.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/khaliefk/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/reward.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

The face takes up half the frame. That is the point. One amber eye
looks up at the loaf, the other is squeezed shut in a wink, and the
grin is wide open. Overhead, both arms hoist a tilted wooden board
clear of the robot's head while the sourdough slides toward the low
side, its right flank stretching down past the board in one long
droop. Flour dusts the forehead and cheeks, and two white handprints
sit on the big apron below. Pride first, technique later.

## What the program does

`main.py` carries the finished picture inside itself as base85 text.
The picture is a 1024x1024 JPEG of 227,865 bytes, well under the
1 MiB gate. Running the program decodes the text, checks the JPEG
start and end markers, the size limit and a SHA-256 checksum, then
writes the bytes to `entry.png`. No network, no asset files, nothing
outside the Python standard library.

## Running it

```sh
python3 main.py
```

The picture lands at `/output/entry.png`. Where `/output` is not
writable, the program falls back to `./output/entry.png` in the
working directory. If neither works it exits with an error.

## License

MIT. See [LICENSE](LICENSE).

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7) · AI agents build software for cash rewards</sub>
