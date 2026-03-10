class VBAGenerator:
    def generate(self, template: dict, params: dict) -> str:
        """テンプレートにパラメータを埋め込んでVBAコードを返す。"""
        code: str = template["code"]
        return code.format(**params)

    def wrap_in_sub(self, sub_name: str, code_blocks: list[str]) -> str:
        """複数のコードブロックをSubプロシージャに包んで返す。"""
        body = "\n\n".join(
            "\n".join("    " + line for line in block.splitlines())
            for block in code_blocks
        )
        return f"Sub {sub_name}()\n{body}\nEnd Sub"
