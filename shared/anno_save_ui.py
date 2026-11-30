"""Apply the Organizer palette and typography to the save manager."""
from shared.anno_ui import apply_theme as apply_common_theme


def apply_theme(root):
    """Use the Organizer palette and typography for the standalone save manager."""
    style = apply_common_theme(root)
    style.configure('Accent.TButton', background='#cba56a', foreground='#171b22',
                    font=('Segoe UI', 10, 'bold'))
    style.map('Accent.TButton', background=[('disabled', '#3c424c'), ('active', '#dfb875')],
              foreground=[('disabled', '#89919d')])
    style.configure('LanguageSelected.TButton', background='#cba56a', foreground='#171b22',
                    font=('Segoe UI', 10, 'bold'))
    style.map('LanguageSelected.TButton', background=[('active', '#dfb875')],
              foreground=[('disabled', '#89919d')])
    style.map('TEntry', fieldbackground=[('disabled', '#20252d')],
              foreground=[('disabled', '#89919d')])
    style.configure('TCombobox', fieldbackground='#181c22', background='#3c424c',
                    foreground='#e5e7eb', arrowcolor='#e5e7eb', padding=5)
    style.map('TCombobox', fieldbackground=[('disabled', '#20252d'), ('readonly', '#181c22')],
              foreground=[('disabled', '#89919d'), ('readonly', '#e5e7eb')])
    root.option_add('*TCombobox*Listbox.background', '#181c22')
    root.option_add('*TCombobox*Listbox.foreground', '#e5e7eb')
    root.option_add('*TCombobox*Listbox.selectBackground', '#cba56a')
    root.option_add('*TCombobox*Listbox.selectForeground', '#171b22')
    style.configure('Treeview', background='#181c22', fieldbackground='#181c22', foreground='#e5e7eb',
                    bordercolor='#3c424c', lightcolor='#3c424c', darkcolor='#3c424c', rowheight=26)
    style.map('Treeview', background=[('selected', '#cba56a')], foreground=[('selected', '#171b22')])
    style.configure('Treeview.Heading', background='#3c424c', foreground='#e5e7eb',
                    bordercolor='#3c424c', lightcolor='#3c424c', darkcolor='#3c424c', padding=(6, 5))
    style.map('Treeview.Heading', background=[('active', '#505966')])
    style.configure('Vertical.TScrollbar', background='#3c424c', troughcolor='#181c22',
                    arrowcolor='#e5e7eb', bordercolor='#20252d', lightcolor='#3c424c', darkcolor='#3c424c')
    style.map('Vertical.TScrollbar', background=[('active', '#505966')])
    return style
