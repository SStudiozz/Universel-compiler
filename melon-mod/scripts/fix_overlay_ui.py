#!/usr/bin/env python3
"""Settings-only Res UI: start GONE, poll nativeIsUiOpen, show/hide on pause."""
from pathlib import Path
import re

p = Path('melon-mod/smali/com/studio27/melonmod/MelonResOverlay.smali')
t = p.read_text()

t2, n = re.subn(
    r'(invoke-virtual \{v0, v1\}, Landroid/widget/LinearLayout;->setOrientation\(I\)V\n\s*)const/4 v1, 0x0\n(\s*invoke-virtual \{v0, v1\}, Landroid/widget/LinearLayout;->setVisibility\(I\)V)',
    r'\1const/16 v1, 0x8\n\2',
    t,
    count=1,
)
if n:
    t = t2
    print('install GONE')
else:
    print('install visibility ok')

if 'nativeIsUiOpen' not in t:
    t = t.replace(
        '.method public static native nativeSetLock60(Z)V\n.end method\n',
        '.method public static native nativeSetLock60(Z)V\n.end method\n\n.method public static native nativeIsUiOpen()Z\n.end method\n',
        1,
    )
    print('added nativeIsUiOpen')

if 'playShakeHit' not in t:
    if '.field private static soundPool' not in t:
        t = t.replace(
            '.field private static fpsBox:Landroid/widget/CheckBox;',
            '.field private static fpsBox:Landroid/widget/CheckBox;\n.field private static soundPool:Landroid/media/SoundPool;\n.field private static shakeSoundId:I',
            1,
        )
    methods = """
.method public static initShakeSound()V
    .registers 5
    sget-object v0, Lcom/studio27/melonmod/MelonResOverlay;->soundPool:Landroid/media/SoundPool;
    if-eqz v0, :done
    sget-object v0, Lcom/studio27/melonmod/MelonResOverlay;->appCtx:Landroid/content/Context;
    if-eqz v0, :done
    :try_start_0
    new-instance v1, Landroid/media/SoundPool$Builder;
    invoke-direct {v1}, Landroid/media/SoundPool$Builder;-><init>()V
    const/4 v2, 0x4
    invoke-virtual {v1, v2}, Landroid/media/SoundPool$Builder;->setMaxStreams(I)Landroid/media/SoundPool$Builder;
    move-result-object v1
    invoke-virtual {v1}, Landroid/media/SoundPool$Builder;->build()Landroid/media/SoundPool;
    move-result-object v1
    sput-object v1, Lcom/studio27/melonmod/MelonResOverlay;->soundPool:Landroid/media/SoundPool;
    invoke-virtual {v0}, Landroid/content/Context;->getAssets()Landroid/content/res/AssetManager;
    move-result-object v0
    const-string v2, "melonmod/shake_hit.mp3"
    invoke-virtual {v0, v2}, Landroid/content/res/AssetManager;->openFd(Ljava/lang/String;)Landroid/content/res/AssetFileDescriptor;
    move-result-object v0
    const/4 v2, 0x1
    invoke-virtual {v1, v0, v2}, Landroid/media/SoundPool;->load(Landroid/content/res/AssetFileDescriptor;I)I
    move-result v1
    sput v1, Lcom/studio27/melonmod/MelonResOverlay;->shakeSoundId:I
    invoke-virtual {v0}, Landroid/content/res/AssetFileDescriptor;->close()V
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0
    goto :done
    :catch_0
    move-exception v0
    :done
    return-void
.end method

.method public static playShakeHit()V
    .registers 8
    sget-object v0, Lcom/studio27/melonmod/MelonResOverlay;->soundPool:Landroid/media/SoundPool;
    if-eqz v0, :done
    sget v1, Lcom/studio27/melonmod/MelonResOverlay;->shakeSoundId:I
    if-lez v1, :done
    :try_start_0
    const/high16 v2, 0x3f800000
    const/high16 v3, 0x3f800000
    const/4 v4, 0x0
    const/4 v5, 0x0
    const/high16 v6, 0x3f800000
    invoke-virtual/range {v0 .. v6}, Landroid/media/SoundPool;->play(IFFIIF)I
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0
    goto :done
    :catch_0
    move-exception v0
    :done
    return-void
.end method

"""
    t = t.replace(
        '.method public static native nativeSetLock60(Z)V\n.end method\n',
        '.method public static native nativeSetLock60(Z)V\n.end method\n' + methods,
        1,
    )
    print('added shake methods')

if 'startUiPoller' not in t:
    poller = """
.method public static startUiPoller()V
    .registers 4
    sget-object v0, Lcom/studio27/melonmod/MelonResOverlay;->activity:Landroid/app/Activity;
    if-eqz v0, :done
    new-instance v1, Landroid/os/Handler;
    invoke-static {}, Landroid/os/Looper;->getMainLooper()Landroid/os/Looper;
    move-result-object v2
    invoke-direct {v1, v2}, Landroid/os/Handler;-><init>(Landroid/os/Looper;)V
    new-instance v2, Lcom/studio27/melonmod/MelonResOverlay$5;
    invoke-direct {v2, v1}, Lcom/studio27/melonmod/MelonResOverlay$5;-><init>(Landroid/os/Handler;)V
    const-wide/16 v3, 0x12c
    invoke-virtual {v1, v2, v3, v4}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z
    :done
    return-void
.end method

.method public static pollUiOnce()V
    .registers 2
    sget-boolean v0, Lcom/studio27/melonmod/MelonResOverlay;->libLoaded:Z
    if-nez v0, :done
    :try_start_0
    invoke-static {}, Lcom/studio27/melonmod/MelonResOverlay;->nativeIsUiOpen()Z
    move-result v0
    invoke-static {v0}, Lcom/studio27/melonmod/MelonResOverlay;->applySettingsVisibility(Z)V
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0
    goto :done
    :catch_0
    move-exception v0
    :done
    return-void
.end method

"""
    if '.method public static getScale()F' in t:
        t = t.replace('.method public static getScale()F', poller + '.method public static getScale()F', 1)
    else:
        t = t + '\n' + poller
    print('added poller methods')

marker = '    invoke-static {}, Lcom/studio27/melonmod/MelonResOverlay;->refreshBaseFromDisplay()V'
if marker in t and 'startUiPoller' not in t[t.find('install'):t.find('install')+3000]:
    t = t.replace(
        marker,
        marker + '\n    invoke-static {}, Lcom/studio27/melonmod/MelonResOverlay;->initShakeSound()V\n    invoke-static {}, Lcom/studio27/melonmod/MelonResOverlay;->startUiPoller()V',
        1,
    )
    print('wired startUiPoller')

if 'bringToFront' not in t:
    old = (
        '    const/4 v1, 0x0\n'
        '    invoke-virtual {v0, v1}, Landroid/widget/LinearLayout;->setVisibility(I)V\n'
        '    sget-object v0, Lcom/studio27/melonmod/MelonResOverlay;->panel:Landroid/widget/LinearLayout;'
    )
    new = (
        '    const/4 v1, 0x0\n'
        '    invoke-virtual {v0, v1}, Landroid/widget/LinearLayout;->setVisibility(I)V\n'
        '    invoke-virtual {v0}, Landroid/widget/LinearLayout;->bringToFront()V\n'
        '    sget-object v0, Lcom/studio27/melonmod/MelonResOverlay;->panel:Landroid/widget/LinearLayout;'
    )
    if old in t:
        t = t.replace(old, new, 1)
        print('bringToFront on show')

p.write_text(t)
print('wrote overlay', p.stat().st_size)
