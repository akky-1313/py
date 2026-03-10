import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from .template_manager import TemplateManager
from .generator import VBAGenerator


class VBAToolApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("VBA ローコードツール")
        self.geometry("1100x680")
        self.resizable(True, True)

        self._mgr = TemplateManager()
        self._gen = VBAGenerator()

        # 現在選択中のテンプレートと入力ウィジェット
        self._current_template: dict | None = None
        self._param_widgets: dict[str, tk.StringVar] = {}

        self._build_ui()
        self._refresh_template_list()

    # ------------------------------------------------------------------ UI構築

    def _build_ui(self) -> None:
        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=0)
        self.columnconfigure(2, weight=1)
        self.rowconfigure(0, weight=1)

        # --- 左ペイン: カテゴリ・テンプレートリスト ---
        left = ttk.Frame(self, padding=4)
        left.grid(row=0, column=0, sticky="nsew")
        left.rowconfigure(1, weight=1)

        ttk.Label(left, text="テンプレート一覧", font=("", 10, "bold")).grid(
            row=0, column=0, sticky="w", pady=(0, 4)
        )

        self._tree = ttk.Treeview(left, selectmode="browse", show="tree", width=220)
        self._tree.grid(row=1, column=0, sticky="nsew")
        scroll_left = ttk.Scrollbar(left, orient="vertical", command=self._tree.yview)
        scroll_left.grid(row=1, column=1, sticky="ns")
        self._tree.configure(yscrollcommand=scroll_left.set)
        self._tree.bind("<<TreeviewSelect>>", self._on_template_select)

        ttk.Separator(self, orient="vertical").grid(
            row=0, column=0, sticky="nse", padx=(228, 0)
        )

        # --- 中央ペイン: パラメータ入力フォーム ---
        mid = ttk.Frame(self, padding=8)
        mid.grid(row=0, column=1, sticky="nsew")
        mid.columnconfigure(1, weight=1)

        ttk.Label(mid, text="パラメータ入力", font=("", 10, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 8)
        )

        self._param_frame = ttk.Frame(mid)
        self._param_frame.grid(row=1, column=0, columnspan=2, sticky="nsew")
        self._param_frame.columnconfigure(1, weight=1)

        self._desc_label = ttk.Label(
            mid, text="", wraplength=280, foreground="gray", justify="left"
        )
        self._desc_label.grid(row=2, column=0, columnspan=2, sticky="w", pady=(8, 0))

        self._add_btn = ttk.Button(
            mid, text="▶ コードを追加", command=self._on_add_code, state="disabled"
        )
        self._add_btn.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(12, 0))

        ttk.Separator(self, orient="vertical").grid(
            row=0, column=1, sticky="nse", padx=(0, 0)
        )

        # --- 右ペイン: コードプレビュー ---
        right = ttk.Frame(self, padding=8)
        right.grid(row=0, column=2, sticky="nsew")
        right.columnconfigure(0, weight=1)
        right.rowconfigure(1, weight=1)

        header = ttk.Frame(right)
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(0, weight=1)

        ttk.Label(header, text="生成されたVBAコード", font=("", 10, "bold")).grid(
            row=0, column=0, sticky="w"
        )

        btn_frame = ttk.Frame(header)
        btn_frame.grid(row=0, column=1, sticky="e")
        ttk.Button(btn_frame, text="コピー", command=self._on_copy, width=8).pack(
            side="left", padx=2
        )
        ttk.Button(btn_frame, text="保存", command=self._on_save, width=8).pack(
            side="left", padx=2
        )
        ttk.Button(btn_frame, text="クリア", command=self._on_clear, width=8).pack(
            side="left", padx=2
        )

        self._code_text = tk.Text(
            right,
            font=("Courier New", 10),
            wrap="none",
            bg="#1e1e1e",
            fg="#d4d4d4",
            insertbackground="white",
            relief="flat",
            padx=6,
            pady=6,
        )
        self._code_text.grid(row=1, column=0, sticky="nsew", pady=(6, 0))

        scroll_y = ttk.Scrollbar(right, orient="vertical", command=self._code_text.yview)
        scroll_y.grid(row=1, column=1, sticky="ns", pady=(6, 0))
        scroll_x = ttk.Scrollbar(right, orient="horizontal", command=self._code_text.xview)
        scroll_x.grid(row=2, column=0, sticky="ew")
        self._code_text.configure(
            yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set
        )

    # ------------------------------------------------------------------ ツリー

    def _refresh_template_list(self) -> None:
        self._tree.delete(*self._tree.get_children())
        for category in self._mgr.get_categories():
            cat_node = self._tree.insert("", "end", text=f"  {category}", open=True)
            for tmpl in self._mgr.get_templates(category):
                self._tree.insert(cat_node, "end", iid=tmpl["id"], text=f"    {tmpl['name']}")

    # ------------------------------------------------------------------ イベント

    def _on_template_select(self, _event) -> None:
        selected = self._tree.selection()
        if not selected:
            return
        tmpl_id = selected[0]
        tmpl = self._mgr.get_template(tmpl_id)
        if tmpl is None:
            # カテゴリノードが選択された場合は無視
            return
        self._current_template = tmpl
        self._build_param_form(tmpl)
        self._desc_label.config(text=tmpl.get("description", ""))
        self._add_btn.config(state="normal")

    def _build_param_form(self, tmpl: dict) -> None:
        for widget in self._param_frame.winfo_children():
            widget.destroy()
        self._param_widgets.clear()

        for row_idx, param in enumerate(tmpl.get("params", [])):
            ttk.Label(self._param_frame, text=param["label"] + ":").grid(
                row=row_idx, column=0, sticky="w", pady=3, padx=(0, 8)
            )
            var = tk.StringVar(value=param.get("default", ""))
            entry = ttk.Entry(self._param_frame, textvariable=var, width=28)
            entry.grid(row=row_idx, column=1, sticky="ew", pady=3)
            self._param_widgets[param["name"]] = var

    def _on_add_code(self) -> None:
        if self._current_template is None:
            return
        params = {name: var.get() for name, var in self._param_widgets.items()}
        try:
            code = self._gen.generate(self._current_template, params)
        except KeyError as e:
            messagebox.showerror("エラー", f"パラメータが不足しています: {e}")
            return

        current = self._code_text.get("1.0", "end-1c")
        separator = "\n\n" if current.strip() else ""
        self._code_text.insert("end", separator + code)
        self._code_text.see("end")

    def _on_copy(self) -> None:
        code = self._code_text.get("1.0", "end-1c")
        if not code.strip():
            messagebox.showinfo("情報", "コードがありません。")
            return
        self.clipboard_clear()
        self.clipboard_append(code)
        messagebox.showinfo("コピー完了", "コードをクリップボードにコピーしました。")

    def _on_save(self) -> None:
        code = self._code_text.get("1.0", "end-1c")
        if not code.strip():
            messagebox.showinfo("情報", "保存するコードがありません。")
            return
        filepath = filedialog.asksaveasfilename(
            defaultextension=".bas",
            filetypes=[("VBAモジュール", "*.bas"), ("テキストファイル", "*.txt"), ("すべて", "*.*")],
            title="VBAコードを保存",
        )
        if not filepath:
            return
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(code)
        messagebox.showinfo("保存完了", f"保存しました:\n{filepath}")

    def _on_clear(self) -> None:
        if messagebox.askyesno("確認", "生成されたコードをすべてクリアしますか？"):
            self._code_text.delete("1.0", "end")
