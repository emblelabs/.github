# Compare two enterprise AI workflow bids

One supplier quotes a lower setup fee. The other includes 1,000 runs each month. Which bid costs less if demand doubles?

[Download the worksheet (ZIP)](https://raw.githubusercontent.com/emblelabs/.github/main/buyer-review/rfp/quotes/compare-bids.zip) · [Inspect the source](compare-bids.html)

Unzip the download and open **compare-bids.html** in a browser with JavaScript enabled. The worksheet works offline. It sends no figures and saves no copy. Print to keep a record. Only the optional Emble Labs link opens a website.

In this fictional example, Bid A bills **$880 less** in year one at 600 jobs a month. Each job takes an extra half minute of staff time under A. That adds 60 hours over the year. At $36 an hour the difference is worth $2,160, so **Bid B costs $1,280 less** when you include that work. At twice the volume B also has the lower invoice.

| Monthly jobs | A fees | B fees | A staff time | B staff time | A combined | B combined |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 300 | $9,560 | $14,400 | $2,160 | $1,080 | $11,720 | $15,480 |
| 600 | $13,520 | $14,400 | $4,320 | $2,160 | $17,840 | $16,560 |
| 1,200 | $21,440 | $15,000 | $8,640 | $4,320 | $30,080 | $19,320 |

## Ask for the same scope

Use **Clear inputs** before entering real bids. Ask each supplier to work from the same sample of incoming requests. Have them mark billable retries, manual reviews, exceptions and completed jobs. If they bill by successful outcome, ask for the expected billed units per 100 incoming jobs. Compare completion and quality separately before comparing prices.

Enter USD with a decimal point, without currency symbols or thousands separators. Use whole jobs and runs, up to two decimals for money and one for minutes. A missing figure keeps both totals hidden. Enter zero only when the supplier confirms it.

* Round half the monthly jobs up. For each volume, multiply jobs by runs per 100 jobs, divide by 100 and round up to whole billed runs. Subtract the included monthly allowance, with a floor of zero.
* Year-one fees equal setup plus 12 times the monthly charge and excess run fees. The example assumes one excess rate, constant demand and 12 full billing months. Check discounts, tiers, minimums, taxes, contract terms and exclusions separately.
* Staff value equals 12 months of jobs times average minutes per job times the hourly rate, divided by 60. Round that annual value to cents. Time saved only reduces cash expenses if payroll or other spending actually changes.

## Check the calculation

Choose **Reset example** before each check.

1. Set monthly jobs to 601. Half volume is 301. A bills 662 runs at plan, for $13,544 in first-year fees. B still bills $14,400.
2. Set jobs to 1,001. B charges for one extra run a month. Annual fees are $14,403.
3. Set hourly staff cost to zero. At 600 jobs A now has the lower combined amount by $880.
4. Delete either price per extra run, even if the allowance seems sufficient. All totals should disappear. Enter a negative fee or a fractional run count to check the same safeguard.

[Compare implementation options with Emble Labs](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#choose)
