# Undertow

**Paste a message about money before you answer it.** Undertow tells you whether to stop, what usually comes next, whether the numbers add up, and what to say. If you already paid, it gives you recovery steps in order and fills in your report.

**[Open Undertow](https://vrun-systems26.github.io/undertow/)**

![Undertow checking a fake job offer. The bay shows what happened next in the 100 most similar scam reports.](docs/undertow.jpg)

Everything runs on your device. No account, no key, and your messages are never sent or saved. The page's security policy only lets it load its own files.

## What it does

| Tab | You get |
|---|---|
| Why | The exact lines to worry about, each with a link to official advice. If they aren't enough, three quick questions settle it |
| What's next | What happened next in the 100 most similar scam reports. Each lantern is one report |
| The numbers | What a promised return would really mean, or what you'd owe if a check bounces |
| Reply | A polite reply you can copy, and how to check who they are |
| I paid | Steps in order, what to say to your bank, and a report for the bank, FTC and FBI |

## Run it

```
git clone https://github.com/vrun-systems26/undertow && cd undertow
node serve.mjs        # open http://127.0.0.1:8080
npm test              # 18 tests
npm run evaluate      # repeats the forecast test below, about 90 seconds
```

It needs Node 22 or newer and has no packages to install. The data it uses is already in `data/`. The page has four made-up example messages to try.

## How it works

1. **Reading.** `js/tool.js` splits a pasted chat into messages (plain text, `Name: text`, or a WhatsApp export) and leaves out your own lines.
2. **The answer.** Written rules look for things official advice says never to do, such as paying with gift cards or depositing a check and sending some on. The model never decides this.
3. **The forecast.** `js/engine.js` is a nearest-neighbor model. It turns the chat into a set of words, weighs rare words more, and finds the 100 most similar of 11,573 past scam reports. Then it counts what each person was asked for next.
4. **The numbers.** Compound growth, compared with about 10% a year for US stocks since 1928.

The bay is one picture rendered ahead of time, with a small live layer for the water, boat and lanterns. It rests when nothing is happening.

### Why not let the model say "scam" or "safe"?

I tried. A model told scams from normal chats perfectly at first, but only because the two sets were written differently. On kinds of chat it hadn't seen, false alarms rose to 17.6%. So the forecast only says what came next in similar scams, and the page says that too.

## Results

**Forecast.** The reports are in date order. The model learned from the oldest 9,258 and was tested on the newest 2,315, so it never saw the future. The question: when a scammer next says how to pay or what to hand over (1,069 cases), is the right one in the first 1, 2 or 3 guesses?

| | 1 guess | 2 guesses | 3 guesses |
|---|---|---|---|
| **Undertow** | **42.9%** | **70.7%** | **83.0%** |
| Using only the last message | 42.9% | 69.8% | 82.6% |
| Always guessing the most common | 34.1% | 52.2% | 65.3% |

- It beats the most common guess by 8.8 points (95% range 4.3 to 13.0).
- **Reading the whole chat didn't help.** The gain over the last message alone is 0 points (−2.4 to 2.3).
- Its percentages are honest: when it said 45%, it happened 45% of the time. When it said 76%, it happened 78%.
- It is good at checks (61%), identity details (60%) and crypto (56%), and bad at gift cards (20%), new apps (16%), device control (3%) and login codes (0%).

**Rules.** Tuned on older reports and half of the normal chats, then checked on the rest.

| | Stop | Warning | Nothing |
|---|---|---|---|
| Newest scam reports (2,315) | 19.6% | 30.3% | 50.1% |
| Customer service chats (5,021) | 0.1% | 10.2% | 89.6% |
| Booking chats (2,753) | 0% | 14.8% | 85.2% |

"Stop" is rarely wrong, but the rules miss a lot. Many reports are short summaries and not the real messages, so these numbers may not match real chats. That's why "nothing found" never says "safe", and why the page then asks three quick questions the words alone can't answer.

I looked at the newest reports once with an earlier set of labels before settling on the final labels, which I changed using only older reports.

`docs/SOURCES.md` lists every source, choice and assumption.

## Limits

- It can't prove that a message is a scam, or that it's safe.
- English messages and US advice only.
- The reports come from people who chose to report, so some scams are missing or rare.
- What was "asked for" is found with word patterns, which make mistakes.
- It isn't financial or legal advice.

## Credits

- **[PreScam](https://arxiv.org/abs/2605.12243)**: the scam reports, built on the BBB Scam Tracker. CC BY-NC 4.0. It also studied predicting a scammer's next move, and this project builds on that. Only word lists are stored here.
- **[ABCD](https://github.com/asappresearch/abcd)** (MIT) and **[Taskmaster-1](https://github.com/google-research-datasets/Taskmaster)** (CC BY 4.0): normal chats, used only for testing.
- **[Aswath Damodaran, NYU](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histretSP.html)**: US stock returns since 1928.
- **Federal Trade Commission** and **FBI IC3**: the advice.
- **Newsreader** font by Production Type (SIL Open Font License).
- Built with help from Claude Opus 5.6 (Anthropic). No AI service is used when it runs.

The code is MIT. The files in `data/` made from PreScam are CC BY-NC 4.0.
