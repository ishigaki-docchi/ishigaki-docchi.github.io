# そば部門の更新（tools/update_category.py の soba 用の入口。毎週のタスクが使う）
# 使い方: python3 tools/update_soba.py 入力.json 2026-12-16
# ルール・入力の書式は tools/update_category.py を参照
import pathlib, runpy, sys
sys.argv = [sys.argv[0], "soba", *sys.argv[1:]]
runpy.run_path(str(pathlib.Path(__file__).with_name("update_category.py")), run_name="__main__")
