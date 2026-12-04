/*
 * Copyright (C) 2021-2026, 5DPLAY Game Studio / iOS XS Max Community Adaptation
 * Licensed under GNU General Public License v3.0 (GPL-3.0)
 */

package net.play5d.game.bvn.mob.ios {
import flash.system.Capabilities;

import net.play5d.game.bvn.mob.RootSprite;

/**
 * Tính toán vùng an toàn (Safe Area) cho iPhone màn hình tai thỏ / OLED 19.5:9
 * đặc biệt tối ưu cho iPhone XS Max (2688 x 1242 px @3x, 458 PPI):
 * - Lề trái/phải tránh Tai thỏ (Notch 44pt = 132px) & góc bo tròn OLED
 * - Lề dưới tránh thanh Home Indicator (21pt = 63px)
 */
public class IOSDeviceSafeArea {

    /** Hệ số lề ngang mặc định (cm) cho tai thỏ iPhone XS Max (~0.78 cm ≈ 140 px @458 DPI) */
    public static var SAFE_HORIZONTAL_CM:Number = 0.78;

    /** Hệ số lề dưới mặc định (cm) tránh thanh vuốt Home Indicator (~0.36 cm ≈ 65 px @458 DPI) */
    public static var SAFE_BOTTOM_CM:Number     = 0.36;

    /** Hệ số lề trên mặc định (cm) */
    public static var SAFE_TOP_CM:Number        = 0.18;

    /**
     * Kiểm tra thiết bị đang chạy iOS hoặc màn hình siêu rộng >= 19:9 (như iPhone XS Max 2.164:1).
     */
    public static function isNotchedWideScreen():Boolean {
        var isIOS:Boolean = Capabilities.version.indexOf('IOS') == 0 ||
                            Capabilities.os.indexOf('iPhone') != -1;
        var w:Number      = RootSprite.FULL_SCREEN_SIZE.x;
        var h:Number      = RootSprite.FULL_SCREEN_SIZE.y;
        var ratio:Number  = h > 0 ? (w / h) : 1.77;

        return isIOS || ratio >= 1.92;
    }

    /**
     * Trả về độ dịch lề ngang an toàn (cm) cộng thêm vào vị trí nút ảo.
     */
    public static function horizontalMarginCm():Number {
        return isNotchedWideScreen() ? SAFE_HORIZONTAL_CM : 0;
    }

    /**
     * Trả về độ dịch lề dưới an toàn (cm) tránh thanh Home Indicator iOS.
     */
    public static function bottomMarginCm():Number {
        return isNotchedWideScreen() ? SAFE_BOTTOM_CM : 0;
    }

    /**
     * Trả về độ dịch lề trên an toàn (cm).
     */
    public static function topMarginCm():Number {
        return isNotchedWideScreen() ? SAFE_TOP_CM : 0;
    }
}
}
