#!/usr/bin/env python3
"""Dawn of Spirits – indító: új játék vagy betöltés."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tkinter as tk
import adat as A
import motor
import gep
from ablak import Ablak


def indit(gyoker, jatek):
    for w in gyoker.winfo_children(): w.destroy()
    Ablak(gyoker, jatek)


def main():
    r = tk.Tk(); r.title("Dawn of Spirits"); r.geometry("520x470")
    tk.Label(r, text="DAWN OF SPIRITS", font=("Serif", 26, "bold")).pack(pady=(24, 2))
    tk.Label(r, text="Gathering Storm · Európa 1936–1945", font=("Sans", 12)).pack()
    tk.Label(r, text="Válassz országot (új játék):", font=("Sans", 11, "bold")).pack(pady=(18, 6))
    for kod in A.NAGYOK:
        d = A.NAGY[kod]
        def uj(k=kod):
            j = motor.Jatek(k); gep.kor_kezdete(j); indit(r, j)
        tk.Button(r, text=f"{d['nev']} – {d['szemely']}", width=40, command=uj, bg=d["szin"], fg="white",
                  font=("Sans", 11, "bold")).pack(pady=3)
    if os.path.exists(os.path.join(motor.MENTES, "mentes.json")):
        tk.Button(r, text="💾 Mentett játék folytatása", width=40,
                  command=lambda: indit(r, motor.Jatek.betolt())).pack(pady=(14, 3))
    r.mainloop()


if __name__ == "__main__":
    main()
