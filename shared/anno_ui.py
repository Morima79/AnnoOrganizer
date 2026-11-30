"""Shared Tk palette and typography for the Organizer and save manager."""
from tkinter import ttk


def apply_theme(root):
    """Apply common widget styles and return the style for application additions."""
    style = ttk.Style(root)
    style.theme_use('clam')
    style.configure('.', font=('Segoe UI', 10), background='#20252d', foreground='#e5e7eb')
    style.configure('TFrame', background='#20252d')
    style.configure('TLabel', background='#20252d', foreground='#e5e7eb')
    style.configure('Title.TLabel', font=('Segoe UI', 21, 'bold'), foreground='#dfb875')
    style.configure('Muted.TLabel', foreground='#b6bdc8')
    style.configure('TButton', padding=(10, 6), background='#3c424c')
    style.map('TButton', background=[('active', '#505966')], foreground=[('disabled', '#89919d')])
    style.configure('TEntry', fieldbackground='#181c22', foreground='#e5e7eb',
                    insertcolor='#ffffff', insertwidth=2, padding=5)
    style.configure('TCheckbutton', background='#20252d', foreground='#e5e7eb')
    style.map('TCheckbutton', background=[('active', '#20252d'), ('disabled', '#20252d')],
              foreground=[('disabled', '#89919d')])
    root.configure(background='#20252d')
    return style
