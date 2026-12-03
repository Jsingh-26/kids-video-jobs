RIFE 4.25 frame interpolation, used by `tools/rife60.py` to turn a 30 fps film into 60 fps.

- `ifnet_v4_25.py` and `warplayer.py` are copied unchanged from the `vsrife` package 5.7.0
  (HolyWu, MIT licence in `LICENSE`), which ports the RIFE models by hzwer (Practical-RIFE, MIT).
- The weights (`flownet_v4.25.pkl`, 24.6 MB) are not stored here. `tools/rife60.py` downloads them
  once from the vs-rife GitHub release and checks the SHA-256 below.
