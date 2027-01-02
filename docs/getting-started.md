# Try ProfessorVGC locally

**Just want to see a battle?** [Open the demo](https://huarada.github.io/professor-VGC/), with four recorded reviews. For an interactive replay timeline, only the web project is needed. For new analyses, set up the full application below.

## Replay viewer

From the repository root, use Node.js 22.13+ on the 22.x line and npm.

```sh
npm --prefix web ci
npm --prefix web run dev
```

Open [the viewer at turn 3](http://127.0.0.1:5173/tests/replay-preview.html?turn=3) using the port Vite prints. This [fixture](../web/tests/README.md) shows an archived game. It does not submit analyses. Stop Vite with Ctrl+C.

## Demo with recorded examples

The demo is [online](https://huarada.github.io/professor-VGC/). To build it yourself:

```sh
npm --prefix web ci
npm --prefix web run build:demo
npm --prefix web run preview -- --outDir dist-demo
```

Open the address Vite prints. The page has real results to explore, with the replay beside them. It needs no Python, API key or usage data, and it cannot analyze new replays.

## Full application

Use Python 3.10 or 3.12, Node and npm. Start at the repository root. The launcher looks for a platform-specific environment.

**Windows PowerShell**

```powershell
python -m venv .venv-windows
.\.venv-windows\Scripts\Activate.ps1
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

**macOS or Linux**

```sh
python3 -m venv .venv
. .venv/bin/activate
test -f .env || cp .env.example .env
```

**All platforms** — run each command in the activated environment.

```sh
python -m pip install -r requirements.txt
npm --prefix node_calc ci
npm --prefix web ci
npm --prefix web run build
```

For development tests, skip directly to [Checks](#checks). For real analyses:

1. Choose Gemini or OpenAI. Set the corresponding `PROFESSORVGC_GEMINI_API_KEY` or `PROFESSORVGC_OPENAI_API_KEY` in your local `.env`. Keep secrets out of Git.
2. Nothing to download by hand. The first battle of each regulation downloads its Smogon usage data (about 45 MB on disk) to `data/chaos-cache/`, so it takes about a minute longer. No Google Cloud account is needed. To refresh the data each month, run `python scripts/fetch_usage_data.py`.
3. Run `python scripts/run_web_local.py` and open [ProfessorVGC](http://127.0.0.1:8503). Choose **Review a battle** and paste a supported Showdown link. The page opens on OpenAI: if your key is for Gemini, choose it in **Settings**. Try “Was my lead good?”

Real requests may incur provider charges. To read usage data from Firestore instead, as the cloud deployment does, [set up the database](data/firestore-setup.md). [Troubleshooting](troubleshooting.md) · [Cloud deployment](web-deployment.md)

## Checks

```sh
python -m pytest -q
python -m mypy src
npm --prefix node_calc test
npm --prefix web test
npm --prefix web run build
```

The normal suite uses test doubles for models. The following optional benchmarks call real providers and can cost money. Check their dataset requirements before running.

```sh
python -m scripts.coaching_testbench --corpus sample
python -m scripts.faithfulness_benchmark.run_log_grounded
```
