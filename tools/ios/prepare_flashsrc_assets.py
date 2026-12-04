#!/usr/bin/env python3
"""
Chuẩn bị tài nguyên FlashSrc (effect.swf, ui/*.swf, font/*.swf, shared/lib/swc/*.swc) cho CI GitHub Actions:
1. Tự động giải nén từ thư mục prebuilt/ nếu người dùng bỏ vào đó:
   - File .apk của Bleach vs Naruto 3.7 chính thức (APK thực chất là file ZIP chứa assets/ui/*.swf, assets/effect.swf, assets/font/*.swf!)
   - Hoặc file .zip xuất từ tools/script/publish.bat (Adobe Animate)
2. Tự động sinh bộ AS3 External Stub SWC (bvn_ui_stubs.swc) gồm đủ 65 class $...$ mà CORE_KernelLogic tham chiếu
   nếu chưa có *.swc trong shared/lib/swc (nhờ vậy KHÔNG cần cài Adobe Animate vẫn biên dịch được CORE_KernelLogic + SHELL_Mob!).
3. Tự động biên dịch 5 file font SWF (calibri.swf cho Tiếng Việt, microsoft_yahei.swf, v.v.) bằng mxmlc nếu thiếu.
4. Nếu allow_placeholder_ui=true và người dùng chưa bỏ APK/ZIP vào prebuilt/, sinh bộ SWF chẩn đoán nhẹ để test luồng ký IPA ngay lập tức.
"""

import os
import sys
import glob
import shutil
import subprocess
import zipfile

UI_SWFS = [
    "big_map", "common", "dialog", "fight", "game_over", "how2play",
    "language", "loading", "musou", "select", "setting", "title"
]

FONT_SWFS = [
    "calibri.swf",
    "microsoft_yahei.swf",
    "microsoft_jhenghei.swf",
    "meiryo.swf",
    "malgun_gothic.swf",
]

# Toàn bộ 65 class liên kết từ UI SWC được trích xuất chính xác từ CORE_KernelLogic
UI_LINKAGE_CLASSES = [
    ("$big_map$MC_bigMap", "MovieClip", []),
    ("$big_map$MC_cloud", "MovieClip", []),
    ("$common$MC_congratulations", "MovieClip", []),
    ("$common$MC_logo", "MovieClip", []),
    ("$common$MC_menuBtn", "MovieClip", ["bg"]),
    ("$common$MC_sltArrow", "MovieClip", []),
    ("$common$MC_transition", "MovieClip", []),
    ("$common$MC_winText", "MovieClip", []),
    ("$dialog$BTN_back", "SimpleButton", []),
    ("$dialog$MC_coinIco", "MovieClip", []),
    ("$dialog$MC_confirm", "MovieClip", []),
    ("$dialog$MC_dot", "MovieClip", []),
    ("$dialog$MC_musouTeamPanel", "MovieClip", []),
    ("$dialog$MC_selectFighterPanel", "MovieClip", ["ct_dots", "ct_face", "ct_list", "ct_money", "ct_name"]),
    ("$dialog$SP_faceUI", "Sprite", []),
    ("$fight$MC_energyBar", "MovieClip", ["barmc", "txtmc"]),
    ("$fight$MC_fightUI", "MovieClip", ["fzqi1", "fzqi2", "hits1", "hits2", "hpbarmc", "presentWinner", "startKOmc"]),
    ("$fight$MC_hpBar", "MovieClip", ["bar1", "bar2", "energy1", "energy2", "face1", "face2", "scoremc", "timemc", "win_p1", "win_p2"]),
    ("$fight$MC_hpBarFace", "MovieClip", ["ct"]),
    ("$fight$MC_hpBarFaceGroup", "MovieClip", ["face", "face2", "face3"]),
    ("$fight$MC_hpBarMc", "MovieClip", ["bar", "redbar"]),
    ("$fight$MC_hitsNumer", "MovieClip", []),
    ("$fight$MC_qiBar", "MovieClip", ["bar", "barmc", "facemc", "fzqibar", "readymc", "txtmc"]),
    ("$fight$MC_qiBarFzQi", "MovieClip", ["bar", "barmc", "facemc", "fzqibar", "readymc", "txtmc"]),
    ("$fight$MC_qiBarMc", "MovieClip", ["bar", "barmc", "facemc", "fzqibar", "readymc", "txtmc"]),
    ("$fight$MC_score", "MovieClip", ["ct"]),
    ("$fight$MC_scoreNumber", "MovieClip", []),
    ("$fight$MC_time", "MovieClip", ["wuxian"]),
    ("$fight$MC_timeNumber", "MovieClip", []),
    ("$fight$MC_win", "MovieClip", ["w1", "w2"]),
    ("$fight$SP_playerPos1", "Sprite", []),
    ("$fight$SP_playerPos2", "Sprite", []),
    ("$game_over$MC_stgGameOver", "MovieClip", []),
    ("$how2play$MC_movieHow2Play", "MovieClip", [
        "skip_btn", "txt_attack", "txt_bisha", "txt_dash", "txt_down",
        "txt_jump", "txt_left", "txt_right", "txt_skill", "txt_special", "txt_up"
    ]),
    ("$language$MC_base", "MovieClip", []),
    ("$language$MC_country", "MovieClip", ["c", "p"]),
    ("$language$MC_loadingBar", "MovieClip", ["bar"]),
    ("$language$MC_text", "MovieClip", []),
    ("$loading$BM_coverBackGround", "BitmapData", []),
    ("$loading$MC_loadingCover", "MovieClip", ["bar"]),
    ("$loading$MC_loadingFight", "MovieClip", ["sltui"]),
    ("$loading$MC_selectText", "MovieClip", []),
    ("$loading$MC_selectUI", "MovieClip", ["bar"]),
    ("$loading$MC_stageWinner", "MovieClip", []),
    ("$loading$SP_selectArrow1", "Sprite", []),
    ("$loading$SP_selectArrow2", "Sprite", []),
    ("$musou$MC_enemyHpBar", "MovieClip", []),
    ("$musou$MC_enemyHpBarFollow", "MovieClip", []),
    ("$musou$MC_energyBar", "MovieClip", ["bar", "energy_txtmc"]),
    ("$musou$MC_hpBarFace", "MovieClip", []),
    ("$musou$MC_hpBarGroup", "MovieClip", ["energybar", "facemc", "hpbar", "hpbar2", "little_hp_1", "little_hp_2", "qibar"]),
    ("$musou$MC_miniHpBar", "MovieClip", ["bar_hp", "bar_qi", "face"]),
    ("$musou$MC_ui", "MovieClip", ["bosshp_mc", "ct_enemybar", "hitsmc", "hpbarmc", "kos_mc", "time_mc", "wave_mc"]),
    ("$select$MC_selectItemMc", "MovieClip", ["mc"]),
    ("$select$MC_stgSelect", "MovieClip", []),
    ("$select$SP_ct", "Sprite", []),
    ("$select$SP_selectBarItemP1", "Sprite", []),
    ("$select$SP_selectBarItemP2", "Sprite", []),
    ("$select$SP_selectItem", "Sprite", ["ct", "more_bg", "warning"]),
    ("$select$SP_selectMap", "Sprite", ["bg", "ct", "kuang", "left_arrow", "right_arrow"]),
    ("$select$SP_selectMapText", "Sprite", []),
    ("$setting$MC_stgSetUI", "MovieClip", ["ichigo"]),
    ("$setting$SP_keySet", "Sprite", ["keysmc"]),
    ("$setting$SP_keySetDialog", "Sprite", ["ct_keyname", "ct_msg", "txt"]),
    ("$setting$SP_textArrow", "Sprite", []),
    ("$title$MC_stgTitle", "MovieClip", []),
]


def extract_archives_from_prebuilt(prebuilt_dir: str, repo_root: str) -> int:
    if not os.path.isdir(prebuilt_dir):
        return 0
    extracted = 0
    assets_dst = os.path.join(repo_root, "shared", "assets", "assets")
    swc_dst = os.path.join(repo_root, "shared", "lib", "swc")
    swf_lib_dst = os.path.join(repo_root, "shared", "lib", "swf")
    os.makedirs(assets_dst, exist_ok=True)
    os.makedirs(swc_dst, exist_ok=True)
    os.makedirs(swf_lib_dst, exist_ok=True)

    for archive in sorted(glob.glob(os.path.join(prebuilt_dir, "*.*"))):
        low = archive.lower()
        if not (low.endswith(".zip") or low.endswith(".apk") or low.endswith(".ipa")):
            continue
        print(f"[prepare_flashsrc] Đang kiểm tra gói tài nguyên: {archive}")
        with zipfile.ZipFile(archive, "r") as zf:
            for member in zf.namelist():
                if member.endswith("/"):
                    continue
                norm = member.replace("\\", "/")
                target = None
                if "shared/assets/assets/" in norm:
                    rel = norm.split("shared/assets/assets/", 1)[1]
                    target = os.path.join(assets_dst, rel)
                elif norm.startswith("assets/"):
                    rel = norm[len("assets/"):]
                    target = os.path.join(assets_dst, rel)
                elif "/assets/" in norm and (norm.endswith(".swf") or norm.endswith(".mp3") or norm.endswith(".png") or norm.endswith(".json")):
                    rel = norm.split("/assets/", 1)[1]
                    target = os.path.join(assets_dst, rel)
                elif norm.endswith(".swc") and "/ide/" not in norm:
                    target = os.path.join(swc_dst, os.path.basename(norm))
                elif os.path.basename(norm) in ("mob_ui.swf", "win_ui.swf"):
                    target = os.path.join(swf_lib_dst, os.path.basename(norm))

                if target:
                    os.makedirs(os.path.dirname(target), exist_ok=True)
                    with zf.open(member) as src, open(target, "wb") as dst:
                        shutil.copyfileobj(src, dst)
                    extracted += 1
    print(f"[prepare_flashsrc] Đã trích xuất {extracted} file từ prebuilt/")
    return extracted


def build_ui_stub_swc(flex_home: str, repo_root: str) -> None:
    swc_dir = os.path.join(repo_root, "shared", "lib", "swc")
    os.makedirs(swc_dir, exist_ok=True)
    existing = [f for f in glob.glob(os.path.join(swc_dir, "*.swc"))]
    if len(existing) >= 10:
        print(f"[prepare_flashsrc] Đã có {len(existing)} file SWC gốc trong shared/lib/swc, giữ nguyên.")
        return

    stub_src = os.path.join(repo_root, "out", "_ui_stubs_src")
    os.makedirs(stub_src, exist_ok=True)
    class_names = []

    for cname, base_type, fields in UI_LINKAGE_CLASSES:
        class_names.append(cname)
        as_path = os.path.join(stub_src, f"{cname}.as")
        if base_type == "BitmapData":
            code = f"""package {{
import flash.display.BitmapData;
public dynamic class {cname} extends BitmapData {{
    public function {cname}(width:int = 800, height:int = 600, transparent:Boolean = true, fillColor:uint = 0xFF111118) {{
        super(width, height, transparent, fillColor);
    }}
}}
}}
"""
        elif base_type == "SimpleButton":
            code = f"""package {{
import flash.display.SimpleButton;
public dynamic class {cname} extends SimpleButton {{
}}
}}
"""
        else:
            imp = f"flash.display.{base_type}"
            field_lines = "\n".join([f"    public var {f}:*;" for f in fields])
            code = f"""package {{
import {imp};
public dynamic class {cname} extends {base_type} {{
{field_lines}
}}
}}
"""
        with open(as_path, "w", encoding="utf-8") as fp:
            fp.write(code)

    out_swc = os.path.join(swc_dir, "bvn_ui_stubs.swc")
    compc = os.path.join(flex_home, "bin", "compc")
    cmd = [
        compc,
        "+configname=air",
        f"-source-path+={stub_src}",
        f"-include-sources+={stub_src}",
        f"-output={out_swc}",
    ]
    print("[prepare_flashsrc] Đang biên dịch bvn_ui_stubs.swc (65 UI Linkage Classes)...")
    subprocess.run(cmd, check=True)
    print(f"[prepare_flashsrc] Đã tạo {out_swc}")


def build_missing_font_swfs(flex_home: str, repo_root: str) -> None:
    font_dir = os.path.join(repo_root, "shared", "assets", "assets", "font")
    os.makedirs(font_dir, exist_ok=True)
    mxmlc = os.path.join(flex_home, "bin", "mxmlc")

    # Tìm một file .ttf hệ thống trên macOS / Linux để nhúng vào class 'font'
    candidate_ttfs = [
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    ttf_path = next((p for p in candidate_ttfs if os.path.exists(p) and p.endswith(".ttf")), None)
    if not ttf_path:
        print("[prepare_flashsrc] Bỏ qua tạo font SWF dự phòng vì không tìm thấy .ttf hệ thống.")
        return

    work_dir = os.path.join(repo_root, "out", "_font_gen")
    os.makedirs(work_dir, exist_ok=True)
    font_as = os.path.join(work_dir, "font.as")
    with open(font_as, "w", encoding="utf-8") as fp:
        fp.write(f"""package {{
import flash.display.Sprite;
import flash.text.Font;

public class font extends Sprite {{
    [Embed(source='{ttf_path}', fontName='BVNEmbeddedFont', mimeType='application/x-font', embedAsCFF='false')]
    public static var EmbeddedFontCls:Class;
    public function font() {{
        Font.registerFont(EmbeddedFontCls);
    }}
}}
}}
""")

    # LanguageStage gọi AssetManager.I.getClass('font', fontUrl) -> cần 'font' extends Font!
    font_cls_as = os.path.join(work_dir, "FontHolder.as")
    with open(font_as, "w", encoding="utf-8") as fp:
        fp.write(f"""package {{
import flash.text.Font;
[Embed(source='{ttf_path}', fontName='BVNFont', mimeType='application/x-font', embedAsCFF='false')]
public class font extends Font {{
}}
}}
""")
    with open(font_cls_as, "w", encoding="utf-8") as fp:
        fp.write("""package {
import flash.display.Sprite;
public class FontHolder extends Sprite {
    public var f:Class = font;
}
}
""")

    for fname in FONT_SWFS:
        target = os.path.join(font_dir, fname)
        if os.path.exists(target):
            continue
        print(f"[prepare_flashsrc] Đang tạo font SWF dự phòng: {fname}")
        subprocess.run([
            mxmlc,
            "+configname=air",
            "-swf-version=37",
            f"-source-path+={work_dir}",
            f"-output={target}",
            font_cls_as,
        ], check=True)


def verify_or_build_placeholder_swfs(flex_home: str, repo_root: str, allow_placeholder: bool) -> None:
    assets_root = os.path.join(repo_root, "shared", "assets", "assets")
    ui_dir = os.path.join(assets_root, "ui")
    os.makedirs(ui_dir, exist_ok=True)

    missing = []
    effect_swf = os.path.join(assets_root, "effect.swf")
    if not os.path.exists(effect_swf):
        missing.append("effect.swf")
    for u in UI_SWFS:
        if not os.path.exists(os.path.join(ui_dir, f"{u}.swf")):
            missing.append(f"ui/{u}.swf")

    if not missing:
        print("[prepare_flashsrc] TUYỆT VỜI! Đã có đầy đủ 100% effect.swf + 12 file ui/*.swf gốc!")
        return

    if not allow_placeholder:
        print("=" * 72)
        print("[THIẾU TÀI NGUYÊN FLASHSRC SWF GỐC]:", ", ".join(missing))
        print("Hãy bỏ file APK Bleach vs Naruto 3.7 chính thức (hoặc gói zip xuất từ publish.bat)")
        print("vào thư mục prebuilt/ trên GitHub rồi bấm Run workflow lại!")
        print("Hoặc bật tùy chọn allow_placeholder_ui=true khi chạy Actions để test đóng gói & ký IPA trước.")
        print("=" * 72)
        sys.exit(2)

    print("[prepare_flashsrc] Chế độ allow_placeholder_ui=true: Đang tạo SWF giữ chỗ để kiểm thử luồng build & ký IPA...")
    mxmlc = os.path.join(flex_home, "bin", "mxmlc")
    stub_src = os.path.join(repo_root, "out", "_ui_stubs_src")
    ph_dir = os.path.join(repo_root, "out", "_placeholder_swf")
    os.makedirs(ph_dir, exist_ok=True)

    all_refs = ", ".join([c[0] for c in UI_LINKAGE_CLASSES])
    holder_as = os.path.join(ph_dir, "PlaceholderSwfMain.as")
    with open(holder_as, "w", encoding="utf-8") as fp:
        fp.write(f"""package {{
import flash.display.MovieClip;
public dynamic class PlaceholderSwfMain extends MovieClip {{
    private static const KEEP:Array = [{all_refs}];
}}
}}
""")
    master_swf = os.path.join(ph_dir, "placeholder_master.swf")
    subprocess.run([
        mxmlc,
        "+configname=air",
        "-swf-version=37",
        f"-source-path+={stub_src}",
        f"-source-path+={ph_dir}",
        f"-output={master_swf}",
        holder_as,
    ], check=True)

    if not os.path.exists(effect_swf):
        shutil.copyfile(master_swf, effect_swf)
    for u in UI_SWFS:
        dst = os.path.join(ui_dir, f"{u}.swf")
        if not os.path.exists(dst):
            shutil.copyfile(master_swf, dst)


def main() -> None:
    if len(sys.argv) < 4:
        print("Usage: prepare_flashsrc_assets.py <FLEX_HOME> <REPO_ROOT> <PREBUILT_DIR> [allow_placeholder_ui]")
        sys.exit(1)

    flex_home = os.path.abspath(sys.argv[1])
    repo_root = os.path.abspath(sys.argv[2])
    prebuilt_dir = os.path.abspath(sys.argv[3])
    allow_ph = (len(sys.argv) >= 5 and sys.argv[4].lower() == "true")

    extract_archives_from_prebuilt(prebuilt_dir, repo_root)
    build_ui_stub_swc(flex_home, repo_root)
    build_missing_font_swfs(flex_home, repo_root)
    verify_or_build_placeholder_swfs(flex_home, repo_root, allow_ph)


if __name__ == "__main__":
    main()
