#!/usr/bin/env python3
"""Ensure MelonResOverlay is settings-only (hidden until PauseWindow settings opens)."""
from pathlib import Path
import re

p = Path('melon-mod/smali/com/studio27/melonmod/MelonResOverlay.smali')
t = p.read_text()

# Force install() to start GONE (undo always-visible)
t2, n = re.subn(
    r'(invoke-virtual \{v0, v1\}, Landroid/widget/LinearLayout;->setOrientation\(I\)V\n\s*)const/4 v1, 0x0\n(\s*invoke-virtual \{v0, v1\}, Landroid/widget/LinearLayout;->setVisibility\(I\)V)',
    r'\1const/16 v1, 0x8\n\2',
    t,
    count=1,
)
if n:
    t = t2
    print('install visibility forced GONE (settings-only)')
else:
    print('install visibility ok or already GONE')

# Ensure togglePanel requires settingsOpen
toggle_body_start = t.find('.method public static togglePanel()V')
if toggle_body_start >= 0:
    toggle_end = t.find('.end method', toggle_body_start)
    body = t[toggle_body_start:toggle_end]
    if 'settingsOpen:Z' not in body:
        old = (
            '.method public static togglePanel()V\n'
            '    .registers 3\n'
            '    sget-object v0, Lcom/studio27/melonmod/MelonResOverlay;->panel:Landroid/widget/LinearLayout;'
        )
        new = (
            '.method public static togglePanel()V\n'
            '    .registers 3\n'
            '    sget-boolean v0, Lcom/studio27/melonmod/MelonResOverlay;->settingsOpen:Z\n'
            '    if-nez v0, :done\n'
            '    sget-object v0, Lcom/studio27/melonmod/MelonResOverlay;->panel:Landroid/widget/LinearLayout;'
        )
        if old in body:
            t = t[:toggle_body_start] + body.replace(old, new, 1) + t[toggle_end:]
            print('restored settingsOpen gate on togglePanel')
        else:
            print('WARN: togglePanel pattern not found for gate')
    else:
        print('togglePanel already gated')

# Restore full hide when settings closes (overlay GONE)
keep = (
    '    :hide\n'
    '    # keep tab visible; only collapse panel\n'
    '    sget-object v0, Lcom/studio27/melonmod/MelonResOverlay;->panel:Landroid/widget/LinearLayout;\n'
    '    if-eqz v0, :done\n'
    '    const/16 v1, 0x8\n'
    '    invoke-virtual {v0, v1}, Landroid/widget/LinearLayout;->setVisibility(I)V\n'
    '    const/4 v0, 0x0\n'
    '    sput-boolean v0, Lcom/studio27/melonmod/MelonResOverlay;->expanded:Z'
)
full_hide = (
    '    :hide\n'
    '    const/16 v1, 0x8\n'
    '    invoke-virtual {v0, v1}, Landroid/widget/LinearLayout;->setVisibility(I)V\n'
    '    const/4 v0, 0x0\n'
    '    sput-boolean v0, Lcom/studio27/melonmod/MelonResOverlay;->expanded:Z\n'
    '    sget-object v0, Lcom/studio27/melonmod/MelonResOverlay;->panel:Landroid/widget/LinearLayout;\n'
    '    if-eqz v0, :done\n'
    '    const/16 v1, 0x8\n'
    '    invoke-virtual {v0, v1}, Landroid/widget/LinearLayout;->setVisibility(I)V'
)
if keep in t:
    t = t.replace(keep, full_hide, 1)
    print('restored full hide on settings close')
else:
    print('hide branch left as-is')

# Shake sound methods if missing
if 'playShakeHit' not in t:
    if '.field private static soundPool' not in t:
        t = t.replace(
            '.field private static fpsBox:Landroid/widget/CheckBox;',
            '.field private static fpsBox:Landroid/widget/CheckBox;\n'
            '.field private static soundPool:Landroid/media/SoundPool;\n'
            '.field private static shakeSoundId:I',
            1,
        )
    methods = r'''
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

'''
    t = t.replace(
        '.method public static native nativeSetLock60(Z)V\n.end method\n',
        '.method public static native nativeSetLock60(Z)V\n.end method\n' + methods,
        1,
    )
    print('added shake sound methods')

if 'initShakeSound()V' in t and 'MelonResOverlay;->initShakeSound()V' not in t:
    t = t.replace(
        'invoke-static {}, Lcom/studio27/melonmod/MelonResOverlay;->ensureLib()V\n    invoke-static {}, Lcom/studio27/melonmod/MelonResOverlay;->refreshBaseFromDisplay()V',
        'invoke-static {}, Lcom/studio27/melonmod/MelonResOverlay;->ensureLib()V\n    invoke-static {}, Lcom/studio27/melonmod/MelonResOverlay;->initShakeSound()V\n    invoke-static {}, Lcom/studio27/melonmod/MelonResOverlay;->refreshBaseFromDisplay()V',
        1,
    )
    print('wired initShakeSound')

p.write_text(t)
print('wrote', p, 'size', p.stat().st_size)
