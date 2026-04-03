# CampusContextRouter-AI

**Experimental layered context assembly for routing synthetic campus facilities requests**

CampusContextRouter-AI is a small, inspectable Python proof of concept that models how I might stack three kinds of context before making a routing decision: retrieved policy snippets, building metadata, and lightweight session signals derived from the ticket text and clock. Nothing here is production software for a real university, and nothing here reflects work I did for an employer. It is a solo experiment meant to stay transparent and easy to audit.

![Cover animation](https://raw.githubusercontent.com/aniket-work/CampusContextRouter-AI/72d9319036156afea6f4230d9004509484313e62/images/title-animation.gif)

## Why this exists

Facilities intake queues often mix noisy student messages, lab safety language, and operational shorthand. In my experiments, the interesting part is not a single clever prompt; it is how much structure you inject before any model or rules engine fires. I wanted a reproducible sandbox where retrieval, place context, and urgency hints are composed explicitly, then fed into deterministic routing rules so I can see exactly why a ticket landed in a bucket.

## What you get

1. **TF-IDF retrieval** over a tiny policy corpus with scored snippets per ticket.
2. **Place layer** resolved from building codes (zone, hours profile, risk notes).
3. **Session signals** including a simple urgency score from keyword patterns in the free text.
4. **A rule-assisted router** that maps the merged picture to a route bucket, priority band, and SLA hours.
5. **Terminal-first reporting** via Rich tables plus a **matplotlib** bar chart of bucket counts under `output/`.

![Title diagram](https://raw.githubusercontent.com/aniket-work/CampusContextRouter-AI/72d9319036156afea6f4230d9004509484313e62/images/title_diagram.png)

## Architecture at a glance

The pipeline keeps retrieval and routing separate: the index only ranks policy chunks; the router never mutates vectors. That separation made debugging easier while I iterated on the PoC.

![Architecture](https://raw.githubusercontent.com/aniket-work/CampusContextRouter-AI/72d9319036156afea6f4230d9004509484313e62/images/architecture_diagram.png)

## Sequence

![Sequence](https://raw.githubusercontent.com/aniket-work/CampusContextRouter-AI/72d9319036156afea6f4230d9004509484313e62/images/sequence_diagram.png)

## Workflow

![Flow](https://raw.githubusercontent.com/aniket-work/CampusContextRouter-AI/72d9319036156afea6f4230d9004509484313e62/images/flow_diagram.png)

## Quick start

Requirements: Python 3.10 or newer.

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python main.py
```

Artifacts:

- Console: layered context for the first ticket, then a batch routing table.
- `output/routing_bucket_distribution.png` — counts per route bucket for the bundled demo batch.

## Repository layout

```text
CampusContextRouter-AI/
├── LICENSE
├── README.md
├── main.py
├── requirements.txt
├── data/
│   ├── policies.json
│   └── buildings.json
├── images/
│   ├── title_diagram.png
│   ├── architecture_diagram.png
│   ├── sequence_diagram.png
│   ├── flow_diagram.png
│   └── title-animation.gif
├── output/
│   └── routing_bucket_distribution.png   (created on run)
└── src/campus_router/
    ├── context_layers.py
    ├── retrieval.py
    ├── router.py
    ├── plots.py
    └── reporting.py
```

## Design notes

### Layered context instead of one blob

I split context into policy, place, and signal blocks before routing. From my perspective, that mirrors how an operator actually thinks: policies first, where the issue sits second, and only then how hot the language sounds.

### Deterministic router

The router is intentionally explicit. A learned classifier could come later, but I wanted baseline behavior I could explain in a table without referring to hidden weights.

### Limitations (by design)

The policy corpus is tiny, retrieval is TF-IDF only, and SLA numbers are illustrative. The goal is a clear skeleton for experiments, not a deployed helpdesk.

## License

MIT — see `LICENSE`.
