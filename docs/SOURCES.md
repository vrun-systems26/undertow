# Sources, choices and assumptions

## Advice
Each rule in `js/tool.js` names its source. All pages were read in December 2026.

| Rule | Source |
|---|---|
| Gift cards | consumer.ftc.gov/articles/avoiding-and-reporting-gift-card-scams |
| Checks | consumer.ftc.gov/articles/how-spot-avoid-and-report-fake-check-scams |
| Crypto, guaranteed returns, fees to withdraw | consumer.ftc.gov/articles/what-know-about-cryptocurrency-and-scams |
| Login codes | consumer.ftc.gov/consumer-alerts/2024/03/whats-verification-code-and-why-would-someone-ask-me-it |
| Device control, surprise charges | consumer.ftc.gov/articles/how-spot-avoid-and-report-tech-support-scams |
| Paying for a job | consumer.ftc.gov/articles/job-scams |
| Paid "task" jobs | ftc.gov data spotlight, December 2024 |
| Prizes | consumer.ftc.gov/articles/fake-prize-sweepstakes-and-lottery-scams |
| Links | consumer.ftc.gov/articles/how-recognize-and-avoid-phishing-scams |
| New app | consumer.ftc.gov/articles/what-know-about-romance-scams |
| Pressure, threats, secrecy, personal details | consumer.ftc.gov/articles/how-avoid-scam |
| Recovery steps | consumer.ftc.gov/articles/what-do-if-you-were-scammed |
| Second scams | consumer.ftc.gov/articles/refund-and-recovery-scams |
| What a report needs | ic3.gov/Home/FAQ |

## Assumptions
- **Stock average.** $100 in US stocks at the start of 1928, with dividends, was $1,157,598.95 at the end of 2025 (Damodaran). Over 98 years that is 10.0% a year. It is before inflation, fees and tax.
- **Promised returns** are compounded: gains stay in and grow at the same rate.
- **Bounced check.** You owe the bank the full check, and what you sent on is gone.

## Forecast
- 11,573 reports in PreScam, sorted by report number, which follows date.
- 11 kinds of ask, found with the patterns in `pipeline/labels.py`. The next step is the first new ask after the current one.
- Settings were chosen on reports 60–80% through the timeline. The newest 20% were used for the final numbers.
- The site learns from all reports. The test learns only from the oldest 80%.
- Ranges come from resampling whole reports.

## Rebuild
Download `prescam_full.json` (PreScam), `abcd_v1.1.json.gz` (ABCD) and `woz-dialogs.json` (Taskmaster-1), then:
```
python pipeline/build_index.py path/to/prescam_full.json
python pipeline/build_checks.py FOLDER
node test/grade-rules.mjs FOLDER/toolset.json
```
