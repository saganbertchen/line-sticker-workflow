#!/usr/bin/env python3
"""唯讀檢查 LINE 靜態貼圖 ZIP；不解壓到磁碟、不連網。"""
import argparse
from io import BytesIO
from pathlib import Path
import re
import struct
from zipfile import BadZipFile, ZipFile
import zlib

PNG = b"\x89PNG\r\n\x1a\n"
NUMBER = re.compile(r"[0-9]{2}\.png")
COUNTS = {8, 16, 24, 32, 40}
FIXED = {"main.png": (240, 240), "tab.png": (96, 74)}


def png_info(data):
    """檢查 PNG 區塊 CRC、檔頭及透明資訊。"""
    if not data.startswith(PNG):
        raise ValueError("不是 PNG")
    pos, chunks = 8, {}
    while pos + 12 <= len(data):
        n, tag = struct.unpack_from(">I4s", data, pos)
        end = pos + n + 12
        if end > len(data):
            raise ValueError("PNG 區塊截斷")
        payload = data[pos + 8: end - 4]
        crc = struct.unpack_from(">I", data, end - 4)[0]
        if zlib.crc32(tag + payload) != crc:
            raise ValueError("PNG 區塊 CRC 錯誤")
        if pos == 8 and tag != b"IHDR":
            raise ValueError("缺少 PNG 檔頭")
        chunks.setdefault(tag, payload)
        pos = end
        if tag == b"IEND":
            break
    if pos != len(data) or any(k not in chunks for k in (b"IHDR", b"IDAT", b"IEND")):
        raise ValueError("PNG 結構不完整或含尾端資料")
    header = chunks[b"IHDR"]
    if len(header) != 13:
        raise ValueError("PNG 檔頭長度錯誤")
    w, h, _, color, _, _, _ = struct.unpack(">IIBBBBB", header)
    phys = chunks.get(b"pHYs", b"")
    dpi = None
    if len(phys) == 9 and phys[8] == 1:
        dpi = min(struct.unpack(">II", phys[:8])) * 0.0254
    return w, h, color, color == 6 or b"tRNS" in chunks, dpi, b"acTL" in chunks


def validate(path):
    """只讀取允許的 PNG；回報錯誤與需人工確認的事項。"""
    errors, notes = [], []
    try:
        from PIL import Image
    except ImportError:
        Image = None
        notes.append("未安裝 Pillow：未驗證解碼、實際透明度及留白，請人工檢查。")
    if path.stat().st_size >= 60_000_000:
        return ["ZIP 須小於 60 MB。"], notes, 0
    with ZipFile(path) as archive:
        entries = archive.infolist()
        names = [entry.filename for entry in entries]
        supported = [name for name in names if NUMBER.fullmatch(name)]
        count = len(supported)
        if len(names) != len(set(names)):
            errors.append("ZIP 內有重複檔名。")
        if count not in COUNTS:
            errors.append(f"貼圖張數不符：{count}；必須是 8、16、24、32 或 40。")
        expected = set(FIXED) | {f"{n:02d}.png" for n in range(1, count + 1)}
        if set(names) != expected:
            errors.append("ZIP 根目錄僅能放連續編號的 PNG、main.png 與 tab.png。")
        if errors:
            return errors, notes, count
        for entry in entries:
            name = entry.filename
            if entry.file_size > 1_000_000:
                errors.append(f"{name} 超過 1 MB。")
                continue
            try:
                data = archive.read(entry)
                w, h, color, alpha, dpi, animated = png_info(data)
                size_ok = (w, h) == FIXED[name] if name in FIXED else (
                    0 < w <= 370 and 0 < h <= 320 and w % 2 == h % 2 == 0
                )
                if not size_ok:
                    errors.append(f"{name} 尺寸不符：{w}×{h}。")
                if color not in (2, 6) or not alpha or animated:
                    errors.append(f"{name} 必須是含透明度的 RGB 靜態 PNG。")
                if dpi is None or dpi < 71.95:
                    errors.append(f"{name} 未標記至少 72 dpi。")
                if Image and size_ok:
                    with Image.open(BytesIO(data)) as picture:
                        layer = picture.convert("RGBA").getchannel("A")
                        box = layer.getbbox()
                        if not box or layer.getextrema()[0] != 0:
                            errors.append(f"{name} 圖案全透明或沒有完全透明的像素。")
                        elif min(box[0], box[1], w - box[2], h - box[3]) < 8:
                            notes.append(f"{name} 有一邊留白少於 8 px，請目視確認。")
            except (BadZipFile, OSError, RuntimeError, ValueError) as error:
                errors.append(f"{name}：{error}")
    return errors, notes, count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path, help="LINE 靜態貼圖 ZIP")
    args = parser.parse_args()
    try:
        errors, notes, count = validate(args.zip)
    except (BadZipFile, OSError) as error:
        parser.exit(1, f"無法讀取 ZIP：{error}\n")
    for note in notes:
        print("提醒：", note)
    for error in errors:
        print("錯誤：", error)
    if errors:
        return 1
    print(f"結構檢查通過：{count} 張貼圖、1 張主圖、1 張聊天小圖。")
    print("仍需目視檢查圖稿、文字與權利；通過此工具不等於 LINE 已收件或核准。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
