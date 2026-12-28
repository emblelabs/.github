# A supplier says every release check passed. What changed?

[Emble Labs](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#release-check) · December 28, 2026 · [Run history](https://github.com/emblelabs/.github/actions/workflows/release-record.yml) · [Download the records](https://raw.githubusercontent.com/emblelabs/.github/main/buyer-review/release-coverage/files.csv)

Our team checked 58 files on a staged website. All 58 matched the public release. We still had a gap. Of the 42 files we had added or changed, **11 had no recorded staging comparison**.

One of those files delivered JavaScript for the homepage. We had checked the page itself. Its HTML pointed to a new script with a new filename. Our staging checklist followed the scripts for three other pages and missed that one. After launch, all 11 public copies matched the build byte for byte. This check cannot tell us whether a script ran correctly.

## What a buyer can ask for

If an AI agent updates a record or prepares a release, ask the team for two lists. What changed? What did they check before approving it? Match the same IDs across both lists. Otherwise, repeating checks on familiar items can make the total look reassuring while a new item slips through.

We compared consecutive builds of our own website. Each row counts files once within that release. The first four releases had **237 matching staging checks**. They covered 43 of 54 added or changed files.

| Release | New or modified | Of those, checked on staging | Of those, matched after release | All staging comparisons |
| --- | ---: | ---: | ---: | ---: |
| 1 · Supplier review and booking attribution | 42 | 31 | 42 | 58 |
| 2 · Private inbox evaluation | 8 | 8 | 8 | 55 |
| 3 · Approval records | 1 | 1 | 1 | 62 |
| 4 · Branch inventory | 3 | 3 | 3 | 62 |
| 5 · Routing audit with local change list | 5 | 5 | 5 | 63 |

For release 5, we generated the staging list from the changes and kept 58 existing checks. We required a matching digest for every item before promotion. The [new ticket audit](https://github.com/emblelabs/support-ticket-routing/blob/5c1926e8ca51815985f7e2cd2f4ba8e19cb54bc8/skills/ticket-routing-audit/SKILL.md) was one of the five changes. Its sample has one wrong assignment under each system. T02 got worse while T04 improved.

[Try the routing audit](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#evaluation-skills) or [book a 10-minute pilot discussion](https://emblelabs.com/book?utm_source=github&utm_medium=referral). Bring a fictional record that an agent could get wrong even when a summary total looks right.

## Check the run without signing in

The [first public run](https://github.com/emblelabs/.github/actions/runs/52270157613) checked the [record at revision 329c8a7](https://github.com/emblelabs/.github/blob/329c8a7593acafb619ac39858c9a31ef040dff2e/buyer-review/release-coverage/files.csv). GitHub requires a sign-in for detailed logs. Anyone can open the [public job results](https://api.github.com/repos/emblelabs/.github/actions/runs/52270157613/jobs) and look under `steps` for both comparisons. GitHub ran our code. We supplied the historical records and wrote the checks.

For the homepage script, filter the CSV to F0073. It first appears in release 1. The build and public values match. The staging field is blank. Compare it with F0300 in release 5, which has the same value in all three fields.

## Reproduce the counts

Download [files.csv](files.csv) and [coverage.py](coverage.py) into the same folder, or use this directory in a checkout. Use Python 3.10 or later. The script reads the saved records locally.

```sh
python3 -B coverage.py
python3 -B coverage.py --check latest
python3 -B coverage.py --check all
```

The last command should exit with status 1. It names the eleven files from release 1 with no staged digest. Exit 0 means every added or modified file in the selected releases has matching staging and public records. Exit 2 indicates an invalid input or a mismatched digest. With your own CSV, use the same six headers, a complete inventory per release and a consistent file ID for each path. Run locally and keep internal information private.

### Verify one public file without trusting this table

Download the [exact release 5 ZIP](https://emblelabs.com/assets/resources/ticket-routing-audit-d6f58c104666.zip). Its SHA-256 should match all three columns on row F0300 of release 5. [The checker](package_check.py) reads the ZIP without installing anything. Pass a local file to avoid network access.

```sh
python3 -B package_check.py ticket-routing-audit-d6f58c104666.zip
```

[The GitHub workflow](../../.github/workflows/release-record.yml) checks the calculations, confirms the historical gap still appears and fetches the public ZIP on changes to this evidence. A passing run means the five-release record reproduced, including the earlier gap.

## Scope

Release 0 supplies the baseline. Each stable file ID represents one path. We compared six full build inventories with the saved checks and rebuilt the historical versions to verify the file contents. Columns record SHA-256 values. Blank staging or public fields mean this comparison lacks that measurement. Fifteen paths disappeared in release 1. A replacement filename counts as a new path. Deletions need separate review.

We supplied these records from Emble Labs’ own operations. The checker cannot detect an item left out of the supplied inventories. It cannot show who approved an action, whether a script ran correctly or what a customer saved. The public download lets you verify one current artifact. Earlier staging environments and internal logs remain private.
