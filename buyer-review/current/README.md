# Which version did each AI supplier test?

**Both appointment ZIPs contain seven files. Only the newer scorer catches a reused response folder.** The December 28 appointment scorer checks that the original trial packet is intact and that each supplier has its own response folder. If your team kept the December 27 download, those checks are missing. Before comparing scores, match the download each evaluator used.

[Emble Labs](https://emblelabs.com/enterprise-ai-agents?utm_source=github&utm_medium=referral#evaluation-skills) · December 28, 2026 Pacific · [17 file comparisons](files.csv) · [Earlier release investigation](../emble-labs.md#release-check)

## Check the ZIP on your computer

Use [verify.py](verify.py) with Python 3.10 or later. From this folder, replace the example path with the location of your tool ZIP. Choose the ZIP that contains the scorer. The smaller packet sent to suppliers is a different file.

```sh
python3 -I -B verify.py --identify /path/to/download.zip
```

This command works offline. It reads the saved bytes and ignores the filename. An unknown result means the file differs from all three recorded downloads. A repacked ZIP or a newer release can also produce that result. Ask each evaluator to retain the same release and rerun the comparison if the versions differ.

## What changed in the appointment workflow?

| File | Dec 27 to Dec 28 | Why it matters |
| --- | --- | --- |
| [scripts/trial.py](https://github.com/emblelabs/.github/blob/e01f62f648820693c3500d8be36daa295e009e5a/skills/ai-agent-supplier-test/scripts/trial.py) | Changed | The scorer stops if someone replaced, repacked or lost the original trial packet, or points both responses at the same directory. |
| [SKILL.md](https://github.com/emblelabs/.github/blob/e01f62f648820693c3500d8be36daa295e009e5a/skills/ai-agent-supplier-test/SKILL.md) | Changed | Evaluators now get instructions for retaining the packet and checking what each team received. |
| Five remaining files | Unchanged | The brief, agent settings, alert worksheet, replay and observations stayed the same. |

An exact match can establish which tool an evaluator holds. It cannot establish which files reached a supplier or who produced the results.

## How we checked the public downloads

We followed both the [skill index](https://emblelabs.com/.well-known/agent-skills/index.json) and the [AI catalog](https://emblelabs.com/.well-known/ai-catalog.json) to the same two releases. We matched each advertised ZIP digest, the names inside each ZIP and the contents of every listed file to a specific GitHub revision.

| Download | Instructions at source revision | Result |
| --- | --- | --- |
| [Appointment scorer, Dec 28](https://emblelabs.com/assets/resources/ai-agent-supplier-test-907bc02a9126.zip) | [e01f62f](https://github.com/emblelabs/.github/blob/e01f62f648820693c3500d8be36daa295e009e5a/skills/ai-agent-supplier-test/SKILL.md) | 7 of 7 matched |
| [Support ticket routing and CRM audit](https://emblelabs.com/assets/resources/ticket-routing-audit-d6f58c104666.zip) | [5c1926e](https://github.com/emblelabs/support-ticket-routing/blob/5c1926e8ca51815985f7e2cd2f4ba8e19cb54bc8/skills/ticket-routing-audit/SKILL.md) | 10 of 10 matched |

The [December 27 appointment ZIP](https://emblelabs.com/assets/resources/ai-agent-supplier-test-44b5d8b80607.zip) supplies the earlier hashes in [files.csv](files.csv). Those seven hashes also match the [original comparison](../release-files.csv). No earlier routing package is part of this comparison.

## Repeat the check

From this folder, run the first command for the online check and the second for offline tests in the full repository.

```sh
python3 -I -B verify.py
python3 -B -m unittest discover
```

The online command reads two catalogs, three ZIPs and 17 source files from fixed public addresses. It compares the results with [files.csv](files.csv). Nothing in the downloads is installed or executed. All commands use the Python standard library.

A later catalog update can stop the live comparison even when the new release works. Use `python3 -I -B verify.py --snapshot` to check the pinned downloads and sources without consulting today's catalogs. Both checks require those public files to remain available. Add `--csv` to print a fresh table instead of reading the saved one.

Emble Labs maintains these tools and both catalogs. This is an internal release check. A buyer still needs to test how the workflow behaves in their own systems.

[Compare the two visits in a demo](../rfp/README.md) · [Discuss a workflow with Emble Labs](https://emblelabs.com/book?utm_source=github&utm_medium=referral)
