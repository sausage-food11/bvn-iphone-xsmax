/*
 * Copyright (C) 2021-2026, 5DPLAY Game Studio
 * Licensed under GNU General Public License v3.0 (GPL-3.0)
 * Customized via Vibe-Code Studio for iPhone XS Max
 */

package net.play5d.game.bvn.mob.data {
import net.play5d.game.bvn.data.vos.KeyConfigVO;
import net.play5d.game.bvn.interfaces.IExtendConfig;
import net.play5d.game.bvn.mob.input.InputManager;

public class ExtendConfig implements IExtendConfig {
    public var screenMode:int                    = 1;
    public var joyMenuConfig:KeyConfigVO         = new KeyConfigVO(0);
    public var joy1Config:KeyConfigVO            = new KeyConfigVO(1);
    public var screenPadConfig:ScreenPadConfigVO = new ScreenPadConfigVO();

    public function toSaveObj():Object {
        var o:Object      = {};
        o.screenMode      = screenMode;
        o.joyMenuConfig   = joyMenuConfig.toSaveObj();
        o.joy1Config      = joy1Config.toSaveObj();
        o.screenPadConfig = screenPadConfig.toObj();

        return o;
    }

    public function readSaveObj(obj:Object):void {
        if (!obj) {
            return;
        }
        if (obj.screenMode != undefined) {
            screenMode = obj.screenMode;
        }
        joyMenuConfig.readSaveObj(obj.joyMenuConfig);
        joy1Config.readSaveObj(obj.joy1Config);
        screenPadConfig.readObj(obj.screenPadConfig);
    }

    public function updateJoyConfig():void {
        if (InputManager.I.joy_menu) {
            InputManager.I.joy_menu.setConfig(joyMenuConfig);
        }
        if (InputManager.I.joy_p1) {
            InputManager.I.joy_p1.setConfig(joy1Config);
        }
    }
}
}
