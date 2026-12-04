#!/usr/bin/env python3
"""
Tạo đầy đủ bộ icon chuẩn iOS (bao gồm @3x 180x180 cho iPhone XS Max + 1024x1024)
và biên dịch LaunchScreen.storyboard -> LaunchScreen.storyboardc bằng Xcode ibtool
để iOS kích hoạt độ phân giải gốc 2688 x 1242 (@3x Super Retina 19.5:9) toàn màn hình,
không bị viền đen 16:9 kiểu ứng dụng cũ!
"""

import os
import sys
import shutil
import subprocess

ICON_SIZES = [36, 48, 57, 60, 72, 76, 80, 87, 96, 114, 120, 144, 152, 167, 180, 512, 1024]

LAUNCH_STORYBOARD_XML = """<?xml version="1.0" encoding="UTF-8"?>
<document type="com.apple.InterfaceBuilder3.CocoaTouch.Storyboard.XIB" version="3.0" toolsVersion="21507" targetRuntime="iOS.CocoaTouch" propertyAccessControl="none" useAutolayout="YES" launchScreen="YES" useTraitCollections="YES" useSafeAreas="YES" colorMatched="YES" initialViewController="BVN-Launch-VC">
    <device id="retina6_5" orientation="landscape" appearance="dark"/>
    <dependencies>
        <plugIn identifier="com.apple.InterfaceBuilder.IBCocoaTouchPlugin" version="21505"/>
        <capability name="Safe area layout guides" minToolsVersion="9.0"/>
        <capability name="documents saved in the Xcode 8 format" minToolsVersion="8.0"/>
    </dependencies>
    <scenes>
        <scene sceneID="BVN-Scene-1">
            <objects>
                <viewController id="BVN-Launch-VC" sceneMemberID="viewController">
                    <view key="view" contentMode="scaleToFill" id="BVN-Root-View">
                        <rect key="frame" x="0.0" y="0.0" width="896" height="414"/>
                        <autoresizingMask key="autoresizingMask" widthSizable="YES" heightSizable="YES"/>
                        <viewLayoutGuide key="safeArea" id="BVN-Safe-Area"/>
                        <color key="backgroundColor" red="0.0" green="0.0" blue="0.0" alpha="1" colorSpace="custom" customColorSpace="sRGB"/>
                    </view>
                </viewController>
                <placeholder placeholderIdentifier="IBFirstResponder" id="BVN-First-Responder" userLabel="First Responder" sceneMemberID="firstResponder"/>
            </objects>
        </scene>
    </scenes>
</document>
"""


def main() -> None:
    repo_root = os.path.abspath(sys.argv[1])
    drawable_dir = os.path.join(repo_root, "SHELL_Mob", "drawable")
    icon_dir = os.path.join(drawable_dir, "icon")
    src_icon = os.path.join(icon_dir, "144x144.png")

    if not os.path.exists(src_icon):
        raise FileNotFoundError(f"Không tìm thấy icon gốc: {src_icon}")

    for sz in ICON_SIZES:
        out_png = os.path.join(icon_dir, f"{sz}x{sz}.png")
        if os.path.exists(out_png):
            continue
        if shutil.which("sips"):
            subprocess.run(
                ["sips", "-z", str(sz), str(sz), src_icon, "--out", out_png],
                check=True,
                stdout=subprocess.DEVNULL,
            )
        else:
            shutil.copyfile(src_icon, out_png)

    sb_src = os.path.join(repo_root, "out", "LaunchScreen.storyboard")
    os.makedirs(os.path.dirname(sb_src), exist_ok=True)
    with open(sb_src, "w", encoding="utf-8") as fp:
        fp.write(LAUNCH_STORYBOARD_XML)

    sb_out = os.path.join(drawable_dir, "LaunchScreen.storyboardc")
    if os.path.exists(sb_out):
        shutil.rmtree(sb_out)

    if shutil.which("ibtool"):
        print("[ios_assets] Đang biên dịch LaunchScreen.storyboardc cho iPhone XS Max (retina6_5 896x414 pt @3x)...")
        subprocess.run(["ibtool", "--compile", sb_out, sb_src], check=True)
        print(f"[ios_assets] Đã tạo {sb_out}")
    else:
        print("[ios_assets] Cảnh báo: không tìm thấy ibtool (chỉ có trên macOS runner).")


if __name__ == "__main__":
    main()
