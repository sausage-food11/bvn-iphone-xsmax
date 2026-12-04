/*
 * Copyright (C) 2021-2026, 5DPLAY Game Studio
 * Licensed under GNU General Public License v3.0 (GPL-3.0)
 * Customized via Vibe-Code Studio for iPhone XS Max
 */

package net.play5d.game.bvn.mob.data {
public class ScreenPadConfigVO {
    public var joyMode:int                = 0;
    public var joyAlpha:Number            = 0.80;
    public var superSkillAutoHide:Boolean = false;
    public var specialAutoHide:Boolean    = false;
    public var bankaiAutoHide:Boolean     = false;
    public var joySet:Object              = null;

    public function setValueByKey(key:String, value:*):void {
        if (hasOwnProperty(key)) {
            this[key] = value;
        }
    }

    public function toObj():Object {
        return {
            joyMode           : joyMode,
            joyAlpha          : joyAlpha,
            superSkillAutoHide: superSkillAutoHide,
            specialAutoHide   : specialAutoHide,
            bankaiAutoHide    : bankaiAutoHide,
            joySet            : joySet
        };
    }

    public function readObj(o:Object):void {
        if (!o) {
            return;
        }
        if (o.joyMode != undefined) {
            joyMode = o.joyMode;
        }
        if (o.joyAlpha != undefined) {
            joyAlpha = o.joyAlpha;
        }
        if (o.superSkillAutoHide != undefined) {
            superSkillAutoHide = o.superSkillAutoHide;
        }
        if (o.specialAutoHide != undefined) {
            specialAutoHide = o.specialAutoHide;
        }
        if (o.bankaiAutoHide != undefined) {
            bankaiAutoHide = o.bankaiAutoHide;
        }
        if (o.joySet != undefined) {
            joySet = o.joySet;
        }
    }
}
}
