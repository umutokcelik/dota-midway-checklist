# dota-midway-checklist

A small checklist app for tracking the 21 antique items in Dota 2's new game mode. Each item shows the components it needs, with icons.

## Requirements

- Windows
- [Python 3](https://www.python.org/downloads/) (tkinter comes with the standard installer; no extra packages needed)

## Download

With git:

```powershell
git clone https://github.com/umutokcelik/dota-midway-checklist.git
```

Without git: on the GitHub page, click **Code → Download ZIP** and extract it to a folder.

## Run

Double-click `antique_checklist.pyw`, or run:

```powershell
pythonw antique_checklist.pyw
```

If the file opens in Notepad instead, right-click it and choose **Open with → Python**.

## Usage

- Click the checkbox (or anywhere on the row) to mark an item as collected; the row turns green.
- **Always on top** keeps the window above other windows.
- **Hide completed** hides the items you've already collected.
- The counter at the top shows your progress (e.g. `11/21`).
- Your checks, settings and window position are saved automatically to `state.json`, so you pick up where you left off.

Item icons are from the [Dota 2 Fandom wiki](https://dota2.fandom.com).
