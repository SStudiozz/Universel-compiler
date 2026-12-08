.class Lcom/studio27/melonmod/MelonResOverlay$5;
.super Ljava/lang/Object;
.source "MelonResOverlay.java"
.implements Ljava/lang/Runnable;

.field final synthetic val$handler:Landroid/os/Handler;

.method constructor <init>(Landroid/os/Handler;)V
    .registers 2
    iput-object p1, p0, Lcom/studio27/melonmod/MelonResOverlay$5;->val$handler:Landroid/os/Handler;
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    return-void
.end method

.method public run()V
    .registers 4
    invoke-static {}, Lcom/studio27/melonmod/MelonResOverlay;->pollUiOnce()V
    iget-object v0, p0, Lcom/studio27/melonmod/MelonResOverlay$5;->val$handler:Landroid/os/Handler;
    if-eqz v0, :done
    const-wide/16 v1, 0x12c
    invoke-virtual {v0, p0, v1, v2}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z
    :done
    return-void
.end method
