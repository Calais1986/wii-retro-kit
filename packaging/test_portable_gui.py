"""Construct the real GUI with the isolated runtime, without entering its event loop."""
import pathlib
import sys
import os
dll_scope = os.add_dll_directory(str(pathlib.Path(sys.executable).parent))
import tkinter as tk
import installer

root = pathlib.Path(__file__).resolve().parent
assert pathlib.Path(sys.executable).resolve().parent == root / "runtime"
assert sys.flags.isolated
def once(self):
    self.update_idletasks()
    assert "Wii Retro Kit" in self.title()
    self.update()
    self.destroy()
tk.Tk.mainloop = once
installer.gui()
print("Portable GUI constructed successfully")
