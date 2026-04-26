"""
main.py
Entry point — run this file to launch the application.

    python main.py
"""

import tkinter as tk
from gui.app import TrafficApp


def main() -> None:
    root = tk.Tk()
    app = TrafficApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
