# Compare two enterprise AI workflow bids

**Which AI integration quote costs less if you need help after hours?** Compare the invoice, the time your team spends on each job and any extra charge for the same support hours. A fee of $106.67 a month reverses the result in our example.

[Download the worksheet (ZIP)](https://raw.githubusercontent.com/emblelabs/.github/main/buyer-review/rfp/quotes/compare-bids.zip) · [Inspect the source](compare-bids.html)

Unzip the file and open **compare-bids.html** in a browser with JavaScript enabled. It runs offline. Your figures stay in the tab. Print to keep a copy. Only the optional Emble Labs link opens a website.

## How a cheaper quote became more expensive

At 600 jobs a month, A bills $880 less in the first year. A also requires half a minute more staff time per job. That adds 60 hours a year, worth $2,160 at the example rate of $36 an hour. **B costs $1,280 less including staff time.**

Now suppose A includes the evening cover you require. B charges another $120 a month for it. Choose **Try $120/mo**. The extra $1,440 a year leaves **A cheaper by $160**. Choose **Undo $120/mo** to restore the original figures.

| Extra monthly fee for B | A with staff time | B with staff time | Lower first-year total |
| ---: | ---: | ---: | --- |
| $0 | $17,840 | $16,560 | B by $1,280 |
| $106.66 | $17,840 | $17,839.92 | B by $0.08 |
| $106.67 | $17,840 | $17,840.04 | A by $0.04 |
| $120 | $17,840 | $18,000 | A by $160 |

The worksheet shows the smallest *additional* monthly fee, in whole cents, that would reverse the order at your planned volume. If the totals tie, it says so. The figures are fictional. Emble Labs has made no offer of pricing or support hours here.

## What should each supplier cover after launch?

Give each supplier the same example. A job that normally runs at 6 pm on Friday has not started. The person who built the integration is away.

1. **Missed runs.** Who spots the gap, stops further writes and reconciles work already in progress? Get the name of a backup. If your team covers the shift, account for that cost separately.
2. **Service hours.** Specify the time zone, weekends and holidays. Ask for separate deadlines for acknowledging the incident and restoring service or an agreed manual alternative. Ask for the incremental cost over the base fee.
3. **Handover.** Ask a replacement operator to show a scheduled run, the approval and the final record in a test environment. [Use the booking alert example](../../handover.md#what-if-the-person-who-set-up-the-schedule-leaves) to see why opening a project is insufficient.

Record each answer under **Who takes over after launch?** Leave absent evidence **Unknown**. Choose **Gap** when the supplier cannot meet a requirement. The arithmetic can still be useful for planning. A cost difference alone cannot settle the selection.

## What if monthly volume changes?

With both extra support fields at zero, the original example gives these totals.

| Monthly jobs | A fees | B fees | A staff time | B staff time | A combined | B combined |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 300 | $9,560 | $14,400 | $2,160 | $1,080 | $11,720 | $15,480 |
| 600 | $13,520 | $14,400 | $4,320 | $2,160 | $17,840 | $16,560 |
| 1,200 | $21,440 | $15,000 | $8,640 | $4,320 | $30,080 | $19,320 |

## Ask for the same scope

Use **Clear inputs** before entering real bids. Ask each supplier to work from the same sample of incoming requests. Have them mark billable retries, manual reviews, exceptions and completed jobs. If they bill by successful outcome, ask for the expected billed units per 100 incoming jobs. Compare completion and quality separately before comparing prices.

Enter USD with a decimal point, without currency symbols or thousands separators. Use whole jobs and runs, up to two decimals for money and one for minutes. A missing figure keeps both totals hidden. Enter zero only when the supplier confirms it.

* Round half the monthly jobs up. For each volume, multiply jobs by runs per 100 jobs, divide by 100 and round up to whole billed runs. Subtract the included monthly allowance, with a floor of zero.
* Year-one fees equal setup plus 12 times the sum of the base charge, additional support and excess run fees. Enter support once. If the base already covers it, put zero in the extra field. The example assumes one excess rate, constant demand and 12 full billing months. Check discounts, tiers, minimums, taxes, contract terms and exclusions separately.
* Staff value equals 12 months of jobs times average minutes per job times the hourly rate, divided by 60. Round that annual value to cents. Time saved only reduces cash expenses if payroll or other spending actually changes.

## Check the calculation

Choose **Reset example** before each check. Clear and reset also set all six support answers to Unknown. Undo restores your last set of figures and answers until you make another edit.

1. Set monthly jobs to 601. Half volume is 301. A bills 662 runs at plan, for $13,544 in first-year fees. B still bills $14,400.
2. Set jobs to 1,001. B charges for one extra run a month. Annual fees are $14,403.
3. Set hourly staff cost to zero. At 600 jobs A now has the lower combined amount by $880.
4. Delete either price per extra run, even if the allowance seems sufficient. All totals should disappear. Enter a negative fee or a fractional run count to check the same safeguard.

[Compare implementation options with Emble Labs](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#choose)
