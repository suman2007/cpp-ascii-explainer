# cpp-ascii-explainer

A small command-line tool that explains a C++ program with **ASCII diagrams**.
It sends your `.cpp` file to NVIDIA's API and gets back a `/* ... */` comment
block you can paste straight into your code: class diagrams, memory layout,
call flow, a step-by-step run with the output, and notes on bugs.
Every explanation includes a Linux-oriented ASCII memory layout that explains
who arranges storage, when it happens, where objects typically live, and when
they are released. It distinguishes pointers from pointees and avoids
inventing heap allocations.

```
/*
 * ===================================================================
 *              CALLBACK USING A FUNCTION POINTER
 * ===================================================================
 *
 *     main()                    display()                  sum()
 *   +-----------+            +----------------+        +-----------+
 *   | display(  |  &sum,10,5 | fp = &sum      | fp(a,b)|  a = 10   |
 *   |  &sum,    |----------->| a = 10, b = 5  |------->|  b = 5    |
 *   |  a, b)    |<-----------| return 15      |<-------|  return 15|
 *   +-----------+     15     +----------------+   15   +-----------+
 * ===================================================================
 */
```

## Setup

You need Python 3.10 or newer.

```bash
git clone <this-repo-url>
cd cpp-ascii-explainer

python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

### Configure the NVIDIA API

Create an API key in the [NVIDIA API catalog](https://build.nvidia.com/),
then put it in the `.env` file in the project folder:

```dotenv
NVIDIA_API_KEY=nvapi-your-key
NVIDIA_MODEL=
```

The app loads `.env` automatically. The file is ignored by Git; do not commit
or share it.

The default model is `nvidia/nemotron-3.5-bolt-e4b`. To use another model
available to your NVIDIA API key, set `NVIDIA_MODEL=publisher/model-name`
in `.env`. Requests use temperature `0` and a fixed seed to make answers
more repeatable, though NVIDIA service or model updates can still change
results.

## Usage

```bash
# Explain a file (prints the comment block)
python explain.py examples/callBack.cpp

# Focus on one function or class
python explain.py examples/callBack.cpp --focus display

# Put the comment at the top of the file
python explain.py examples/callBack.cpp --insert

# Also save the answer to a text file
python explain.py examples/callBack.cpp --out explanation.txt
```

## How it works

- [explain.py](explain.py) reads the file, adds line numbers, and sends it to
  NVIDIA's OpenAI-compatible chat completions API, streaming the answer to
  your terminal.
- NVIDIA provides the inference API; this project accesses it with the
  OpenAI Python SDK.
- [prompts/system_prompt.md](prompts/system_prompt.md) holds the instructions
  and the diagram style rules. Edit it to change how the explanations look.
