# eksploracja-danych

Jupyter notebook development project managed with [uv](https://docs.astral.sh/uv/).

## Setup
```bash
make install
```

## Presentation

To generate the presentation, run marp command from VS Code extension in the `presentation/` folder.

## Running

`make lab` - Start JupyterLab at `http://localhost:8888`;

`make notebook` - Start classic Notebook at `http://localhost:8888`;

`make kernel` - Register the kernel for PyCharm / VS Code;

`make clean` - Remove `__pycache__`, `.pyc`, `.ipynb_checkpoints`;

The default token is `dev`. Override it with:

```bash
make lab TOKEN=mytoken
```

## PyCharm Integration

1. Run `make lab` (or `make notebook`).
2. In PyCharm go to upper-right jupyter notebook server (by default IDE-managed).
3. Add a local server (no further setup) or external server and enter the config: `http://localhost:8888` with token `dev`.

If PyCharm does not detect the kernel automatically, run `make kernel` once to register it.

## VS Code Integration

1. Install the [Jupyter extension](https://marketplace.visualstudio.com/items?itemName=ms-toolsai.jupyter).
2. Run `make kernel` to register the project kernel.
3. Open any `.ipynb` file and select the kernel named `eksploracja-danych` (or your project name) from the kernel picker in the top-right corner.

Alternatively, run `make lab` and connect VS Code to the running server via **Jupyter: Specify Jupyter Server for Connections** (`Ctrl+Shift+P`) — enter `http://localhost:8888/?token=dev`.
