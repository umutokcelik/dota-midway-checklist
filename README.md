# dota-midway-checklist

A small checklist app for tracking the 21 antique items in Dota 2's new game mode. Each item shows the components it needs, with icons.

## macOS

Download the disk image for your Mac from a successful **Build macOS app** run under Actions. Choose `arm64` for Apple Silicon or `x86_64` for Intel. Open the disk image, drag **Dota Midway Checklist** into Applications, then launch it. The app bundle includes Python and Tk.

These builds are ad-hoc signed and have no Apple notarization. macOS may ask you to approve the app in **System Settings → Privacy & Security**. [Apple’s instructions for opening an app from an identified source](https://support.apple.com/en-us/102445) explain the first-launch prompt and approval steps.

To run from source, install [Python 3 for macOS](https://www.python.org/downloads/macos/) with Tkinter, then run `python3 antique_checklist.pyw` in the repository folder. To build the same disk image from source using [uv](https://docs.astral.sh/uv/):

```sh
uv run --no-project --python 3.13.12 --with 'pyinstaller==6.19.0' bash build-macos.sh
```

## Windows

Install [Python 3](https://www.python.org/downloads/) with Tkinter, then clone the repo or download it using **Code → Download ZIP**.

```powershell
git clone https://github.com/umutokcelik/dota-midway-checklist.git
cd dota-midway-checklist
pythonw antique_checklist.pyw
```

You can also double-click `antique_checklist.pyw`. If the file opens in Notepad, right-click it and choose **Open with → Python**.

## Usage

- Click the checkbox (or anywhere on the row) to mark an item as collected; the row turns green.
- **Always on top** keeps the checklist above ordinary windows. Use Dota in windowed mode when you want the checklist visible alongside the game.
- **Hide completed** hides the items you've already collected.
- The counter at the top shows your progress (e.g. `11/21`).
- Your checks, settings and window position are saved automatically to `state.json`. On Windows the file lives beside the script. On macOS it lives in `~/Library/Application Support/Dota Midway Checklist/`. When running from source on macOS, the app reads a `state.json` beside the script if you have no saved Mac state yet.

Item icons are from the [Dota 2 Fandom wiki](https://dota2.fandom.com).
