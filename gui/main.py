from __future__ import annotations

import tkinter as tk

from .app import GalleryDLApp


def main() -> None:
    root = tk.Tk()
    GalleryDLApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
