# How to Use This Project

A quick guide to viewing and running this project on your computer.

## 1. Just want to see the results? (No setup needed)

- **[README.md](README.md)** - the full write-up (problem, methodology,
  findings, recommendations). Open it in any text editor, or view it nicely
  formatted on GitHub once pushed.
- **[visuals/](visuals/)** - the charts (PNG images). Double-click to open in
  Preview/any image viewer.
- **[linkedin_post.md](linkedin_post.md)** - draft posts ready to copy-paste.

## 2. Want to see the analysis code + results together?

Open **[notebooks/analysis.ipynb](notebooks/analysis.ipynb)**. This is a
Jupyter Notebook - it already contains the code AND the saved output
(tables/charts) from the last run, so you can read it without running
anything.

- **Easiest way:** Open it in **VS Code** (if installed) - just double-click
  the file, or drag it into VS Code. VS Code has built-in notebook viewing.
- **On GitHub:** Once this project is pushed to GitHub, `.ipynb` files render
  automatically with all outputs visible - no setup needed.

## 3. Want to re-run or modify the analysis?

The project has its own Python environment already set up (`venv/` folder), so
no need to install Python packages globally.

Open Terminal, then:

```bash
cd "/Users/laxmisingh/Development/Github Projects/01-rwe-treatment-outcomes-analysis"

# Activate the project's Python environment
source venv/bin/activate

# Launch Jupyter to open and run the notebook interactively
jupyter notebook notebooks/analysis.ipynb
```

This opens Jupyter in your web browser. You can run cells one by one (Shift +
Enter) or re-run the whole notebook (Run > Run All Cells).

When done, close the browser tab and press `Ctrl + C` in Terminal, then type
`deactivate` to exit the environment.

## 4. Folder Map

| File/Folder | What it is |
|---|---|
| `README.md` | Main write-up - start here |
| `CLAUDE.md` | Internal project notes/decision log (for Claude + your reference) |
| `linkedin_post.md` | Draft LinkedIn posts |
| `visuals/` | Chart images used in the README/posts |
| `notebooks/analysis.ipynb` | The analysis code + results |
| `data/` | The datasets used (synthetic, no real patient data) |
| `venv/` | Python environment (don't need to touch this) |

## 5. Don't have Jupyter or VS Code?

- **VS Code** (free): https://code.visualstudio.com - install the "Jupyter"
  and "Python" extensions, then open this folder.
- Or just read `README.md` and the images in `visuals/` - that covers the full
  story without needing to run anything.
