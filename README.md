# mkga — Editable previews for Konqueror

This utility brings back KDE's belowed "swiss knife" app Konqueror's "advanced text editor" pluging to be able to edit any text file in preview mode. For some reason, this feature was disabled in 2011. Thanks to GPT-6.3 Astra, now we got it back.

Edit a writable text file in **Embedded Advanced Text Editor** and press **Ctrl+S**.
The Python CLI installs a native Qt plugin and two menu entries for the current
user. It leaves system packages and file associations unchanged.

## Install

Tested on Konqueror 23.08.5 with KatePart 5.115 on x86-64 Ubuntu-based Linux.
Requires Python 3.9+, Qt 5, KDE Frameworks 5 and the Debian-style KatePart path
`/usr/lib/x86_64-linux-gnu/qt5/plugins/kf5/parts/katepart.so`. KF6 is unsupported.
Run as your desktop user in a Python environment with pip.

```sh
(cd dist && python -m pip install ./mkga-1.0.0-py3-none-linux_x86_64.whl)
mkga enable
mkga status
```

Close every Konqueror window first, then open Konqueror from the KDE menu.
Choose the Embedded Advanced Text Editor preview for a writable file.
Launching /usr/bin/konqueror directly can start a stock process that subsequent
windows reuse. Status checks the installed files, not the running process.
Use `python -m mkga` in place of the command if needed.

## Remove

```sh
mkga disable
python -m pip uninstall mkga
```

Restart Konqueror. Disable removes matching launcher and plugin files, including
the original manual installation if identical. It preserves recovery files and
refuses to replace modified files. Pip uninstall alone leaves KDE integration in place.

## Notes

The wrapper requests a read/write KatePart when Konqueror asks for a preview.
Save before navigating or closing. Konqueror may skip the save prompt. The plugin
keeps an in-memory copy of modified text and attempts to write unsaved text as a
private UTF-8 file under the application's local data recovery directory when the
document is destroyed. These copies may contain sensitive text and remain until
you remove them. Recovery is best effort and does not protect against crashes.
Large documents may be slower. Test on a copy before editing important files.

The source archive includes the same prebuilt plugin as the wheel, its C++ source
and Kate metadata. Building the wheel repackages the binary. To rebuild the plugin
on the target system, install g++, pkg-config, qtbase5-dev, libkf5texteditor-dev
and libkf5parts-dev, then run `bash rebuild.sh` from the project directory.
Run `python -m build` to create distributions and `python -m unittest discover -s tests`
to test the installer on a compatible desktop.
