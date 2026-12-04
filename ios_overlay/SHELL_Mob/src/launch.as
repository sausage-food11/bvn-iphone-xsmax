/*
 * Copyright (C) 2021-2026, 5DPLAY Game Studio
 * Licensed under GNU General Public License v3.0 (GPL-3.0)
 * Patched for iPhone XS Max (Apple A12 Bionic 60fps + Offline Mode + On-screen iOS Diagnostic Overlay)
 */

package {
import flash.display.Bitmap;
import flash.display.Sprite;
import flash.display.StageAlign;
import flash.display.StageScaleMode;
import flash.events.Event;
import flash.events.KeyboardEvent;
import flash.events.UncaughtErrorEvent;
import flash.text.TextField;
import flash.text.TextFormat;
import flash.ui.Keyboard;

import net.play5d.game.bvn.GameConfig;
import net.play5d.game.bvn.MainGame;
import net.play5d.game.bvn.ctrler.AssetManager;
import net.play5d.game.bvn.data.GameData;
import net.play5d.game.bvn.data.GameQuality;
import net.play5d.game.bvn.interfaces.GameInterface;
import net.play5d.game.bvn.mob.GameInterfaceManager;
import net.play5d.game.bvn.mob.RootSprite;
import net.play5d.game.bvn.mob.ScreenRotator;
import net.play5d.game.bvn.mob.ctrls.GamePolyCtrl;
import net.play5d.game.bvn.mob.ctrls.MobileCtrler;
import net.play5d.game.bvn.mob.ctrls.UpdateCtrl;
import net.play5d.game.bvn.mob.screenpad.ScreenPadAsset;
import net.play5d.game.bvn.mob.screenpad.ScreenPadManager;
import net.play5d.game.bvn.mob.utils.Logger;
import net.play5d.game.bvn.mob.utils.UIAssetUtil;
import net.play5d.game.bvn.ui.fight.FightQiBarMode;
import net.play5d.game.bvn.ui.fight.FightUI;
import net.play5d.game.bvn.utils.AssetLoader;
import net.play5d.game.bvn.utils.GameLogger;
import net.play5d.game.bvn.utils.ResUtils;
import net.play5d.game.bvn.utils.SwfLib;
import net.play5d.game.bvn.utils.URL;
import net.play5d.game.bvn.utils.UiBitmap;
import net.play5d.kyo.utils.KyoTimerUtils;

[SWF(frameRate='60', backgroundColor='#000000')]
public class launch extends Sprite {
    public function launch() {
        GameLogger.setLogger(new Logger());
        if (loaderInfo) {
            loaderInfo.uncaughtErrorEvents.addEventListener(
                UncaughtErrorEvent.UNCAUGHT_ERROR,
                onUncaughtError
            );
        }
        if (stage) {
            initialize();
        }
        else {
            addEventListener(Event.ADDED_TO_STAGE, initialize);
        }
    }

    private var _startBitmap:Bitmap;
    private var _isActive:Boolean        = true;
    private var _assetLoader:AssetLoader = new AssetLoader();
    private var _reportingUncaught:Boolean;

    private function showStartPic():void {
        RootSprite.STAGE = stage;
        RootSprite.I.init(this);
        RootSprite.I.updateFullScreenSize();

        stage.addEventListener(Event.DEACTIVATE, activeHandler);
        stage.addEventListener(Event.ACTIVATE, activeHandler);

        UiBitmap.load('startup.png', function (bmp:Bitmap):void {
            _startBitmap        = bmp;
            _startBitmap.width  = RootSprite.FULL_SCREEN_SIZE.x;
            _startBitmap.height = RootSprite.FULL_SCREEN_SIZE.y;
            addChild(_startBitmap);
            initGame();
        }, function ():void {
            initGame();
        });
    }

    private function removeStartBitmap():void {
        if (_startBitmap) {
            try {
                removeChild(_startBitmap);
            }
            catch (e:Error) {
            }
            _startBitmap.bitmapData.dispose();
            _startBitmap = null;
        }
    }

    private function initGame():void {
        removeStartBitmap();

        stage.addEventListener(KeyboardEvent.KEY_DOWN, keyHandler);
        stage.addEventListener(Event.RESIZE, RootSprite.I.updateFullScreenSize);

        ResUtils.swfLib        = new SwfLib();
        AssetManager.I.setAssetLoader(_assetLoader);
        GameInterface.instance = new GameInterfaceManager();

        // Chip Apple A12 Bionic trên iPhone XS Max đủ mạnh chạy mượt HIGH (60 FPS)
        GameData.I.config.AI_level     = 2;
        GameData.I.config.quality      = GameQuality.HIGH;
        GameData.I.config.keyInputMode = 1;

        GameConfig.SHOW_HOW_TO_PLAY = false;

        URL.MARK = 'bvn_ios_xsmax_' + MainGame.VERSION;

        ScreenPadManager.initialize(stage, initUI);
    }

    private function initUI():void {
        GameLogger.debug('sys', 'initUI');
        UIAssetUtil.I.initialize(initGameConfig);
    }

    /** Chơi 100% Offline: không gọi máy chủ kiểm tra cập nhật bắt buộc */
    private function initGameConfig():void {
        var urls:Array = [];
        GamePolyCtrl.I.loadConfig(urls, buildGame);
    }

    private function buildGame():void {
        RootSprite.I.buildGame(initBackHandler, initFailHandler);
    }

    private function initBackHandler():void {
        ScreenPadManager.listen();
        FightUI.QI_BAR_MODE = FightQiBarMode.TOP;

        UpdateCtrl.I.update(null, updateBack);
    }

    private function updateBack():void {
        RootSprite.I.getMainGame().goMenu();
    }

    /**
     * Trên iOS, NativeApplication.nativeApplication.exit() bị hệ điều hành chặn (màn hình đen im lặng).
     * Thay bằng bảng chẩn đoán trực quan tiếng Việt ngay trên màn hình iPhone XS Max!
     */
    private function initFailHandler(msg:String):void {
        showDiagnosticOverlay(
            'KHÔNG TẢI ĐƯỢC TÀI NGUYÊN GIAO DIỆN GỐC (FlashSrc SWF)\n\n' +
            'Chi tiết: ' + (msg || 'Thiếu shared/assets/assets/ui/*.swf hoặc effect.swf') + '\n\n' +
            'Cách khắc phục nhanh: Hãy bỏ gói flashsrc_assets.zip (hoặc file APK BVN 3.7 gốc)\n' +
            'vào thư mục prebuilt/ trên GitHub rồi bấm Run workflow lại để đóng gói đủ UI gốc!'
        );
    }

    private function showDiagnosticOverlay(text:String):void {
        var panel:Sprite = new Sprite();
        panel.graphics.beginFill(0x120A1A, 0.96);
        panel.graphics.drawRect(0, 0, stage.stageWidth, stage.stageHeight);
        panel.graphics.endFill();

        var tf:TextField  = new TextField();
        var fmt:TextFormat = new TextFormat('_sans', 24, 0xFFCC66, true);
        fmt.leading       = 10;
        tf.defaultTextFormat = fmt;
        tf.wordWrap       = true;
        tf.multiline      = true;
        tf.width          = stage.stageWidth - 240;
        tf.height         = stage.stageHeight - 140;
        tf.x              = 120;
        tf.y              = 70;
        tf.text           = '[BVN iOS XS Max Diagnostic]\n\n' + text;

        panel.addChild(tf);
        addChild(panel);
    }

    private function onUncaughtError(event:UncaughtErrorEvent):void {
        if (_reportingUncaught) {
            return;
        }
        _reportingUncaught = true;
        GameLogger.error('sys', 'uncaught: ' + UncaughtText(event));
    }

    private function initialize(e:Event = null):void {
        removeEventListener(Event.ADDED_TO_STAGE, initialize);
        STAGE = stage;

        stage.align     = StageAlign.TOP_LEFT;
        stage.scaleMode = StageScaleMode.NO_SCALE;

        GameConfig.TOUCH_MODE     = true;
        GameConfig.TOUCH_BACK_BTN = ScreenPadAsset.cancel;

        ScreenRotator.I.init(stage);

        showStartPic();
    }

    private function activeHandler(e:Event):void {
        if (e.type == Event.DEACTIVATE) {
            if (!_isActive) {
                return;
            }
            _isActive = false;
            GameLogger.debug('sys', 'pause');
            KyoTimerUtils.pauseAllTimer();
            MobileCtrler.I.pause();
        }
        else {
            if (_isActive) {
                return;
            }
            _isActive = true;
            GameLogger.debug('sys', 'resume');
            KyoTimerUtils.resumeAllTimer();
            MobileCtrler.I.resume();
        }
    }

    private function keyHandler(e:KeyboardEvent):void {
        if (e.keyCode == Keyboard.BACK) {
            e.preventDefault();
        }
    }
}
}
