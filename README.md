# Oracle Ball

A shake-for-answers fortune ball for the [rabbit r1](https://www.rabbit.tech/), built as an r1 creation.

<p align="center"><img src="install-qr.png" width="260" alt="Install QR code"></p>

## Install on your r1

1. On the r1, open the **creations** card, then **create**, then **add via QR code**.
2. Scan the QR code above.

The app runs from <https://crosan1c.github.io/oracle-ball/>, so it works on any Wi-Fi.

## How to use it

| Control | What it does |
|---|---|
| Shake the r1, press the side button, or tap the ball | Get an answer |
| Scroll wheel | Change the answer style |
| Hold the side button | Voice on/off: the r1 reads answers aloud |

The r1 remembers your style, the voice setting and how many questions you've asked.

Voice plays a recorded clip for each answer (in `voice/`). If there's no sound, tap the screen once:
the r1 may block sound until the screen has been touched. A small line at the bottom shows what
the voice did. After changing the answers, re-record the clips with `python tools/make_voice.py`
(Windows with ffmpeg).

## Answer styles

Oracle, Sassy, Pirate, Decide, Trump-isms, Gen Z, Valley Girl, Surfer Dude, Redneck, Shakespeare, Robot, Sportscaster and Grandma.

In a desktop browser: space or S = shake, arrow keys = wheel, H = hold.

Not affiliated with rabbit inc.
