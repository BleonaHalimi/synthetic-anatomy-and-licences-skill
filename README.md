# Synthetic anatomy and licences skill

An agent skill for drawing anatomical models in code, and for checking whether an imaging dataset fits what you plan to do with it.

| Skill | What it does |
| --- | --- |
| [`synthetic-anatomy-and-licences`](skills/synthetic-anatomy-and-licences/SKILL.md) | Draws digital phantoms from simple shapes with the checks they need, and works through a dataset's licence |

It comes from building an MRI protocol learning tool, and covers problems that project had to solve:

- datasets that could be downloaded freely but not used in a product;
- shapes cut off flat at the edge of their box;
- left and right swapped in an organ that looks the same both ways;
- red marrow that is part fat and part water.

For learning and research only, not for clinical use.

## Install

```shell
npx skills add BleonaHalimi/synthetic-anatomy-and-licences-skill
```

Or copy `skills/synthetic-anatomy-and-licences/` into your agent's skills folder, such as `~/.claude/skills/` for Claude Code.

## Layout

```text
skills/synthetic-anatomy-and-licences/
├── SKILL.md                         from licence to finished model
├── references/licence-checklist.md  questions for each dataset, with examples
└── scripts/draw_phantom.py          a synthetic limb with its checks
```

## Test

```shell
pip install -r requirements-dev.txt
python -m pytest -q
```

The licence notes are not legal advice. Read the terms at the source. This repository contains no patient data and no third-party dataset.

## Security

Read any skill before you install it, this one included: an agent follows its text and may run its scripts.

- The code in this repository makes no network requests, reads no credentials and sends no data anywhere.
- The script writes a file only if you give it a name.
- `tests/test_safety.py` runs on every change, and fails on network libraries, dynamic code, shell commands or hidden text.
- The skill never asks an agent to skip permission prompts or hide what it does.

If you find a security problem, report it privately under this repository's **Security** tab, if that is open, or open an issue without the details.

## Related skills

- [mri-bloch-simulation](https://github.com/BleonaHalimi/mri-bloch-simulation-skill)
- [slow-simulator-in-streamlit](https://github.com/BleonaHalimi/slow-simulator-in-streamlit-skill)
- [honest-simulation-results](https://github.com/BleonaHalimi/honest-simulation-results-skill)
- [mri-protocol-advisor](https://github.com/BleonaHalimi/mri-protocol-advisor-skill)

## Licence

MIT. See [LICENSE](LICENSE).
